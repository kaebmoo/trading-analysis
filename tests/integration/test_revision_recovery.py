"""TC-008d writer serialization and first durable observation on both stores."""

from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import replace
from datetime import datetime
from threading import Barrier, Event, Thread, current_thread
from typing import Any
from uuid import UUID, uuid4

import pytest
import sqlalchemy as sa

from trading_analysis.core.errors import InvalidInputError, PublicationPausedError
from trading_analysis.data.repositories import market_data as repository
from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.bars import Disposition, RowIssue, Severity
from trading_analysis.domain.revisions import administrative_checksum
from trading_analysis.services.importing import BatchRequest, Receipt, RevisionWriter

from .test_revision_writer import (
    AUTH,
    D2,
    D3,
    T0,
    T1,
    T2,
    TABLES,
    B,
    FrozenClock,
    Rows,
    Store,
    _bar,
    _sizes,
)
from .test_revision_writer import store as store

WAIT = 8


@contextmanager
def _worker(
    url: str,
    request: BatchRequest,
    *,
    name: str,
    start: Barrier | None = None,
    instant: datetime = T0,
) -> Iterator[tuple[Event, list[Receipt]]]:
    finished = Event()
    results: list[Receipt] = []
    errors: list[BaseException] = []

    def commit() -> None:
        try:
            engine = create_engine_for_url(url)
            try:
                if engine.dialect.name == "postgresql":
                    sa.event.listen(
                        engine,
                        "begin",
                        lambda conn: conn.exec_driver_sql("SET LOCAL lock_timeout = '5s'"),
                    )
                if start is not None:
                    start.wait(timeout=WAIT)
                results.append(RevisionWriter(engine, clock=FrozenClock(instant)).commit(request))
            finally:
                engine.dispose()
        except BaseException as exc:
            errors.append(exc)
        finally:
            finished.set()

    thread = Thread(target=commit, name=name, daemon=True)
    thread.start()
    try:
        yield finished, results
    finally:
        thread.join(timeout=WAIT)
        assert not thread.is_alive(), f"{name} did not finish"
        assert not errors, errors


def _visible(store: Store) -> int:
    with store.engine.connect() as conn:
        return repository.visible_generation(conn, store.series_id)


def _rows(store: Store, table: sa.Table) -> Rows:
    with store.engine.connect() as conn:
        rows = conn.execute(sa.select(table).order_by(table.c.id)).mappings()
        return [dict(row) for row in rows]


def test_tc_008d_two_writers_same_request(store: Store, migrated_url: str) -> None:
    request, start = store.request(1, _bar()), Barrier(2)
    with (
        _worker(migrated_url, request, name="first", start=start) as (_, a),
        _worker(migrated_url, request, name="second", start=start) as (_, b),
    ):
        pass
    first, second = a[0], b[0]
    snapshot = store.snapshot()
    assert snapshot[0] == {store.series_id: 1}
    assert _sizes(snapshot) == (1, 0, 1, 1)
    assert first.id == second.id == snapshot[1][0]["id"]
    assert first.available_at == second.available_at == T0
    assert sorted((first.replay, second.replay)) == [False, True]
    assert _visible(store) == 1


