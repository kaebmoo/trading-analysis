"""Check computed weekly and monthly periods against both migrated stores."""

from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any
from unittest.mock import Mock
from uuid import uuid4

import pytest
import sqlalchemy as sa

from trading_analysis.core.errors import InvalidInputError
from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.finality import EvidenceKind
from trading_analysis.domain.periods import UnsupportedTimeframeError
from trading_analysis.domain.registry import SeriesNotFoundError
from trading_analysis.domain.revisions import BarValues, IncomingBar
from trading_analysis.services.importing import RevisionWriter
from trading_analysis.services.market_query import DailyQuery, MarketQueryService
from trading_analysis.services.period_query import PeriodQuery, PeriodQueryService, PeriodResult
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService

from .conftest import row_count
from .test_import_receipt import RULES
from .test_registry_resolver import FEED, SPOT
from .test_revision_writer import FrozenClock, Store

JAN_30, JAN_31 = date(2024, 1, 30), date(2024, 1, 31)
A = BarValues(*map(Decimal, (10, 12, 9, 11, 4)))
B = BarValues(*map(Decimal, (11, 15, 10, 14, 5)))


@pytest.fixture
def engine(migrated_url: str) -> Iterator[sa.Engine]:
    engine = create_engine_for_url(migrated_url)
    try:
        yield engine
    finally:
        engine.dispose()


def _store(
    engine: sa.Engine,
    first: date,
    last: date,
    exceptions: dict[str, object],
    *,
    zone: str = "UTC",
) -> Store:
    clock = FrozenClock(datetime(2024, 1, 1, tzinfo=UTC))
    profiles = ProfileService(engine, clock=clock)
    rules = RULES | {
        "coverage": {"start": first.isoformat(), "end": last.isoformat()},
        "exceptions": exceptions,
    }
    profile = profiles.register_profile("period-test", "1", zone, rules, 0, "VERIFIED")
    registry = RegistryService(engine)
    registry.register_instrument(
        **(
            SPOT
            | {"public_key": "SYNTH", "symbol": "SYNTH/USD", "base": "SYNTH", "venue": "synthetic"}
        )
    )
    value = registry.register_series(
        "SYNTH",
        profile.id,
        replace(FEED, volume_unit="units", capabilities=FEED.capabilities | {"volume": "reliable"}),
        "synthetic",
    )
    return Store(engine, value.id, clock, RevisionWriter(engine, clock=clock))


def _closed_except(first: date, last: date, *open_days: date) -> dict[str, object]:
    labels = (first + timedelta(days=i) for i in range((last - first).days + 1))
    return {
        day.isoformat(): {"closed": True}
        for day in labels
        if day.weekday() < 5 and day not in open_days
    }


@pytest.fixture
def two_sessions(engine: sa.Engine) -> Store:
    first, last = date(2024, 1, 1), date(2024, 2, 4)
    return _store(engine, first, last, _closed_except(first, last, JAN_30, JAN_31))


def _bar(
    day: date, row: int, values: BarValues, *, opens: int = 9, closes: int = 17, final: bool = True
) -> IncomingBar:
    return IncomingBar(
        day,
        datetime(day.year, day.month, day.day, closes, tzinfo=UTC),
        datetime(day.year, day.month, day.day, opens, tzinfo=UTC),
        row,
        values,
        final,
        EvidenceKind.EXPORT if final else EvidenceKind.PARTIAL,
    )


