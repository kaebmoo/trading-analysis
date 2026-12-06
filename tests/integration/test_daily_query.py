"""Check the daily projection and strict availability on both stores."""

from dataclasses import fields, replace
from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest
import sqlalchemy as sa

from trading_analysis.core.errors import InvalidInputError
from trading_analysis.data.repositories import market_data as repository
from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.finality import EvidenceKind as Evidence
from trading_analysis.domain.registry import SeriesNotFoundError
from trading_analysis.services.importing import RevisionWriter
from trading_analysis.services.market_query import DailyBar, DailyQuery, MarketQueryService

from .conftest import insert_registry, row_count
from .test_revision_writer import AUTH, D1, D2, D3, T0, T1, T2, B, FrozenClock, Store, _bar
from .test_revision_writer import store as store


def test_tc_008e_fields_and_pinned_watermark(
    store: Store, registry_rows: dict[sa.Table, dict[str, object]]
) -> None:
    store.write(1, _bar(D1), _bar(D2, row_number=3))
    store.clock.now = T1
    # Publish after the receipt instant so the two fields cannot be confused.
    sa.event.listen(store.engine, "commit", lambda _: setattr(store.clock, "now", T2), once=True)
    store.write(2, _bar(D2, values=B, authority=AUTH))
    daily = MarketQueryService(store.engine).daily
    query = DailyQuery(store.series_id)
    before, after = (daily(replace(query, as_of=t)) for t in (T1, T2))
    assert before.bars[0] == after.bars[0]
    assert before.bars[0].session_date == D1
    for result, revision, close, imported, recorded in (
        (before, 1, Decimal(11), T0, T0),
        (after, 2, Decimal(12), T1, T2),
    ):
        expected = {
            "instrument_id": registry_rows[schema.series]["instrument_id"],
            "timeframe": "1D",
            "timestamp": datetime(2000, 1, 2, 22, tzinfo=UTC),
            "session_date": D2,
            "open": Decimal(10),
            "high": Decimal(12),
            "low": Decimal(9),
            "close": close,
            "volume": None,
            "is_final": True,
            "source": registry_rows[schema.series]["provider"],
            "imported_at": imported,
            "data_revision": revision,
        }
        d2 = result.bars[1]
        assert expected.keys() <= {field.name for field in fields(DailyBar)}
        assert {name: getattr(d2, name) for name in expected} == expected
        assert all(isinstance(x, Decimal) for x in (d2.open, d2.high, d2.low, d2.close))
        assert all(
            x.utcoffset() == timedelta(0) for x in (d2.timestamp, d2.imported_at, d2.recorded_at)
        )
        assert (d2.recorded_at, d2.generation, d2.series_id, d2.evidence_kind) == (
            recorded,
            revision,
            store.series_id,
            "EXPORT",
        )
        assert result.watermark == revision and result.timestamp_only
    assert before.bars[1].bar_id == after.bars[1].bar_id
    assert before.bars[1].revision_id != after.bars[1].revision_id
    assert daily(query) == replace(after, as_of=None, timestamp_only=False)
    assert daily(replace(query, watermark=before.watermark)) == replace(
        before, as_of=None, timestamp_only=False
    )
    assert daily(replace(query, as_of=T1, watermark=1)) == replace(before, timestamp_only=False)


