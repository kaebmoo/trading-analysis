"""TC-007h CSV pipeline and receipt guarantees on both migrated engines."""

import hashlib
from collections.abc import Iterator
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, cast
from unittest.mock import Mock
from uuid import uuid4

import pytest
import sqlalchemy as sa

from trading_analysis.core.errors import (
    InvalidAdministrativeRequestError,
    InvalidInputError,
    StalePreviewError,
    UnknownCorrectionError,
)
from trading_analysis.data.importers.csv_parser import FileTooLargeError
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.bars import Disposition, RowIssue, Severity
from trading_analysis.domain.finality import InvalidEvidenceError
from trading_analysis.domain.registry import SeriesNotFoundError
from trading_analysis.domain.revisions import CorrectionAuthority, Counts
from trading_analysis.services.csv_import import CsvImportRequest, CsvImportService
from trading_analysis.services.importing import ADMINISTRATIVE_PARSER, RevisionWriter
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService

from .test_registry_resolver import FEED, SPOT
from .test_revision_writer import FrozenClock, Rows, Store, _bar, _sizes

HEADER = b"Date,Open,High,Low,Price,Vol.\n"
BASE = b",10,12,9,11,\n"
AFTER_CLOSE = datetime(2024, 3, 11, 19, tzinfo=UTC)
D1_END = datetime(2024, 3, 4, 17, tzinfo=UTC)
D4_END = datetime(2024, 3, 7, 17, tzinfo=UTC)
EMPTY = Counts(0, 0, 0, 0, 0, 0, 0, None, None)
RULES = {
    "version": 1,
    "weekdays": [1, 2, 3, 4, 5],
    "open": "09:00",
    "close": "17:00",
    "close_day_offset": 0,
    "coverage": {"start": "2024-03-04", "end": "2024-03-11"},
    "exceptions": {},
    "week_start": "monday",
    "finality": {"trusted_evidence": ["EXPORT"], "refresh_guarantee": False},
}


@dataclass
class CsvStore(Store):
    service: CsvImportService
    observed_clock: Mock
    ids: Mock

    def csv(self, data: bytes) -> CsvImportRequest:
        return CsvImportRequest(self.series_id, data, "synthetic.csv", "operator", 1)


@pytest.fixture
def csv_store(migrated_url: str) -> Iterator[CsvStore]:
    engine = create_engine_for_url(migrated_url)
    try:
        clock = FrozenClock(AFTER_CLOSE)
        observed_clock, ids = Mock(side_effect=clock), Mock(side_effect=uuid4)
        profiles = ProfileService(engine, clock=clock)
        profile = profiles.register_profile("synthetic", "1", "UTC", RULES, 3600, "VERIFIED")
        registry = RegistryService(engine)
        instrument = registry.register_instrument(
            **(SPOT | dict(public_key="SYNTH", symbol="SYNTH/USD", base="SYNTH", venue="synthetic"))
        )
        registry.set_instrument_enabled(instrument.public_key, True)
        series = registry.register_series(instrument.public_key, profile.id, FEED, "synthetic")
        writer = RevisionWriter(engine, clock=observed_clock, id_factory=ids)
        service = CsvImportService(
            engine, clock=observed_clock, max_bytes=4096, max_rows=8, id_factory=ids
        )
        yield CsvStore(engine, series.id, clock, writer, service, observed_clock, ids)
    finally:
        engine.dispose()