def test_tc_009a_period_selection(two_sessions: Store) -> None:
    store = two_sessions
    daily = MarketQueryService(store.engine)
    periods = PeriodQueryService(store.engine, daily).periods
    queries = [
        PeriodQuery(store.series_id, timeframe, JAN_30, JAN_30) for timeframe in ("1W", "1M")
    ]
    first, second = _bar(JAN_30, 2, A), _bar(JAN_31, 2, B)
    cutoff = datetime(2024, 1, 31, 12, tzinfo=UTC)
    store.clock.now = first.timestamp
    store.write(1, first)

    initial = [periods(replace(query, include_incomplete=True)) for query in queries]
    for query, result in zip(queries, initial, strict=True):
        assert periods(query).bars == ()
        (bar,) = result.bars
        assert not bar.is_final and bar.missing == ((JAN_31, "MISSING"),)
        assert (bar.open, bar.high, bar.low, bar.close, bar.volume) == tuple(
            map(Decimal, (10, 12, 9, 11, 4))
        )
        assert (bar.scheduled_start, bar.timestamp) == (first.session_start, second.timestamp)
        assert (result.watermark, result.as_of, result.timestamp_only) == (1, None, False)
    store.clock.now = second.timestamp
    store.write(2, replace(second, is_final=False, evidence_kind=EvidenceKind.PARTIAL))
    for query in queries:
        assert periods(query).bars == ()
        (partial,) = periods(replace(query, include_incomplete=True)).bars
        assert not partial.is_final and partial.missing == ((JAN_31, "PARTIAL"),)
        assert partial.close == Decimal(14)

    store.clock.now += timedelta(hours=1)
    store.write(3, second)
    inputs = tuple(
        (bar.session_date, bar.bar_id, bar.revision_id)
        for bar in daily.daily(DailyQuery(store.series_id)).bars
    )
    bounds = ((date(2024, 1, 29), date(2024, 2, 4)), (date(2024, 1, 1), JAN_31))
    for query, before, labels in zip(queries, initial, bounds, strict=True):
        result = periods(query)
        (bar,) = result.bars
        assert (bar.period_start, bar.period_end) == labels
        assert (bar.open, bar.high, bar.low, bar.close, bar.volume) == tuple(
            map(Decimal, (10, 15, 9, 14, 9))
        )
        assert (bar.scheduled_start, bar.timestamp) == (first.session_start, second.timestamp)
        assert (bar.series_id, bar.source, bar.timeframe) == (
            store.series_id,
            FEED.provider,
            query.timeframe,
        )
        assert bar.is_final and bar.missing == bar.anomalies == ()
        assert len(inputs) == 2 and bar.aggregate_inputs == inputs
        assert (result.watermark, result.as_of, result.timestamp_only) == (3, None, False)
        assert periods(replace(query, as_of=cutoff, include_incomplete=True)) == replace(
            before, as_of=cutoff, timestamp_only=True
        )
        assert periods(
            replace(query, as_of=cutoff, watermark=3, include_incomplete=True)
        ) == replace(before, as_of=cutoff, watermark=3)

    registry = RegistryService(store.engine)
    with store.engine.connect() as conn:
        profile_id = conn.execute(sa.select(schema.series.c.profile_id)).scalar_one()
    for kind, values in (("unreliable", B), ("reliable", replace(B, volume=None))):
        other = registry.register_series(
            "SYNTH",
            profile_id,
            replace(
                FEED,
                provider=f"synthetic-{kind}",
                volume_unit="units",
                capabilities=FEED.capabilities | {"volume": kind},
            ),
            "synthetic",
        )
        replace(store, series_id=other.id).write(
            1, first, replace(second, row_number=3, values=values)
        )
        for query in queries:
            (bar,) = periods(replace(query, series_id=other.id)).bars
            assert bar.is_final and bar.volume is None
            assert (bar.open, bar.high, bar.low, bar.close) == tuple(map(Decimal, (10, 15, 9, 14)))


