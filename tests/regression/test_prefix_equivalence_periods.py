"""Compare complete period results with separately migrated receipt prefixes."""

from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import replace
from datetime import UTC, date, datetime
from decimal import Decimal
from itertools import count, groupby
from uuid import UUID

import sqlalchemy as sa

from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.finality import EvidenceKind as Evidence
from trading_analysis.services.importing import RevisionWriter
from trading_analysis.services.market_query import MarketQueryService
from trading_analysis.services.period_query import PeriodQuery, PeriodQueryService

from ..integration.conftest import database_url as database_url
from ..integration.conftest import insert_registry
from ..integration.conftest import migrated_url as migrated_url
from ..integration.conftest import prefix_url as prefix_url
from ..integration.test_period_query import A, B, _bar, _closed_except, _store
from ..integration.test_period_query import engine as engine
from ..integration.test_revision_writer import AUTH, FrozenClock, Store

APR_26, APR_29, APR_30 = (date(2024, 4, day) for day in (26, 29, 30))
MAY_1 = date(2024, 5, 1)


def _may(day: int, hour: int = 0) -> datetime:
    return datetime(2024, 5, day, hour, tzinfo=UTC)


SCRIPT = (
    (_may(2), (_bar(APR_26, 2, A), _bar(APR_29, 3, A))),
    (_may(3), (_bar(APR_30, 2, B, final=False), _bar(MAY_1, 3, B))),
    (_may(4), (replace(_bar(APR_30, 2, B), vintage="final-april", published_at=_may(4)),)),
    (_may(5), (replace(_bar(APR_29, 2, replace(A, high=Decimal(13))), authority=AUTH),)),
    (
        _may(6),
        (
            replace(
                _bar(MAY_1, 2, B, final=False),
                values=None,
                evidence_kind=Evidence.WITHDRAWAL,
                authority=replace(AUTH, reference="withdraw-may"),
            ),
        ),
    ),
    (_may(7), (_bar(APR_26, 2, A),)),
)
CUTOFFS = (
    (_may(1, 12), 0),
    (_may(2), 1),
    (_may(2, 12), 1),
    (_may(3), 2),
    (_may(3, 12), 2),
    (_may(4), 3),
    (_may(4, 12), 3),
    (_may(5), 4),
    (_may(5, 12), 4),
    (_may(6), 5),
    (_may(6, 12), 5),
    (_may(7), 6),
    (_may(7, 12), 6),
)


def _replay(engine: sa.Engine, series_id: UUID, through: datetime) -> Store:
    clock, ids = FrozenClock(), count(1)

    writer = RevisionWriter(engine, clock=clock, id_factory=lambda: UUID(int=next(ids)))
    store = Store(engine, series_id, clock, writer)
    for index, (marker, bars) in enumerate(SCRIPT, 1):
        if marker > through:
            break
        clock.now = marker
        receipt = store.write(index, *bars)
        assert (receipt.generation, receipt.available_at, receipt.counts.valid) == (
            index,
            marker,
            len(bars),
        )
        assert receipt.counts.unchanged == (1 if index == 6 else 0)
    return store


def _latest_period_inputs(store: Store, timeframe: str) -> tuple[tuple[object, ...], ...]:
    """Mutant period selection that uses the latest stored state regardless of cutoff."""
    _, _, _, bars, revisions = store.snapshot()
    selected = []
    for bar in sorted(bars, key=lambda row: row["session_date"]):
        latest = max(
            (row for row in revisions if row["bar_id"] == bar["id"]),
            key=lambda row: row["revision_no"],
        )
        if not latest["withdrawn"]:
            selected.append((bar["session_date"], bar["id"], latest["id"]))

    def period_key(child: tuple[date, UUID, UUID]) -> tuple[int, int]:
        day = child[0]
        if timeframe == "1W":
            return day.isocalendar()[:2]
        return day.year, day.month

    return tuple(tuple(group) for _, group in groupby(selected, key=period_key))


def test_tc_009c_period_prefix_equivalence_and_latest_state_mutant(
    engine: sa.Engine,
    prefix_url: Callable[[int], AbstractContextManager[str]],
    record_property: Callable[[str, object], None],
) -> None:
    start, end = date(2024, 4, 1), date(2024, 5, 31)
    exceptions = _closed_except(start, end, APR_26, APR_29, APR_30, MAY_1)
    series_id = _store(engine, start, end, exceptions).series_id
    with engine.connect() as conn:
        registry = {
            table: dict(conn.execute(sa.select(table)).mappings().one())
            for table in (schema.instruments, schema.session_profiles, schema.series)
        }
    full_store = _replay(engine, series_id, CUTOFFS[-1][0])
    full = PeriodQueryService(engine, MarketQueryService(engine)).periods
    mutant = {tf: _latest_period_inputs(full_store, tf) for tf in ("1W", "1M")}
    disagreements = []
    for index, (cutoff, watermark) in enumerate(CUTOFFS):
        with prefix_url(index) as url:
            prefix_engine = create_engine_for_url(url)
            try:
                insert_registry(prefix_engine, registry)
                _replay(prefix_engine, series_id, cutoff)
                prefix = PeriodQueryService(
                    prefix_engine, MarketQueryService(prefix_engine)
                ).periods
                assert prefix(PeriodQuery(series_id, "1W", APR_26, MAY_1)).watermark == watermark
                for tf in mutant:
                    for incomplete in (False, True):
                        query = PeriodQuery(series_id, tf, APR_26, MAY_1, cutoff, None, incomplete)
                        timestamp_only = full(query)
                        assert (
                            timestamp_only.timestamp_only and timestamp_only.watermark == watermark
                        )
                        pinned = replace(query, watermark=watermark)
                        result = full(pinned)
                        assert (
                            result
                            == prefix(pinned)
                            == replace(timestamp_only, timestamp_only=False)
                        ), query
                        if (
                            incomplete
                            and tuple(bar.aggregate_inputs for bar in result.bars) != mutant[tf]
                        ):
                            disagreements.append(cutoff)
            finally:
                prefix_engine.dispose()
    assert disagreements and disagreements[0] == _may(1, 12), disagreements
    assert _may(2) in disagreements
    record_property("first_mutant_cutoff", disagreements[0].isoformat())
