"""Exercise the sealed writer on both migrated database engines."""

from collections.abc import Iterator
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from itertools import count
from typing import Any, cast
from uuid import UUID

import pytest
import sqlalchemy as sa

from trading_analysis.core.errors import InvalidInputError, StalePreviewError
from trading_analysis.data.repositories import market_data as repository
from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.bars import Disposition, RowIssue, Severity
from trading_analysis.domain.finality import EvidenceKind as Evidence
from trading_analysis.domain.registry import SeriesNotFoundError
from trading_analysis.domain.revisions import (
    BarValues,
    CorrectionAuthority,
    Counts,
    IncomingBar,
    administrative_checksum,
)
from trading_analysis.services.importing import BatchRequest, Receipt, RevisionWriter, SourceRowNote

from .conftest import insert_registry

D1, D2, D3, D4, D5, D6 = (date(2000, 1, day) for day in range(1, 7))
A = BarValues(Decimal(10), Decimal(12), Decimal(9), Decimal(11), None)
B = replace(A, close=Decimal(12))
AUTH = CorrectionAuthority("fix-1", "SOURCE_CORRECTION")
T0, T1, T2 = (datetime(2000, 1, day, tzinfo=UTC) for day in (8, 9, 10))
TABLES = tuple(
    schema.metadata.tables[name]
    for name in ("data_imports", "data_quality_issues", "market_data", "market_data_revisions")
)
OHLCV = ("open", "high", "low", "close", "volume")
type Rows = list[dict[str, Any]]
type Snapshot = tuple[dict[UUID, int], Rows, Rows, Rows, Rows]


def _end(day: date) -> datetime:
    return datetime(2000, 1, day.day, 22, tzinfo=UTC)


def _bar(day: date = D1, **changes: Any) -> IncomingBar:
    bar = IncomingBar(day, _end(day), _end(day) - timedelta(hours=23), 2, A, True, Evidence.EXPORT)
    return replace(bar, **changes)


@dataclass
class FrozenClock:
    now: datetime = T0

    def __call__(self) -> datetime:
        return self.now


@dataclass
class Store:
    engine: sa.Engine
    series_id: UUID
    clock: FrozenClock
    writer: RevisionWriter

    def request(self, key: int, *bars: IncomingBar, **changes: Any) -> BatchRequest:
        args = (self.series_id, "IMPORT", f"{key:064x}", "synthetic.csv", "1")
        return replace(BatchRequest(*args, bars, (), (), len(bars), "operator", 1), **changes)

    def write(self, key: int, *bars: IncomingBar, **changes: Any) -> Receipt:
        return self.writer.commit(self.request(key, *bars, **changes))

    def snapshot(self) -> Snapshot:
        series = schema.series.c
        with self.engine.connect() as conn:
            generations = dict(
                conn.execute(sa.select(series.id, series.generation).order_by(series.id)).all()
            )
            receipts, issues, bars, revisions = (
                [
                    dict(r)
                    for r in conn.execute(sa.select(table).order_by(*order, table.c.id)).mappings()
                ]
                for table, order in zip(
                    TABLES, (("generation",), (), (), ("revision_no",)), strict=True
                )
            )
        for series_id, generation in generations.items():
            owned = [r["generation"] for r in receipts if r["series_id"] == series_id]
            assert owned == list(range(1, generation + 1))
        for r in receipts:
            assert r["available_at"] is not None
            assert r["original"] == r["valid"] + r["rejected"] + r["duplicates"]
            assert r["valid"] == r["inserted"] + r["updated"] + r["unchanged"]
        for bar in bars:
            chain = [r for r in revisions if r["bar_id"] == bar["id"]]
            assert [r["revision_no"] for r in chain] == list(range(1, len(chain) + 1))
            assert [r["previous_id"] for r in chain] == [None, *(r["id"] for r in chain[:-1])]
        return generations, receipts, issues, bars, revisions


@pytest.fixture
def store(migrated_url: str, registry_rows: dict[sa.Table, dict[str, Any]]) -> Iterator[Store]:
    engine = create_engine_for_url(migrated_url)
    try:
        insert_registry(engine, registry_rows)
        clock, ids = FrozenClock(), count(1)
        writer = RevisionWriter(engine, clock=clock, id_factory=lambda: UUID(int=next(ids)))
        yield Store(engine, registry_rows[schema.series]["id"], clock, writer)
    finally:
        engine.dispose()