def test_tc_009b_dst_split_month_and_empty_week(engine: sa.Engine) -> None:
    first, last = date(2024, 3, 4), date(2024, 5, 31)
    mar8, mar11, mar18, mar25 = (date(2024, 3, day) for day in (8, 11, 18, 25))
    apr30, may1 = date(2024, 4, 30), date(2024, 5, 1)
    exceptions = _closed_except(first, last, mar8, mar11, mar18, mar25, apr30, may1)
    exceptions[mar8.isoformat()] = {"open_utc_offset": "-05:00", "close_utc_offset": "-05:00"}
    exceptions[mar11.isoformat()] = {
        "close": "13:00",
        "open_utc_offset": "-04:00",
        "close_utc_offset": "-04:00",
    }
    assert exceptions["2024-03-12"] == {"closed": True}
    store = _store(engine, first, last, exceptions, zone="America/New_York")
    store.clock.now = datetime(2024, 6, 1, tzinfo=UTC)
    store.write(
        1,
        _bar(mar8, 2, A, opens=14, closes=22),
        _bar(mar11, 3, B, opens=13, closes=17),
        _bar(mar25, 4, A, opens=13, closes=21),
        _bar(apr30, 5, A, opens=13, closes=21),
        _bar(may1, 6, B, opens=13, closes=21),
    )
    periods = PeriodQueryService(engine, MarketQueryService(engine)).periods
    query = PeriodQuery(store.series_id, "1W", mar8, mar11)
    march = periods(query).bars
    assert [(b.scheduled_start, b.timestamp) for b in march] == [
        (datetime(2024, 3, 8, 14, tzinfo=UTC), datetime(2024, 3, 8, 22, tzinfo=UTC)),
        (datetime(2024, 3, 11, 13, tzinfo=UTC), datetime(2024, 3, 11, 17, tzinfo=UTC)),
    ]
    assert all(bar.is_final and not bar.missing for bar in march)
    gap = periods(replace(query, first=mar11, last=mar25, include_incomplete=True)).bars
    assert [bar.period_start for bar in gap] == [mar11, mar25]

    split = replace(query, first=apr30, last=may1)
    (week,) = periods(split).bars
    assert (week.period_start, week.period_end) == (date(2024, 4, 29), date(2024, 5, 5))
    assert tuple(label for label, _, _ in week.aggregate_inputs) == (apr30, may1)
    assert (week.open, week.high, week.low, week.close, week.volume) == tuple(
        map(Decimal, (10, 15, 9, 14, 9))
    )
    april, may = periods(replace(split, timeframe="1M")).bars
    assert (april.period_start, april.period_end) == (date(2024, 4, 1), apr30)
    assert (may.period_start, may.period_end) == (may1, date(2024, 5, 31))
    assert april.aggregate_inputs == week.aggregate_inputs[:1]
    assert may.aggregate_inputs == week.aggregate_inputs[1:]
    assert (april.close, may.close) == (Decimal(11), Decimal(14))


def test_tc_009a_tc_009b_read_only_and_input_errors(
    two_sessions: Store, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = two_sessions
    child = _bar(JAN_30, 2, A)
    store.clock.now = child.timestamp
    store.write(1, child)
    engine = store.engine
    tables = tuple(schema.metadata.tables.values())
    counts = [row_count(engine, table) for table in tables]
    statements: list[str] = []

    def capture(conn: sa.Connection, cursor: Any, sql: str, *args: Any) -> None:
        statements.append(sql.strip().upper())

    daily = MarketQueryService(engine)
    call = Mock(wraps=daily.daily)
    monkeypatch.setattr(daily, "daily", call)
    periods = PeriodQueryService(engine, daily).periods
    query = PeriodQuery(store.series_id, "1W", JAN_30, JAN_30, as_of=child.timestamp, watermark=1)
    sa.event.listen(engine, "before_cursor_execute", capture)
    try:
        for timeframe in ("4H", "1H", "15m", "1D", "", "1w"):
            with pytest.raises(UnsupportedTimeframeError):
                periods(replace(query, timeframe=timeframe, first=JAN_31))
        for last in (date(2024, 1, 29), JAN_30 + timedelta(days=3660)):
            with pytest.raises(InvalidInputError):
                periods(replace(query, last=last))
        assert not statements
        with pytest.raises(SeriesNotFoundError):
            periods(replace(query, series_id=uuid4()))
        call.assert_not_called()
        assert periods(query) == PeriodResult((), 1, child.timestamp, False)
        call.assert_called_once_with(
            DailyQuery(
                store.series_id, date(2024, 1, 29), date(2024, 2, 4), child.timestamp, 1, True
            )
        )
        call.reset_mock()
        assert periods(replace(query, last=JAN_30 + timedelta(days=3659))).bars == ()
        assert call.call_count == 1
        assert statements and all(
            sql.startswith(("SELECT ", "BEGIN", "COMMIT", "ROLLBACK", "SET TRANSACTION "))
            for sql in statements
        )
        assert all("FOR UPDATE" not in sql for sql in statements)
    finally:
        sa.event.remove(engine, "before_cursor_execute", capture)
    assert [row_count(engine, table) for table in tables] == counts