def test_tc_008d_retry_marks_before_original_writer(
    store: Store, migrated_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    committed, release = Event(), Event()
    recover = RevisionWriter.recover
    first_calls = 0

    def pause_publication(writer: RevisionWriter, series_id: UUID) -> int:
        nonlocal first_calls
        if current_thread().name == "first":
            first_calls += 1
            if first_calls == 2:
                committed.set()
                assert release.wait(timeout=WAIT)
        return recover(writer, series_id)

    monkeypatch.setattr(RevisionWriter, "recover", pause_publication)
    request = store.request(1, _bar())
    with _worker(migrated_url, request, name="first") as (_, a):
        try:
            assert committed.wait(timeout=WAIT)
            assert _visible(store) == 0
            with _worker(migrated_url, request, name="second", instant=T1) as (_, b):
                pass
        finally:
            release.set()
    first, second = a[0], b[0]
    assert first.available_at == second.available_at == T1
    assert replace(first, replay=True) == second and not first.replay
    assert _sizes(store.snapshot()) == (1, 0, 1, 1)
    assert _visible(store) == 1


def test_tc_008d_same_series_lock(
    store: Store, migrated_url: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    paused, release, second_lock_attempt = Event(), Event(), Event()
    current_revisions = repository.current_revisions
    lock_series = repository.lock_series

    def pause_first(*args: Any) -> dict[Any, repository.StoredBar]:
        if current_thread().name == "first":
            paused.set()
            assert release.wait(timeout=WAIT)
        return current_revisions(*args)

    def signal_second(conn: sa.Connection, series_id: UUID) -> int | None:
        if current_thread().name == "second":
            second_lock_attempt.set()
        return lock_series(conn, series_id)

    monkeypatch.setattr(repository, "current_revisions", pause_first)
    monkeypatch.setattr(repository, "lock_series", signal_second)
    original = store.request(1, _bar())
    correction = store.request(2, _bar(values=B, authority=AUTH))
    with ExitStack() as workers:
        _, a = workers.enter_context(_worker(migrated_url, original, name="first"))
        try:
            assert paused.wait(timeout=WAIT)
            finished, b = workers.enter_context(_worker(migrated_url, correction, name="second"))
            assert second_lock_attempt.wait(timeout=WAIT)
            assert not finished.wait(timeout=0.15)
        finally:
            release.set()
    first, second = a[0], b[0]
    assert (first.generation, second.generation) == (1, 2)
    assert (first.counts.inserted, second.counts.updated) == (1, 1)
    snapshot = store.snapshot()
    assert _sizes(snapshot) == (2, 0, 1, 2)
    original_row, corrected_row = snapshot[4]
    assert (original_row["import_id"], corrected_row["import_id"]) == (first.id, second.id)
    assert (original_row["close"], corrected_row["close"]) == (11, 12)
    assert corrected_row["previous_id"] == original_row["id"]
    assert _visible(store) == 2


def test_tc_008d_two_writers_distinct_series(
    store: Store, migrated_url: str, registry_rows: dict[sa.Table, dict[str, object]]
) -> None:
    other = uuid4()
    definition = registry_rows[schema.series] | dict(
        id=other, provider="synthetic-b", definition_hash="b" * 64
    )
    with store.engine.begin() as conn:
        conn.execute(schema.series.insert(), definition)
    start = Barrier(2)
    first = store.request(1, _bar())
    second = store.request(1, _bar(values=B), series_id=other)
    with (
        _worker(migrated_url, first, name="first", start=start) as (_, a),
        _worker(migrated_url, second, name="second", start=start) as (_, b),
    ):
        pass
    generations, receipts, issues, bars, revisions = store.snapshot()
    assert generations == {store.series_id: 1, other: 1}
    assert len(receipts) == len(bars) == len(revisions) == 2 and not issues
    assert {r["id"]: r["series_id"] for r in receipts} == {a[0].id: store.series_id, b[0].id: other}
    by_bar = {r["id"]: r["series_id"] for r in bars}
    assert {by_bar[r["bar_id"]]: (r["import_id"], r["close"]) for r in revisions} == {
        store.series_id: (a[0].id, 11),
        other: (b[0].id, 12),
    }
    with store.engine.connect() as conn:
        assert [repository.visible_generation(conn, key) for key in generations] == [1, 1]


def test_tc_008d_crash_before_commit(store: Store, monkeypatch: pytest.MonkeyPatch) -> None:
    insert_revision = repository.insert_revision

    def fail_after_insert(conn: sa.Connection, row: dict[str, Any]) -> None:
        insert_revision(conn, row)
        assert [conn.scalar(sa.select(sa.func.count()).select_from(t)) for t in TABLES] == [
            1,
            1,
            1,
            1,
        ]
        raise RuntimeError("synthetic insert failure")

    warning = RowIssue("2", "ROW", "SYNTH", Severity.WARNING, Disposition.ACCEPT, "Test warning.")
    request = store.request(1, _bar(), issues=(warning,))
    with monkeypatch.context() as patch:
        patch.setattr(repository, "insert_revision", fail_after_insert)
        with pytest.raises(RuntimeError, match="synthetic insert failure"):
            store.writer.commit(request)
    assert store.snapshot() == ({store.series_id: 0}, [], [], [], [])
    assert _visible(store) == 0
    receipt = store.writer.commit(request)
    assert (receipt.replay, receipt.generation, receipt.available_at) == (False, 1, T0)
    assert _sizes(store.snapshot()) == (1, 1, 1, 1)
    assert _visible(store) == 1


@pytest.mark.parametrize("action", ["recover", "retry", "different"])
def test_tc_008d_crash_before_marker_commit(
    store: Store, monkeypatch: pytest.MonkeyPatch, action: str
) -> None:
    mark_available = repository.mark_available
    marked: list[tuple[UUID, datetime]] = []

    def fail_first(conn: sa.Connection, receipt_id: UUID, instant: datetime) -> bool:
        updated = mark_available(conn, receipt_id, instant)
        marked.append((receipt_id, instant))
        if len(marked) == 1:
            raise RuntimeError("synthetic marker failure")
        return updated

    monkeypatch.setattr(repository, "mark_available", fail_first)
    request = store.request(1, _bar())
    with pytest.raises(RuntimeError, match="synthetic marker failure"):
        store.writer.commit(request)
    (pending,) = _rows(store, schema.data_imports)
    (original_revision,) = _rows(store, schema.market_data_revisions)
    assert (pending["generation"], pending["imported_at"], pending["available_at"]) == (1, T0, None)
    assert original_revision["import_id"] == pending["id"]
    assert _visible(store) == 0
    store.clock.now = T1
    if action == "recover":
        assert store.writer.recover(store.series_id) == 1
    elif action == "retry":
        retry = store.writer.commit(request)
        assert (retry.id, retry.replay, retry.available_at) == (pending["id"], True, T1)
    else:
        insert_receipt = repository.insert_receipt

        def check_before_insert(conn: sa.Connection, row: dict[str, Any]) -> None:
            assert repository.receipt_marker(conn, pending["id"]) == T1
            store.clock.now = T2
            insert_receipt(conn, row)

        monkeypatch.setattr(repository, "insert_receipt", check_before_insert)
        new = store.write(2, _bar(D2))
        assert (new.generation, new.available_at, new.replay) == (2, T2, False)
    snapshot = store.snapshot()
    if action == "different":
        assert _sizes(snapshot) == (2, 0, 2, 2)
        assert marked[2:] == [(new.id, T2)]
        assert _visible(store) == 2
    else:
        assert _sizes(snapshot) == (1, 0, 1, 1)
        assert len(marked) == 2
        assert _visible(store) == 1
    assert marked[:2] == [(pending["id"], T0), (pending["id"], T1)]
    assert snapshot[1][0] == pending | {"available_at": T1}
    assert snapshot[4][0] == original_revision
    assert store.writer.recover(store.series_id) == 0
    assert store.snapshot() == snapshot


def test_tc_008d_markers_allow_equal_instants(store: Store) -> None:
    first = store.write(1, _bar())
    store.clock.now = T1
    second = store.write(2, _bar(D2))
    third = store.write(3, _bar(D3))
    assert [r.available_at for r in (first, second, third)] == [T0, T1, T1]
    assert [r["available_at"] for r in store.snapshot()[1]] == [T0, T1, T1]
    assert _visible(store) == 3


@pytest.mark.parametrize(
    ("imported_at", "regressed_to"), [(T0, T0), (T2, T1)], ids=["last_marker", "imported_at"]
)
def test_tc_008d_clock_regression_pauses_publication(
    store: Store, imported_at: datetime, regressed_to: datetime
) -> None:
    store.clock.now = T1
    first = store.write(1, _bar())
    store.clock.now = imported_at
    sa.event.listen(
        store.engine, "commit", lambda _: setattr(store.clock, "now", regressed_to), once=True
    )
    with pytest.raises(PublicationPausedError):
        store.write(2, _bar(D2))
    before = tuple(_rows(store, table) for table in TABLES)
    first_row, pending = before[0]
    assert (first_row["id"], first_row["available_at"]) == (first.id, T1)
    assert (pending["generation"], pending["imported_at"], pending["available_at"]) == (
        2,
        imported_at,
        None,
    )
    assert _visible(store) == 1
    next_request = store.request(3, _bar(D3))
    for operation in (
        lambda: store.writer.recover(store.series_id),
        lambda: store.writer.commit(next_request),
    ):
        with pytest.raises(PublicationPausedError) as exc:
            operation()
        assert (exc.value.code, exc.value.exit_code) == ("PUBLICATION_PAUSED", 4)
        assert str(exc.value) == "Publication paused. Correct the clock and retry."
        assert tuple(_rows(store, table) for table in TABLES) == before
        assert _visible(store) == 1
    store.clock.now = T2
    assert store.writer.commit(next_request).generation == 3
    snapshot = store.snapshot()
    assert _sizes(snapshot) == (3, 0, 3, 3)
    assert [r["available_at"] for r in snapshot[1]] == [T1, T2, T2]
    assert snapshot[4][:2] == before[3]
    assert _visible(store) == 3


def test_tc_008d_watermark_stops_at_first_unmarked(
    store: Store, market_rows: dict[sa.Table, dict[str, object]], monkeypatch: pytest.MonkeyPatch
) -> None:
    store.write(1, _bar())
    template = market_rows[schema.data_imports]
    second, third, fourth = uuid4(), uuid4(), uuid4()
    with store.engine.begin() as conn:
        for generation, row_id, marker in [(2, second, None), (3, third, T2), (4, fourth, None)]:
            conn.execute(
                schema.data_imports.insert(),
                template
                | dict(
                    id=row_id,
                    generation=generation,
                    request_digest=str(generation) * 64,
                    imported_at=T1,
                    available_at=marker,
                    original=0,
                    valid=0,
                    inserted=0,
                    first_end=None,
                    last_end=None,
                ),
            )
        repository.advance_generation(conn, store.series_id, 4)
    with store.engine.connect() as conn:
        assert repository.last_marker(conn, store.series_id) == T2
        pending = repository.unmarked_receipts(conn, store.series_id)
    assert [(r.id, r.generation, r.imported_at) for r in pending] == [
        (second, 2, T1),
        (fourth, 4, T1),
    ]
    assert _visible(store) == 1

    mark_available = repository.mark_available
    marked: list[tuple[UUID, datetime]] = []
    clock_reads: list[datetime] = []

    def read_clock() -> datetime:
        clock_reads.append(T2)
        return T2

    def observe(conn: sa.Connection, receipt_id: UUID, instant: datetime) -> bool:
        marked.append((receipt_id, instant))
        return mark_available(conn, receipt_id, instant)

    def fail_after_second(conn: sa.Connection, receipt_id: UUID, instant: datetime) -> bool:
        updated = observe(conn, receipt_id, instant)
        if receipt_id == fourth:
            raise RuntimeError("synthetic marker failure")
        return updated

    writer = RevisionWriter(store.engine, clock=read_clock)
    with monkeypatch.context() as patch:
        patch.setattr(repository, "mark_available", fail_after_second)
        with pytest.raises(RuntimeError, match="synthetic marker failure"):
            writer.recover(store.series_id)
    with store.engine.connect() as conn:
        assert repository.unmarked_receipts(conn, store.series_id) == pending
    assert _visible(store) == 1
    monkeypatch.setattr(repository, "mark_available", observe)
    assert writer.recover(store.series_id) == 2
    assert clock_reads == [T2, T2]
    assert marked == [(second, T2), (fourth, T2)] * 2
    snapshot = store.snapshot()
    assert [r["available_at"] for r in snapshot[1]] == [T0, T2, T2, T2]
    assert _sizes(snapshot) == (4, 0, 1, 1)
    assert _visible(store) == 4


def test_tc_008d_administrative_authorization(store: Store) -> None:
    store.write(1, _bar())
    predecessor = store.snapshot()[4][0]["id"]
    authority = replace(AUTH, expected_predecessor=predecessor)
    bar = _bar(values=B, row_number=None, authority=authority)
    request = store.request(
        2,
        bar,
        operation="ADMINISTRATIVE",
        parser_version="administrative-v1",
        source_name="fix-1",
        checksum=administrative_checksum((bar,)),
    )
    first = store.writer.commit(request)
    assert first.counts.updated == 1
    before = store.snapshot()
    assert _sizes(before) == (2, 0, 1, 2)
    assert before[1][-1]["source_name"] == "fix-1"
    assert store.writer.commit(request) == replace(first, replay=True)
    assert store.snapshot() == before
    second = replace(bar, values=_bar().values)
    distinct = replace(request, incoming=(second,), checksum=administrative_checksum((second,)))
    with pytest.raises(InvalidInputError) as exc:
        store.writer.commit(distinct)
    assert getattr(exc.value, "rule", None) == "AUTHORIZATION_REUSED"
    assert store.snapshot() == before
    mixed = _bar(D2, row_number=None, authority=replace(authority, reference="fix-2"))
    for invalid in (
        replace(request, incoming=(bar, mixed), original=2),
        replace(request, incoming=(replace(bar, authority=None),)),
        replace(request, source_name="wrong"),
        replace(request, parser_version="1"),
    ):
        with pytest.raises(InvalidInputError) as exc:
            store.writer.commit(invalid)
        assert getattr(exc.value, "rule", None) == "INVALID_ADMINISTRATIVE_REQUEST"
        assert store.snapshot() == before
    assert _visible(store) == 2