def _sizes(snapshot: Snapshot) -> tuple[int, ...]:
    return tuple(len(rows) for rows in snapshot[1:])


def _rows(receipt: Receipt) -> Rows:
    return cast(Rows, receipt.row_map["rows"])


def _rejected(receipt: Receipt, rule: str, location: str = "2") -> None:
    assert receipt.status == "WITH_ISSUES"
    assert receipt.counts == Counts(1, 0, 1, 0, 0, 0, 0, None, None)
    (issue,) = receipt.issues
    assert (issue.location, issue.field, issue.rule) == (location, "ROW", rule)
    assert (issue.severity, issue.disposition) == (Severity.ERROR, Disposition.REJECT)
    assert _rows(receipt)[0]["revision_id"] is None


def test_tc_008a_partial_final_exact_retries(store: Store) -> None:
    commit = store.writer.commit
    partial = store.request(1, _bar(is_final=False, evidence_kind=Evidence.PARTIAL))
    sa.event.listen(store.engine, "commit", lambda _: setattr(store.clock, "now", T1), once=True)
    first = commit(partial)
    snapshot = store.snapshot()
    assert _sizes(snapshot) == (1, 0, 1, 1)
    _, (row,), _, (bar,), (rev,) = snapshot
    assert (first.generation, first.status, first.replay) == (1, "ACCEPTED", False)
    assert first.counts == Counts(1, 1, 0, 0, 1, 0, 0, _end(D1), _end(D1))
    assert (first.imported_at, first.available_at) == (T0, T1)
    assert (row["imported_at"], row["available_at"]) == (T0, T1)
    assert (bar["session_date"], bar["timeframe"], bar["timestamp"]) == (D1, "1D", _end(D1))
    assert (rev["revision_no"], rev["evidence_kind"], rev["is_final"]) == (1, "PARTIAL", False)
    assert tuple(rev[k] for k in OHLCV) == (10, 12, 9, 11, None)
    store.clock.now = T2
    assert commit(partial) == replace(first, replay=True)
    assert store.snapshot() == snapshot

    final = store.request(
        1, _bar(vintage="new", published_at=T1), captured_at=T1, capture_trusted=True
    )
    second = commit(final)
    snapshot = store.snapshot()
    assert _sizes(snapshot) == (2, 0, 1, 2)
    assert (second.generation, second.available_at, second.replay) == (2, T2, False)
    assert second.id != first.id and second.request_digest != first.request_digest
    evidence = snapshot[1][1]["evidence"]
    assert evidence["version"] == 1 and evidence["capture_trusted"] is True
    assert evidence["captured_at"] == "2000-01-09T00:00:00.000000Z"
    successor = snapshot[4][1]
    assert (successor["evidence_kind"], successor["is_final"]) == ("EXPORT", True)
    assert successor["previous_id"] == rev["id"]
    assert successor["row_number"] == 2 and successor["vintage"] == "new"
    assert successor["published_at"] == T1
    assert commit(final) == replace(second, replay=True)
    assert store.snapshot() == snapshot


def test_tc_008b_overlap_correction_reversion(store: Store) -> None:
    first = store.write(1, _bar())
    initial = store.snapshot()
    assert _sizes(initial) == (1, 0, 1, 1)
    overlap = store.write(2, _bar())
    assert overlap.counts == Counts(1, 1, 0, 0, 0, 0, 1, _end(D1), _end(D1))
    (row,) = _rows(overlap)
    assert (row["disposition"], row["revision_id"]) == ("UNCHANGED", str(initial[4][0]["id"]))
    assert store.snapshot()[4] == initial[4]
    changed = store.write(3, _bar(values=B, authority=AUTH))
    stale = store.write(4, _bar())
    _rejected(stale, "FINAL_VALUE_CONFLICT")
    assert store.write(4, _bar()) == replace(stale, replay=True)
    snapshot = store.snapshot()
    assert _sizes(snapshot) == (4, 1, 1, 2)
    assert snapshot[2][0]["rule"] == "FINAL_VALUE_CONFLICT"
    assert snapshot[1][3]["first_end"] is snapshot[1][3]["last_end"] is None
    new_evidence = store.write(5, _bar(values=B, evidence_kind=Evidence.PROVIDER))
    assert new_evidence.counts.unchanged == 1
    assert _rows(new_evidence)[0]["revision_id"] == str(snapshot[4][1]["id"])
    assert store.snapshot()[4] == snapshot[4]
    restored = store.write(6, _bar(authority=CorrectionAuthority("fix-2", "RESTORE")))
    final = store.snapshot()
    assert _sizes(final) == (6, 1, 1, 3)
    assert [r["close"] for r in final[4]] == [11, 12, 11]
    assert [r["import_id"] for r in final[4]] == [first.id, changed.id, restored.id]
    corrections = [final[1][i]["authority"]["corrections"] for i in (0, 2, 5)]
    refs = [[record["reference"] for record in records] for records in corrections]
    assert refs == [[], ["fix-1"], ["fix-2"]]