def test_tc_008e_unmarked_batch(store: Store, monkeypatch: pytest.MonkeyPatch) -> None:
    store.write(1, _bar())
    store.clock.now = T1
    mark_available = repository.mark_available

    def fail_marker(conn: sa.Connection, receipt_id: UUID, instant: datetime) -> bool:
        assert mark_available(conn, receipt_id, instant)
        raise RuntimeError("synthetic marker failure")

    with (
        monkeypatch.context() as patch,
        pytest.raises(RuntimeError, match="synthetic marker failure"),
    ):
        patch.setattr(repository, "mark_available", fail_marker)
        store.write(2, _bar(D2))

    receipts = schema.data_imports.c
    select_pending = sa.select(receipts.available_at).where(receipts.generation == 2)
    with store.engine.connect() as conn:
        assert conn.execute(select_pending).one() == (None,)
    assert row_count(store.engine, schema.market_data_revisions) == 2
    store.clock.now = T2
    daily = MarketQueryService(store.engine).daily
    query = DailyQuery(store.series_id)
    for options in ({}, {"as_of": T2}, {"watermark": 1}, {"as_of": T2, "watermark": 1}):
        for include_partial in (False, True):
            result = daily(replace(query, include_partial=include_partial, **options))
            assert result.watermark == 1
            assert [bar.session_date for bar in result.bars] == [D1]
    with pytest.raises(InvalidInputError, match="visible generation"):
        daily(replace(query, watermark=2))
    with store.engine.connect() as conn:
        assert conn.execute(select_pending).one() == (None,)
    assert store.writer.recover(store.series_id) == 1
    recovered = daily(replace(query, as_of=T2))
    assert recovered.watermark == 2
    assert [bar.session_date for bar in recovered.bars] == [D1, D2]
    assert daily(replace(query, as_of=T1)).bars == recovered.bars[:1]


def test_tc_008e_tc_007f_tc_008a_partial_then_final(store: Store) -> None:
    request = store.request(1, _bar(is_final=False, evidence_kind=Evidence.PARTIAL))
    store.writer.commit(request)
    daily = MarketQueryService(store.engine).daily
    query = DailyQuery(store.series_id, first=D1, last=D1)
    (partial,) = daily(replace(query, include_partial=True)).bars
    assert partial.is_final is False and partial.evidence_kind == "PARTIAL"
    preview = store.writer.preview(request)
    assert preview.replay
    assert preview.row_map["rows"] == [
        dict(
            line=2,
            session_date="2000-01-01",
            disposition="INSERTED",
            rule=None,
            revision_id=str(partial.revision_id),
            evidence_kind="PARTIAL",
        )
    ]

    store.clock.now = T2
    publication = T2 + timedelta(hours=1)
    store.write(
        2, _bar(vintage="fresh", published_at=publication), captured_at=T2, capture_trusted=True
    )
    for cutoff, watermark in ((T1, 1), (T2, 2)):
        historical = replace(query, as_of=cutoff)
        assert daily(historical).watermark == watermark
        assert daily(historical).bars == ()
        assert daily(replace(historical, include_partial=True)).bars == (partial,)
    (final,) = daily(replace(query, as_of=publication)).bars
    assert (final.is_final, final.data_revision, final.close) == (True, 2, Decimal(11))
    assert final.revision_id != partial.revision_id
    assert daily(replace(query, as_of=T1, watermark=2, include_partial=True)).bars == (partial,)


@pytest.mark.parametrize("delay", ["grace", "profile", "publication"])
def test_tc_008e_availability_boundary(
    delay: str, migrated_url: str, registry_rows: dict[sa.Table, dict[str, object]]
) -> None:
    end = datetime(2000, 1, 1, 22, tzinfo=UTC)
    boundary = datetime(2000, 1, 1, 23, tzinfo=UTC)
    profile = registry_rows[schema.session_profiles]
    if delay == "grace":
        profile["grace_seconds"] = 3600
    if delay == "profile":
        profile["available_at"] = boundary
    engine = create_engine_for_url(migrated_url)
    try:
        insert_registry(engine, registry_rows)
        clock = FrozenClock(end)
        series_id = registry_rows[schema.series]["id"]
        assert isinstance(series_id, UUID)
        store = Store(engine, series_id, clock, RevisionWriter(engine, clock=clock))
        stored = store.write(1, _bar(published_at=boundary if delay == "publication" else None))
        assert stored.available_at == end
        daily = MarketQueryService(engine).daily
        query = DailyQuery(series_id, as_of=boundary - timedelta(microseconds=1), watermark=1)
        assert daily(query).bars == ()
        (bar,) = daily(replace(query, as_of=boundary)).bars
        assert (bar.session_date, bar.timestamp, bar.recorded_at) == (D1, end, end)
        assert daily(replace(query, as_of=None)).bars == (bar,)
    finally:
        engine.dispose()