def test_tc_007h_eight_rows_and_preview(csv_store: CsvStore) -> None:
    store = csv_store
    seed = store.csv(HEADER + b"03/05/2024" + BASE + b"03/04/2024" + BASE)
    assert (
        store.service.commit(
            replace(seed, captured_at=AFTER_CLOSE, capture_trusted=True)
        ).generation
        == 1
    )
    before = store.snapshot()
    bars = {bar["session_date"]: bar["id"] for bar in before[3]}
    d1_bar = bars[date(2024, 3, 4)]
    d2 = date(2024, 3, 5)
    prior = next(row["id"] for row in before[4] if row["bar_id"] == bars[d2])
    assert len(before[4]) == 2
    assert all(row["is_final"] and row["close"] == Decimal(11) for row in before[4])
    path = Path(__file__).parents[1] / "fixtures" / "csv" / "receipt_eight_rows.csv"
    request = CsvImportRequest(
        store.series_id,
        path.read_bytes(),
        path.name,
        "operator",
        7,
        allow_zero_range=True,
        corrections={d2: CorrectionAuthority("fix-1", "SOURCE_CORRECTION", prior)},
        captured_at=AFTER_CLOSE,
        capture_trusted=True,
        signer_reference="synthetic-signer",
        vintage="fixture-edition",
        expected_generation=99,
    )
    statements: list[str] = []

    def on_statement(
        conn: sa.Connection,
        cursor: Any,
        statement: str,
        parameters: Any,
        context: Any,
        executemany: bool,
    ) -> None:
        statements.append(statement.upper().strip())
        if conn.dialect.name == "postgresql" and "data_imports" in statement:
            assert conn.get_execution_options()["isolation_level"] == "REPEATABLE READ"
            assert conn.get_execution_options()["postgresql_readonly"] is True

    store.observed_clock.reset_mock()
    store.ids.reset_mock()
    sa.event.listen(store.engine, "before_cursor_execute", on_statement)
    try:
        preview = store.service.preview(request)
    finally:
        sa.event.remove(store.engine, "before_cursor_execute", on_statement)
    assert statements and all(
        statement.startswith(("SELECT ", "SET TRANSACTION ", "BEGIN", "ROLLBACK", "COMMIT"))
        and "FOR UPDATE" not in statement
        for statement in statements
    )
    store.observed_clock.assert_called_once_with()
    store.ids.assert_not_called()
    assert store.snapshot() == before
    assert (preview.series_id, preview.generation, preview.replay) == (store.series_id, 1, False)
    receipt = store.service.commit(replace(request, expected_generation=preview.generation))
    assert receipt.counts == preview.counts == Counts(8, 4, 3, 1, 2, 1, 1, D1_END, D4_END)
    assert receipt.status == preview.status == "WITH_ISSUES"
    assert receipt.request_digest == preview.request_digest
    assert receipt.source_name == preview.source_name == "receipt_eight_rows.csv"
    assert receipt.parser_version == preview.parser_version == "csv-v1:synthetic-daily@1"
    assert receipt.checksum == preview.checksum == hashlib.sha256(request.data).hexdigest()
    expected_sha256 = (
        "9a8b0fbda7308187f8377e74372cff422"  # pragma: allowlist secret
        "67591e9c1769bcd147bd1b1f58f38dd"  # pragma: allowlist secret
    )
    assert receipt.checksum == expected_sha256
    assert receipt.issues == preview.issues
    assert {i.location: i.rule for i in receipt.issues if i.location.isdecimal()} == {
        "2": "HIGH_BELOW_OPEN",
        "3": "CONFLICTING_KEY",
        "4": "CONFLICTING_KEY",
        "5": "ZERO_RANGE",
    }
    assert [(i.location, i.rule) for i in receipt.issues if not i.location.isdecimal()] == [
        ("2024-03-08", "LATE_SESSION"),
        ("2024-03-11", "LATE_SESSION"),
    ]
    warning = next(issue for issue in receipt.issues if issue.location == "5")
    assert (warning.severity, warning.disposition) == (Severity.WARNING, Disposition.ACCEPT)
    rows, planned = cast(Rows, receipt.row_map["rows"]), cast(Rows, preview.row_map["rows"])
    assert planned[-1]["revision_id"] == str(
        next(row["id"] for row in before[4] if row["bar_id"] == d1_bar)
    )
    assert [row["line"] for row in rows] == list(range(2, 10))
    assert [row["disposition"] for row in rows] == [
        "REJECTED",
        "REJECTED",
        "REJECTED",
        "INSERTED",
        "INSERTED",
        "DUPLICATE",
        "UPDATED",
        "UNCHANGED",
    ]
    for row, expected in zip(rows, planned, strict=True):
        if row["disposition"] in {"INSERTED", "UPDATED"}:
            assert row["revision_id"] is not None
            row = row | {"revision_id": None}
        assert row == expected
    after = store.snapshot()
    assert after[0] == {store.series_id: 2}
    assert (after[1][-1]["original"], after[1][-1]["valid"]) == (8, 4)
    assert after[1][-1]["row_map"] == receipt.row_map
    assert after[1][-1]["authority"]["grant_version"] == 7
    assert after[1][-1]["evidence"] == {
        "version": 1,
        "vintage": "fixture-edition",
        "captured_at": "2024-03-11T19:00:00.000000Z",
        "capture_trusted": True,
        "signer_reference": "synthetic-signer",
        "allow_zero_range": True,
    }
    revisions = [
        (bar["session_date"].isoformat(), r["revision_no"], r["close"])
        for bar in after[3]
        for r in after[4]
        if r["bar_id"] == bar["id"]
    ]
    assert sorted(revisions) == [
        ("2024-03-04", 1, Decimal(11)),
        ("2024-03-05", 1, Decimal(11)),
        ("2024-03-05", 2, Decimal(12)),
        ("2024-03-06", 1, Decimal(11)),
        ("2024-03-07", 1, Decimal(10)),
    ]
    assert len(after[3]) == 4
    assert next(r["previous_id"] for r in after[4] if r["revision_no"] == 2) == prior
    replay = store.service.preview(request)
    assert replay == replace(preview, replay=True, generation=2, row_map=receipt.row_map)
    assert store.snapshot() == after


def test_tc_007h_stale_preview(csv_store: CsvStore) -> None:
    request = csv_store.csv(HEADER + b"03/04/2024" + BASE)
    preview = csv_store.service.preview(request)
    assert preview.generation == 0
    first = csv_store.service.commit(replace(request, data=HEADER + b"03/05/2024" + BASE))
    before = csv_store.snapshot()
    stale = replace(request, expected_generation=preview.generation)
    with pytest.raises(StalePreviewError):
        csv_store.service.commit(stale)
    assert csv_store.snapshot() == before
    receipt = csv_store.service.commit(request)
    assert csv_store.service.commit(stale) == replace(receipt, replay=True)
    replay = csv_store.service.preview(replace(request, data=HEADER + b"03/05/2024" + BASE))
    assert replay.replay and replay.generation == 2 and replay.row_map == first.row_map