def test_tc_008c_withdraw_reopen_restore_and_admin(store: Store) -> None:
    partial = _bar(is_final=False, evidence_kind=Evidence.PARTIAL)
    withdrawal = _bar(values=None, is_final=False, evidence_kind=Evidence.WITHDRAWAL)
    steps = [
        (_bar(), None),
        (partial, "STALE_PARTIAL"),
        (replace(partial, authority=AUTH), None),
        (_bar(), None),
        (withdrawal, "AUTHORIZATION_REQUIRED"),
        (replace(withdrawal, authority=replace(AUTH, reference="withdraw-1")), None),
        (_bar(), "AUTHORIZATION_REQUIRED"),
        (_bar(authority=CorrectionAuthority("restore-1", "RESTORE")), None),
    ]
    for key, (bar, rule) in enumerate(steps, 1):
        before = store.snapshot()[4]
        receipt = store.write(key, bar)
        after = store.snapshot()[4]
        if rule is not None:
            _rejected(receipt, rule)
            assert after == before
        else:
            assert receipt.counts.valid == 1 and after[:-1] == before
    revisions = after
    kinds = [r["evidence_kind"] for r in revisions]
    assert kinds == ["EXPORT", "PARTIAL", "EXPORT", "WITHDRAWAL", "EXPORT"]
    assert [r["is_final"] for r in revisions] == [True, False, True, False, True]
    tombstone = revisions[3]
    assert tombstone["withdrawn"] is True and tombstone["validation"] == "WITHDRAWN"
    assert tuple(tombstone[k] for k in OHLCV) == (None,) * 5
    for predecessor, rule in ((revisions[-1], None), (revisions[0], "PREDECESSOR_MISMATCH")):
        ref = f"admin-{predecessor['revision_no']}"
        auth = CorrectionAuthority(ref, "RESTATEMENT", predecessor["id"])
        bar = _bar(values=B, row_number=None, authority=auth)
        checksum = administrative_checksum((bar,))
        receipt = store.write(
            9,
            bar,
            operation="ADMINISTRATIVE",
            checksum=checksum,
            source_name=ref,
            parser_version="administrative-v1",
        )
        if rule is not None:
            _rejected(receipt, rule, "2000-01-01")
        else:
            assert receipt.counts.updated == 1
    final = store.snapshot()
    assert _sizes(final) == (10, 4, 1, 6)
    assert final[4][-1]["row_number"] is None and final[4][-1]["close"] == 12
    authority = final[1][8]["authority"]
    assert authority["corrections"][0]["expected_predecessor"] == str(revisions[-1]["id"])


def test_tc_007d_same_label_in_distinct_series(
    store: Store, registry_rows: dict[sa.Table, dict[str, Any]]
) -> None:
    b = UUID(int=100)
    series_b = registry_rows[schema.series] | dict(
        id=b, provider="synthetic-b", definition_hash="b" * 64
    )
    with store.engine.begin() as conn:
        conn.execute(schema.series.insert(), series_b)
    first = store.write(1, _bar())
    before = store.snapshot()
    second = store.write(1, _bar(values=B), series_id=b)
    generations, receipts, _, bars, revisions = store.snapshot()
    assert generations == {store.series_id: 1, b: 1}
    assert first.request_digest != second.request_digest
    assert [r for r in receipts if r["series_id"] == store.series_id] == before[1]
    assert [r for r in bars if r["series_id"] == store.series_id] == before[3]
    assert [r for r in revisions if r["import_id"] == first.id] == before[4]
    assert len(bars) == len(revisions) == 2 and {r["session_date"] for r in bars} == {D1}
    assert {r["import_id"]: r["close"] for r in revisions} == {first.id: 11, second.id: 12}