def test_tc_008e_tc_008c_withdraw_reopen_restore(store: Store) -> None:
    store.write(1, _bar(D1), _bar(D2, row_number=3))
    daily = MarketQueryService(store.engine).daily
    query = DailyQuery(store.series_id)
    old = daily(replace(query, as_of=T0))
    store.clock.now = T1
    store.write(
        2,
        _bar(values=None, is_final=False, evidence_kind=Evidence.WITHDRAWAL, authority=AUTH),
        _bar(D2, row_number=3, is_final=False, evidence_kind=Evidence.PARTIAL, authority=AUTH),
    )
    middle = replace(query, as_of=T1)
    assert daily(middle).bars == ()
    (reopened,) = daily(replace(middle, include_partial=True)).bars
    assert (reopened.session_date, reopened.is_final, reopened.data_revision) == (D2, False, 2)
    store.clock.now = T2
    store.write(3, _bar(D2, values=B, authority=replace(AUTH, reference="restore-2")))
    (restored,) = daily(replace(query, as_of=T2)).bars
    assert (restored.session_date, restored.is_final, restored.data_revision, restored.close) == (
        D2,
        True,
        3,
        Decimal(12),
    )
    assert daily(replace(query, as_of=T0)) == old
    assert daily(replace(middle, include_partial=True)).bars == (reopened,)
    assert daily(middle).bars == ()


def test_tc_008e_bounds_errors_and_zero_writes(store: Store) -> None:
    store.write(1, _bar(D1), _bar(D2, row_number=3), _bar(D3, row_number=4))
    tables = tuple(schema.metadata.tables.values())
    counts = [row_count(store.engine, table) for table in tables]
    statements: list[str] = []

    def capture(conn: sa.Connection, _: Any, sql: str, *args: Any) -> None:
        statements.append(sql.strip().upper())
        if conn.dialect.name == "postgresql":
            options = conn.get_execution_options()
            assert options["isolation_level"] == "REPEATABLE READ"
            assert options["postgresql_readonly"] is True

    daily = MarketQueryService(store.engine).daily
    query = DailyQuery(store.series_id)
    sa.event.listen(store.engine, "before_cursor_execute", capture)
    try:
        assert [bar.session_date for bar in daily(replace(query, first=D2, last=D3)).bars] == [
            D2,
            D3,
        ]
        assert [bar.session_date for bar in daily(replace(query, last=D1)).bars] == [D1]
        assert daily(replace(query, watermark=0)).bars == ()
        with pytest.raises(SeriesNotFoundError, match="The requested series does not exist"):
            daily(replace(query, series_id=UUID(int=100)))
        for options, message in (
            ({"as_of": T0.replace(tzinfo=None)}, "The as_of cutoff must be UTC-aware"),
            (
                {"as_of": T0.astimezone(timezone(timedelta(hours=7)))},
                "The as_of cutoff must be UTC-aware",
            ),
            ({"watermark": -1}, "Watermark must be between zero and the visible generation"),
            ({"watermark": 2}, "Watermark must be between zero and the visible generation"),
            ({"first": D3, "last": D1}, "The first session date must not follow the last"),
        ):
            with pytest.raises(InvalidInputError) as exc:
                daily(replace(query, **options))
            assert str(exc.value) == message
    finally:
        sa.event.remove(store.engine, "before_cursor_execute", capture)
    assert any(sql.startswith("SELECT ") for sql in statements)
    assert all(sql == "BEGIN" or sql.startswith("SELECT ") for sql in statements)
    assert all("FOR UPDATE" not in sql for sql in statements)
    assert [row_count(store.engine, table) for table in tables] == counts
