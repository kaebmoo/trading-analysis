"""Exercise period provenance, publication races and guarded reads on both stores."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from datetime import UTC, date, datetime
from decimal import Decimal
from hashlib import sha256
from threading import Event, Thread, current_thread
from typing import Any
from unittest.mock import Mock
from uuid import UUID

import pytest
import sqlalchemy as sa

from trading_analysis.core.errors import InvalidInputError, UnauthorizedError
from trading_analysis.data.repositories import market_data as repository
from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.finality import EvidenceKind as Evidence
from trading_analysis.domain.periods import aggregate_reference
from trading_analysis.domain.revisions import (
    BarValues,
    CorrectionAuthority,
    administrative_checksum,
)
from trading_analysis.domain.rights import DestinationClass as Dest
from trading_analysis.domain.rights import Operation as Op
from trading_analysis.services.guarded import GuardedMarketData
from trading_analysis.services.importing import BatchRequest, Receipt, RevisionWriter
from trading_analysis.services.market_query import DailyQuery, MarketQueryService
from trading_analysis.services.period_query import (
    PeriodBar,
    PeriodQuery,
    PeriodQueryService,
    PeriodResult,
)

from .conftest import insert_registry, row_count
from .test_import_rights import ACTOR, GRANT, Boundary
from .test_import_rights import boundary as boundary
from .test_import_rights import csv_store as csv_store
from .test_period_query import JAN_30, JAN_31, A, B, _bar, _closed_except, _store
from .test_period_query import engine as engine
from .test_period_query import two_sessions as two_sessions
from .test_revision_recovery import WAIT, _worker
from .test_revision_writer import D1, D2, D3, FrozenClock, Store, _rows
from .test_revision_writer import _bar as _daily_bar

T0 = datetime(2024, 1, 31, 18, tzinfo=UTC)
T1 = datetime(2024, 1, 31, 19, tzinfo=UTC)
T2 = datetime(2024, 2, 1, 12, tzinfo=UTC)
T3 = datetime(2024, 2, 2, 12, tzinfo=UTC)
T4 = datetime(2024, 2, 3, 12, tzinfo=UTC)
HIGHER = replace(B, high=Decimal(16))


def _queries(store: Store) -> tuple[PeriodQuery, ...]:
    return tuple(PeriodQuery(store.series_id, tf, JAN_30, JAN_30) for tf in ("1W", "1M"))


def _seed(store: Store) -> Receipt:
    store.clock.now = T0
    receipt = store.write(1, _bar(JAN_30, 2, A), _bar(JAN_31, 3, B))
    assert (receipt.generation, receipt.available_at, receipt.counts.inserted) == (1, T0, 2)
    return receipt


def _admin(
    store: Store,
    reference: str,
    *changes: tuple[tuple[date, UUID, UUID], BarValues | None],
) -> BatchRequest:
    bars = tuple(
        replace(
            _bar(day, 2, values or A, final=values is not None),
            values=values,
            row_number=None,
            authority=CorrectionAuthority(reference, "RESTATEMENT", predecessor),
            evidence_kind=Evidence.WITHDRAWAL if values is None else Evidence.EXPORT,
        )
        for (day, _, predecessor), values in changes
    )
    return store.request(
        0,
        *bars,
        operation="ADMINISTRATIVE",
        parser_version="administrative-v1",
        source_name=reference,
        checksum=administrative_checksum(bars),
    )


def _revision_ids(receipt: Receipt) -> tuple[UUID, ...]:
    return tuple(UUID(row["revision_id"]) for row in _rows(receipt))


def _ohlcv(bar: PeriodBar) -> tuple[Decimal | None, ...]:
    return bar.open, bar.high, bar.low, bar.close, bar.volume


@contextmanager
def _read_only(engine: sa.Engine) -> Iterator[None]:
    tables = tuple(schema.metadata.tables.values())
    counts = [row_count(engine, table) for table in tables]
    statements: list[str] = []

    def capture(conn: sa.Connection, cursor: Any, sql: str, *args: Any) -> None:
        statements.append(sql.strip().upper())

    sa.event.listen(engine, "before_cursor_execute", capture)
    try:
        yield
    finally:
        sa.event.remove(engine, "before_cursor_execute", capture)
    assert any(sql.startswith("SELECT ") for sql in statements)
    assert all(
        sql.startswith(("SELECT ", "SET TRANSACTION ")) or sql in {"BEGIN", "COMMIT", "ROLLBACK"}
        for sql in statements
    )
    assert all("FOR UPDATE" not in sql for sql in statements)
    assert [row_count(engine, table) for table in tables] == counts


def test_tc_009c_correct_withdraw_and_replay_both_timeframes(two_sessions: Store) -> None:
    store = two_sessions
    inserted = _revision_ids(_seed(store))
    periods = PeriodQueryService(store.engine, MarketQueryService(store.engine)).periods
    queries = _queries(store)
    with _read_only(store.engine):
        original = [periods(q) for q in queries]
        for result in original:
            (bar,) = result.bars
            assert (result.watermark, bar.is_final, bar.knowledge_time) == (1, True, T0)
            assert _ohlcv(bar) == tuple(map(Decimal, (10, 15, 9, 14, 9)))
            assert tuple((day, rev) for day, _, rev in bar.aggregate_inputs) == tuple(
                zip((JAN_30, JAN_31), inserted, strict=True)
            )

    first, second = original[0].bars[0].aggregate_inputs
    store.clock.now = T2
    correction = store.writer.commit(_admin(store, "fix-second", (second, HIGHER)))
    (new_revision,) = _revision_ids(correction)
    corrected = (JAN_31, second[1], new_revision)
    assert (correction.generation, correction.available_at, correction.counts.updated) == (2, T2, 1)
    with _read_only(store.engine):
        revised = [periods(q) for q in queries]
        for old, result in zip(original, revised, strict=True):
            (bar,) = result.bars
            assert (result.watermark, bar.is_final, bar.knowledge_time) == (2, True, T2)
            assert _ohlcv(bar) == tuple(map(Decimal, (10, 16, 9, 14, 9)))
            assert bar.aggregate_inputs == (first, corrected)
            assert bar.aggregate_ref != old.bars[0].aggregate_ref

    store.clock.now = T3
    withdrawal = store.writer.commit(_admin(store, "withdraw-second", (corrected, None)))
    (withdrawal_id,) = _revision_ids(withdrawal)
    assert (withdrawal.generation, withdrawal.available_at, withdrawal.counts.updated) == (3, T3, 1)
    with _read_only(store.engine):
        for query, old, new in zip(queries, original, revised, strict=True):
            for cutoff in (None, T3):
                request = replace(query, as_of=cutoff)
                assert periods(request).bars == ()
                preview = periods(replace(request, include_incomplete=True))
                (bar,) = preview.bars
                assert (preview.watermark, bar.is_final, bar.knowledge_time) == (3, False, None)
                assert _ohlcv(bar) == tuple(map(Decimal, (10, 12, 9, 11, 4)))
                assert bar.aggregate_inputs == (first,)
                assert bar.missing == ((JAN_31, "WITHDRAWN"),)
                assert bar.withdrawals == ((JAN_31, withdrawal_id),)
                assert (
                    len({old.bars[0].aggregate_ref, new.bars[0].aggregate_ref, bar.aggregate_ref})
                    == 3
                )
            for cutoff, expected in ((T1, old), (T2, new)):
                pinned = replace(query, watermark=expected.watermark)
                assert periods(pinned) == expected
                assert periods(replace(pinned, as_of=cutoff)) == replace(expected, as_of=cutoff)

    store.clock.now = T4
    assert store.writer.commit(_admin(store, "withdraw-first", (first, None))).counts.updated == 1
    with _read_only(store.engine):
        for query in queries:
            assert periods(replace(query, include_incomplete=True)).bars == ()


def test_tc_009c_reference_stability(engine: sa.Engine) -> None:
    first, last, other = date(2024, 1, 1), date(2024, 2, 29), date(2024, 2, 5)
    store = _store(engine, first, last, _closed_except(first, last, JAN_30, JAN_31, other))
    _seed(store)
    daily = MarketQueryService(engine)
    periods = PeriodQueryService(engine, daily).periods
    second_service = PeriodQueryService(engine, MarketQueryService(engine)).periods
    queries = _queries(store)
    with _read_only(engine):
        originals = [periods(query) for query in queries]
        for query, original in zip(queries, originals, strict=True):
            assert periods(query) == second_service(query) == original
            assert periods(replace(query, first=first, last=JAN_31)).bars[-1] == original.bars[0]

    store.clock.now = datetime(2024, 2, 6, tzinfo=UTC)
    assert store.write(2, _bar(other, 2, A)).counts.inserted == 1
    with _read_only(engine):
        for query, original in zip(queries, originals, strict=True):
            assert original.watermark == 1
            assert periods(query) == replace(original, watermark=2)


def test_tc_009c_reference_canonical_object() -> None:
    payload = (
        '{"aggregation":"ohlcv-first-max-min-last-sum@1","children":[["2024-01-30",'
        '"00000000-0000-0000-0000-000000000002","00000000-0000-0000-0000-000000000003"]],'
        '"is_final":false,"kind":"period-aggregate","missing":[["2024-01-31","WITHDRAWN"]],'
        '"period_end":"2024-02-04","period_start":"2024-01-29","profile_hash":"synthetic-profile",'
        '"series_id":"00000000-0000-0000-0000-000000000001","timeframe":"1W","version":1,'
        '"withdrawals":[["2024-01-31","00000000-0000-0000-0000-000000000004"]]}'
    )
    inputs: dict[str, Any] = dict(
        series_id=UUID(int=1),
        timeframe="1W",
        period_start=date(2024, 1, 29),
        period_end=date(2024, 2, 4),
        profile_hash="synthetic-profile",
        children=((JAN_30, UUID(int=2), UUID(int=3)),),
        missing=((JAN_31, "WITHDRAWN"),),
        withdrawals=((JAN_31, UUID(int=4)),),
        is_final=False,
    )
    reference = sha256(payload.encode()).hexdigest()
    assert aggregate_reference(**inputs) == reference
    for change in (
        dict(timeframe="1M"),
        dict(children=((JAN_30, UUID(int=2), UUID(int=5)),)),
        dict(missing=((JAN_31, "MISSING"),)),
        dict(is_final=True),
    ):
        assert aggregate_reference(**(inputs | change)) != reference


def test_tc_009d_concurrent_correction_uses_one_snapshot(
    two_sessions: Store,
    migrated_url: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    store = two_sessions
    _seed(store)
    (query, _) = _queries(store)
    periods = PeriodQueryService(store.engine, MarketQueryService(store.engine)).periods
    old = periods(query)
    first, second = old.bars[0].aggregate_inputs
    request = _admin(store, "fix-both", (first, replace(A, low=Decimal(8))), (second, HIGHER))
    paused, release, written = Event(), Event(), Event()
    candidates, advance = repository.daily_candidates, repository.advance_generation
    results: list[PeriodResult] = []
    errors: list[BaseException] = []

    def pause_candidates(*args: Any) -> Any:
        if current_thread() is reader:
            paused.set()  # The watermark SELECT already established the read snapshot.
            assert release.wait(timeout=WAIT)
        return candidates(*args)

    def before_commit(*args: Any) -> None:
        advance(*args)
        written.set()

    def read() -> None:
        try:
            engine = create_engine_for_url(migrated_url)
            try:
                results.append(
                    PeriodQueryService(engine, MarketQueryService(engine)).periods(query)
                )
            finally:
                engine.dispose()
        except BaseException as exc:
            errors.append(exc)

    monkeypatch.setattr(repository, "daily_candidates", pause_candidates)
    monkeypatch.setattr(repository, "advance_generation", before_commit)
    reader = Thread(target=read, daemon=True)
    reader.start()
    try:
        assert paused.wait(timeout=WAIT)
        with _worker(migrated_url, request, name="period-writer", instant=T2) as (done, receipts):
            try:
                assert written.wait(timeout=WAIT)
                if store.engine.dialect.name == "postgresql":
                    assert done.wait(timeout=WAIT)
                else:
                    assert not done.is_set()
            finally:
                release.set()
    finally:
        release.set()
        reader.join(timeout=WAIT)
        assert not reader.is_alive()
        if errors:
            raise errors[0]
    assert results == [old] and old.watermark == 1
    (receipt,) = receipts
    latest = periods(query)
    (bar,) = latest.bars
    assert receipt.counts.updated == 2 and latest.watermark == receipt.generation == 2
    new_ids = _revision_ids(receipt)
    assert all(new != prior[2] for new, prior in zip(new_ids, (first, second), strict=True))
    assert bar.aggregate_inputs == ((JAN_30, first[1], new_ids[0]), (JAN_31, second[1], new_ids[1]))
    assert (bar.low, bar.high, bar.is_final) == (Decimal(8), Decimal(16), True)
    assert bar.aggregate_ref != old.bars[0].aggregate_ref
    assert periods(replace(query, watermark=1)) == old


def test_tc_009d_crash_before_marker_and_recover(
    two_sessions: Store, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = two_sessions
    _seed(store)
    (query, _) = _queries(store)
    periods = PeriodQueryService(store.engine, MarketQueryService(store.engine)).periods
    old = periods(query)
    store.clock.now = T2
    mark_available = repository.mark_available

    def fail_marker(*args: Any) -> bool:
        assert mark_available(*args)
        raise RuntimeError("synthetic marker failure")

    request = _admin(store, "fix-before-recovery", (old.bars[0].aggregate_inputs[1], HIGHER))
    with (
        monkeypatch.context() as patch,
        pytest.raises(RuntimeError, match="synthetic marker failure"),
    ):
        patch.setattr(repository, "mark_available", fail_marker)
        store.writer.commit(request)
    assert row_count(store.engine, schema.market_data_revisions) == 3
    assert periods(query) == old and old.watermark == 1
    store.clock.now = T3
    assert store.writer.recover(store.series_id) == 1
    latest = periods(query)
    (bar,) = latest.bars
    assert latest.watermark == 2
    assert (bar.high, bar.is_final, bar.knowledge_time) == (Decimal(16), True, T3)
    assert bar.aggregate_ref != old.bars[0].aggregate_ref
    assert periods(replace(query, watermark=1)) == old


def test_tc_009d_daily_availability_and_withdrawal(
    engine: sa.Engine,
    registry_rows: dict[sa.Table, dict[str, Any]],
) -> None:
    registry_rows[schema.session_profiles]["grace_seconds"] = 3600
    insert_registry(engine, registry_rows)
    clock = FrozenClock()
    store = Store(
        engine, registry_rows[schema.series]["id"], clock, RevisionWriter(engine, clock=clock)
    )
    daily = MarketQueryService(engine).daily
    query = DailyQuery(store.series_id, include_partial=True)
    published = datetime(2000, 1, 2, 23, 30, tzinfo=UTC)
    clock.now = datetime(2000, 1, 1, 22, tzinfo=UTC)
    store.write(1, _daily_bar(D1))
    clock.now = datetime(2000, 1, 2, 22, tzinfo=UTC)
    store.write(2, _daily_bar(D2, published_at=published))
    clock.now = datetime(2000, 1, 3, 12, tzinfo=UTC)
    receipt = store.write(3, _daily_bar(D3, is_final=False, evidence_kind=Evidence.PARTIAL))
    before = daily(query)
    assert [(bar.session_date, bar.available_at) for bar in before.bars] == [
        (D1, datetime(2000, 1, 1, 23, tzinfo=UTC)),
        (D2, published),
        (D3, datetime(2000, 1, 3, 12, tzinfo=UTC)),
    ]
    assert daily(replace(query, as_of=receipt.available_at)).bars == before.bars
    first = before.bars[0]
    clock.now = datetime(2000, 1, 4, tzinfo=UTC)
    withdrawn = store.write(
        4,
        _daily_bar(
            D1,
            values=None,
            is_final=False,
            evidence_kind=Evidence.WITHDRAWAL,
            authority=CorrectionAuthority("daily-withdraw", "RESTATEMENT", first.revision_id),
        ),
    )
    expected = ((D1, first.bar_id, _revision_ids(withdrawn)[0]),)
    assert daily(DailyQuery(store.series_id)).withdrawn == expected
    assert daily(replace(query, as_of=withdrawn.available_at)).withdrawn == expected
    assert daily(replace(query, as_of=receipt.available_at)).withdrawn == ()
    assert daily(replace(query, first=D2)).withdrawn == ()


def test_tc_011a_guarded_period_query(boundary: Boundary, monkeypatch: pytest.MonkeyPatch) -> None:
    store = boundary.store
    day = date(2024, 3, 4)
    store.write(1, _bar(day, 2, A))
    query = PeriodQuery(store.series_id, "1W", day, day, include_incomplete=True)
    service = PeriodQueryService(store.engine, boundary.query_service)
    expected = service.periods(query)
    assert len(expected.bars) == 1
    call = Mock(wraps=service.periods)
    monkeypatch.setattr(service, "periods", call)
    guarded = GuardedMarketData(
        store.engine,
        boundary.rights,
        boundary.imports,
        boundary.queries,
        periods=service,
    )
    boundary.grants = ()
    with pytest.raises(InvalidInputError, match="^Period query service is not configured$"):
        boundary.guarded.periods(ACTOR, query, Dest.LOCAL_SESSION)
    assert boundary.lines() == []
    with pytest.raises(UnauthorizedError) as denied:
        guarded.periods(ACTOR, query, Dest.LOCAL_SESSION)
    assert denied.value.exit_code == 3
    call.assert_not_called()
    event = boundary.event(Op.QUERY, Dest.LOCAL_SESSION, "GRANT_MISSING", version=None)
    assert boundary.lines() == [event]
    boundary.grants = (GRANT,)
    actual, _ = guarded.periods(ACTOR, query, Dest.LOCAL_SESSION)
    assert actual == expected and boundary.lines() == [event]
    with pytest.raises(UnauthorizedError) as denied:
        guarded.periods(ACTOR, query, Dest.LOCAL_FILE)
    assert denied.value.exit_code == 3
    call.assert_called_once_with(query)
    assert boundary.lines() == [
        event,
        boundary.event(Op.QUERY, Dest.LOCAL_FILE, "DESTINATION_NOT_GRANTED", correlation=3),
    ]