@pytest.mark.parametrize(
    ("data", "rule"),
    [
        (b"Date,Open\n03/04/2024,10\n", "MISSING_COLUMN"),
        (b"\xff", "INVALID_ENCODING"),
        (HEADER + b'"03/04/2024\n', "MALFORMED_CSV"),
    ],
)
def test_tc_007h_whole_file_rejection(csv_store: CsvStore, data: bytes, rule: str) -> None:
    request = csv_store.csv(data)
    before = csv_store.snapshot()
    preview = csv_store.service.preview(request)
    assert (preview.status, preview.counts, preview.replay) == ("REJECTED", EMPTY, False)
    assert csv_store.snapshot() == before
    receipt = csv_store.service.commit(request)
    assert (receipt.status, receipt.counts, receipt.generation) == ("REJECTED", EMPTY, 1)
    assert receipt.row_map == preview.row_map == {"version": 1, "rows": []}
    assert receipt.checksum == hashlib.sha256(data).hexdigest()
    assert receipt.issues == preview.issues
    (issue,) = receipt.issues
    assert (issue.location, issue.field, issue.rule) == ("FILE", "FILE", rule)
    assert (issue.severity, issue.disposition) == (Severity.ERROR, Disposition.REJECT)
    after = csv_store.snapshot()
    assert after[0] == {csv_store.series_id: 1}
    assert _sizes(after) == (1, 1, 0, 0)
    assert csv_store.service.commit(request) == replace(receipt, replay=True)
    assert csv_store.service.preview(request) == replace(preview, replay=True, generation=1)
    assert csv_store.snapshot() == after


def test_tc_007h_no_receipt(csv_store: CsvStore) -> None:
    before = csv_store.snapshot()
    request = csv_store.csv(HEADER + b"03/04/2024" + BASE)
    for method in (csv_store.service.preview, csv_store.service.commit):
        with pytest.raises(FileTooLargeError):
            method(replace(request, data=b"x" * 4097, series_id=uuid4()))
        with pytest.raises(SeriesNotFoundError):
            method(replace(request, data=b"\xff", series_id=uuid4()))
        with pytest.raises(UnknownCorrectionError) as failure:
            method(
                replace(request, corrections={date(2024, 3, 5): CorrectionAuthority("fix", "FIX")})
            )
        assert failure.value.rule == "UNKNOWN_CORRECTION"
        with pytest.raises(InvalidEvidenceError) as evidence:
            method(replace(request, capture_trusted=True))
        assert evidence.value.rule == "CAPTURE_WITHOUT_TIME"
        assert csv_store.snapshot() == before


def test_tc_007h_partial_and_quarantine(csv_store: CsvStore) -> None:
    csv_store.clock.now = datetime(2024, 3, 11, 17, 30, tzinfo=UTC)
    request = csv_store.csv(
        HEADER + b"03/11/2024" + BASE + b"03/09/2024" + BASE + b"03/08/2024,10,10,10,10,\n"
    )
    receipt = csv_store.service.commit(request)
    end = datetime(2024, 3, 11, 17, tzinfo=UTC)
    assert receipt.counts == Counts(3, 1, 2, 0, 1, 0, 0, end, end)
    assert [(i.location, i.rule, i.disposition) for i in receipt.issues] == [
        ("3", "UNEXPECTED_SESSION", Disposition.QUARANTINE),
        ("4", "ZERO_RANGE", Disposition.QUARANTINE),
    ]
    (partial,) = csv_store.snapshot()[4]
    assert (partial["is_final"], partial["evidence_kind"], partial["row_number"]) == (
        False,
        "PARTIAL",
        2,
    )
    changed = csv_store.service.preview(replace(request, allow_zero_range=True))
    assert not changed.replay and changed.request_digest != receipt.request_digest
    assert changed.counts == Counts(3, 2, 1, 0, 1, 0, 1, datetime(2024, 3, 8, 17, tzinfo=UTC), end)


def test_tc_007h_invalid_batch_requests(csv_store: CsvStore) -> None:
    before = csv_store.snapshot()
    request = csv_store.request(1)
    issue = RowIssue(
        "FILE", "FILE", "MISSING_COLUMN", Severity.ERROR, Disposition.REJECT, "Missing column"
    )
    for method in (csv_store.writer.preview, csv_store.writer.commit):
        with pytest.raises(InvalidAdministrativeRequestError):
            method(replace(request, parser_version=ADMINISTRATIVE_PARSER))
        for bad in (
            replace(request, original=1, file_issue=issue),
            replace(request, incoming=(_bar(),), file_issue=issue),
            replace(request, file_issue=replace(issue, location="2")),
        ):
            with pytest.raises(InvalidInputError):
                method(bad)
    assert csv_store.snapshot() == before