def test_tc_008b_mixed_tc_007h(store: Store) -> None:
    store.write(1, _bar(), _bar(D2, row_number=3))
    rejects = [(2, "HIGH_BELOW_OPEN"), (3, "CONFLICTING_KEY"), (4, "CONFLICTING_KEY")]
    notes = [SourceRowNote(line, "REJECTED", rule) for line, rule in rejects]
    issues = [
        RowIssue(str(line), "ROW", rule, Severity.ERROR, Disposition.REJECT, "Invalid row.")
        for line, rule in rejects
    ]
    flat = BarValues(Decimal(10), Decimal(10), Decimal(10), Decimal(10), None)
    warning = RowIssue("5", "ROW", "ZERO_RANGE", Severity.WARNING, Disposition.ACCEPT, "Flat bar.")
    inserts = (_bar(D4, row_number=5, values=flat), _bar(D3, row_number=6))
    overlap = (_bar(D2, row_number=8, values=B, authority=AUTH), _bar(row_number=9))
    notes.append(SourceRowNote(7, "DUPLICATE", None))
    receipt = store.write(
        2, *inserts, *overlap, notes=tuple(notes), issues=(*issues, warning), original=8
    )
    snapshot = store.snapshot()
    assert _sizes(snapshot) == (2, 4, 4, 5)
    assert receipt.counts == Counts(8, 4, 3, 1, 2, 1, 1, _end(D1), _end(D4))
    assert receipt.status == "WITH_ISSUES"
    assert {issue["location"] for issue in snapshot[2]} == {"2", "3", "4", "5"}
    assert [r["line"] for r in _rows(receipt)] == list(range(2, 10))
    expected = ["REJECTED"] * 3 + ["INSERTED", "INSERTED", "DUPLICATE", "UPDATED", "UNCHANGED"]
    assert [r["disposition"] for r in _rows(receipt)] == expected
    assert snapshot[1][1]["row_map"] == receipt.row_map


def test_tc_008a_stale_preview(store: Store) -> None:
    first = store.write(1, _bar(), expected_generation=0)
    before = store.snapshot()
    with pytest.raises(StalePreviewError) as exc:
        store.write(2, _bar(D2), expected_generation=0)
    assert exc.value.rule == "STALE_PREVIEW"
    assert store.write(1, _bar(), expected_generation=0) == replace(first, replay=True)
    assert store.snapshot() == before
    assert store.write(2, _bar(D2), expected_generation=1).generation == 2
    assert _sizes(store.snapshot()) == (2, 0, 2, 2)


def test_tc_008b_atomic_rollback(store: Store, monkeypatch: pytest.MonkeyPatch) -> None:
    store.write(1, _bar())
    before = store.snapshot()
    original_insert = repository.insert_revision

    def fail_second(conn: sa.Connection, row: dict[str, Any]) -> None:
        if row["row_number"] == 3:
            counts = [conn.scalar(sa.select(sa.func.count()).select_from(t)) for t in TABLES]
            assert counts == [2, 1, 3, 2]
            raise RuntimeError("synthetic insert failure")
        original_insert(conn, row)

    monkeypatch.setattr(repository, "insert_revision", fail_second)
    warning = RowIssue("2", "ROW", "SYNTH", Severity.WARNING, Disposition.ACCEPT, "Test warning.")
    with pytest.raises(RuntimeError, match="synthetic insert failure"):
        store.write(2, _bar(D2), _bar(D3, row_number=3), issues=(warning,))
    assert store.snapshot() == before


def test_tc_008b_invalid_requests_leave_no_rows(store: Store) -> None:
    before = store.snapshot()
    with pytest.raises(SeriesNotFoundError):
        store.write(1, _bar(D6), series_id=UUID(int=100))
    with pytest.raises(InvalidInputError, match="aware datetime"):
        store.write(1, _bar(D5), captured_at=datetime(2000, 1, 5))
    with pytest.raises(InvalidInputError, match="SHA-256 digest"):
        store.write(1, _bar(D5), checksum="invalid")
    assert store.snapshot() == before
    store.write(2, _bar())
    before = store.snapshot()
    for bounds in ({"timestamp": T0}, {"session_start": _end(D1) - timedelta(hours=1)}):
        with pytest.raises(ValueError, match="session bounds"):
            store.write(3, _bar(**bounds))
        assert store.snapshot() == before
