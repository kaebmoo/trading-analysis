"""Commit prepared daily batches and publish their receipt visibility marker."""

import json
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass, replace
from datetime import date, datetime
from decimal import Decimal
from operator import attrgetter
from sqlite3 import Connection as SQLiteConnection
from typing import Any, cast
from uuid import UUID, uuid4

from sqlalchemy import Connection, Engine

from trading_analysis.core.canonical import CanonicalValueError, canonical_hash, canonical_json
from trading_analysis.core.clock import Clock
from trading_analysis.core.errors import (
    AuthorizationReusedError,
    InvalidAdministrativeRequestError,
    InvalidInputError,
    PublicationPausedError,
    StalePreviewError,
)
from trading_analysis.data.repositories import market_data as repository
from trading_analysis.data.repositories.registry import fetch_series
from trading_analysis.database.types import StorageDomainError
from trading_analysis.domain.bars import Disposition, RowIssue, Severity
from trading_analysis.domain.finality import InvalidEvidenceError
from trading_analysis.domain.registry import SeriesNotFoundError
from trading_analysis.domain.revisions import (
    CorrectionAuthority,
    Counts,
    IncomingBar,
    Outcome,
    PlannedBar,
    plan_revisions,
    request_digest,
    summarize,
)

ADMINISTRATIVE_PARSER = "administrative-v1"


@dataclass(frozen=True)
class SourceRowNote:
    line: int
    disposition: str
    rule: str | None


@dataclass(frozen=True)
class BatchRequest:
    series_id: UUID
    operation: str
    checksum: str
    source_name: str
    parser_version: str
    incoming: tuple[IncomingBar, ...]
    issues: tuple[RowIssue, ...]
    notes: tuple[SourceRowNote, ...]
    original: int
    actor: str
    grant_version: int | None
    vintage: str | None = None
    captured_at: datetime | None = None
    capture_trusted: bool = False
    signer_reference: str | None = None
    expected_generation: int | None = None
    file_issue: RowIssue | None = None
    allow_zero_range: bool | None = None
    # The receipt instant that judged session state and finality. None: the writer reads its clock.
    received_at: datetime | None = None
    # Source percentage points by line, kept as private evidence. None: not kept or not supplied.
    change_percent: tuple[tuple[int, Decimal | None], ...] | None = None


@dataclass(frozen=True)
class Receipt:
    id: UUID
    series_id: UUID
    generation: int
    request_digest: str
    checksum: str
    source_name: str
    parser_version: str
    imported_at: datetime
    available_at: datetime | None
    counts: Counts
    status: str
    issues: tuple[RowIssue, ...]
    row_map: Mapping[str, object]
    replay: bool


@dataclass(frozen=True)
class Preview:
    series_id: UUID
    generation: int
    request_digest: str
    checksum: str
    source_name: str
    parser_version: str
    counts: Counts
    status: str
    issues: tuple[RowIssue, ...]
    row_map: Mapping[str, object]
    replay: bool


@dataclass(frozen=True)
class _BatchPlan:
    digest: str
    counts: Counts
    status: str
    issues: tuple[RowIssue, ...]
    entries: tuple[PlannedBar, ...]
    stored: Mapping[date, repository.StoredBar]
    authorities: Mapping[date, CorrectionAuthority]


_REJECTION_DETAILS = {
    "NOTHING_TO_WITHDRAW": "The session has no revision to withdraw.",
    "UNKNOWN_BAR": "The session has no revision to correct.",
    "AUTHORIZATION_REQUIRED": "The requested change requires correction authority.",
    "PREDECESSOR_MISMATCH": "The expected predecessor differs from the current revision.",
    "FINAL_VALUE_CONFLICT": "Changing finalized values requires correction authority.",
    "STALE_PARTIAL": "Reopening a final revision requires correction authority.",
}

_ISSUE_ORDER = attrgetter("location", "field", "rule")


def _receipt(row: Mapping[str, Any], issues: tuple[RowIssue, ...], *, replay: bool) -> Receipt:
    counts = Counts(**{name: row[name] for name in Counts.__dataclass_fields__})
    fields = Receipt.__dataclass_fields__.keys() - {"counts", "issues", "replay"}
    return Receipt(
        **{name: row[name] for name in fields},
        counts=counts,
        issues=tuple(sorted(issues, key=_ISSUE_ORDER)),
        replay=replay,
    )


def _plan_issue(entry: PlannedBar, rule: str) -> RowIssue:
    bar = entry.incoming
    location = bar.session_date.isoformat() if bar.row_number is None else str(bar.row_number)
    return RowIssue(
        location, "ROW", rule, Severity.ERROR, Disposition.REJECT, _REJECTION_DETAILS[rule]
    )


def _row_map(
    notes: tuple[SourceRowNote, ...],
    plan: tuple[PlannedBar, ...],
    revision_ids: Mapping[date, UUID],
) -> dict[str, object]:
    absent = dict(session_date=None, revision_id=None, evidence_kind=None)
    rows = [asdict(note) | absent for note in notes]
    for entry in plan:
        bar = entry.incoming
        revision_id = revision_ids.get(bar.session_date)
        if entry.outcome == Outcome.UNCHANGED and entry.predecessor is not None:
            revision_id = entry.predecessor.revision_id
        rows.append(
            dict(
                line=bar.row_number,
                session_date=bar.session_date.isoformat(),
                disposition=entry.outcome.value,
                rule=entry.rule,
                revision_id=str(revision_id) if revision_id is not None else None,
                evidence_kind=bar.evidence_kind.value,
            )
        )
    rows.sort(key=lambda row: (row["line"] is None, row["line"] or 0, row["session_date"] or ""))
    return {"version": 1, "rows": rows}


def _validate_request(request: BatchRequest) -> None:
    if request.file_issue is not None and (
        request.incoming
        or request.notes
        or request.original
        or request.file_issue.location != "FILE"
    ):
        raise InvalidInputError("A whole-file rejection requires one FILE issue and no rows")
    administrative = request.operation == "ADMINISTRATIVE"
    if administrative != (request.parser_version == ADMINISTRATIVE_PARSER) or (
        administrative
        and (
            not request.incoming
            or any(
                bar.authority is None or bar.authority.reference != request.source_name
                for bar in request.incoming
            )
        )
    ):
        raise InvalidAdministrativeRequestError()


class RevisionWriter:
    """Write revisions for one prepared series batch under the series lock."""

    def __init__(
        self, engine: Engine, *, clock: Clock, id_factory: Callable[[], UUID] = uuid4
    ) -> None:
        self._engine = engine
        self._clock = clock
        self._id_factory = id_factory

    def commit(self, request: BatchRequest) -> Receipt:
        """Commit a distinct request or return its prior receipt for an exact retry."""
        _validate_request(request)
        try:
            self.recover(request.series_id)
            with self._engine.begin() as conn:
                generation = repository.lock_series(conn, request.series_id)
                if generation is None:
                    raise SeriesNotFoundError("The requested series does not exist")
                plan = self._plan_batch(conn, request, generation)
                value = (
                    plan
                    if isinstance(plan, Receipt)
                    else self._store_batch(conn, request, generation, plan)
                )
            self.recover(request.series_id)
            if value.available_at is not None:
                return value
            # Another writer can publish this receipt before our recovery gets the lock.
            with self._engine.connect() as conn:
                available_at = repository.receipt_marker(conn, value.id)
            if available_at is None:
                raise RuntimeError("The committed receipt has no visibility marker")
            return replace(value, available_at=available_at)
        except (StorageDomainError, CanonicalValueError) as exc:
            raise InvalidInputError(str(exc)) from None

    def preview(self, request: BatchRequest) -> Preview:
        """Plan against a single database snapshot without publishing any rows."""
        _validate_request(request)
        try:
            with self._engine.connect() as conn:
                if conn.dialect.name == "postgresql":
                    conn.execution_options(
                        isolation_level="REPEATABLE READ", postgresql_readonly=True
                    )
                with conn.begin():
                    # The default SQLite driver mode does not begin a transaction on SELECT.
                    if conn.dialect.name == "sqlite":
                        driver = cast(SQLiteConnection, conn.connection.driver_connection)
                        if not driver.in_transaction:
                            conn.exec_driver_sql("BEGIN")
                    series = fetch_series(conn, request.series_id)
                    if series is None:
                        raise SeriesNotFoundError("The requested series does not exist")
                    generation = series.generation
                    plan = self._plan_batch(
                        conn, replace(request, expected_generation=None), generation
                    )
            if isinstance(plan, Receipt):
                fields = Preview.__dataclass_fields__.keys() - {"generation"}
                return Preview(
                    generation=generation, **{name: getattr(plan, name) for name in fields}
                )
            return Preview(
                request.series_id,
                generation,
                plan.digest,
                request.checksum,
                request.source_name,
                request.parser_version,
                plan.counts,
                plan.status,
                plan.issues,
                _row_map(request.notes, plan.entries, {}),
                replay=False,
            )
        except (StorageDomainError, CanonicalValueError) as exc:
            raise InvalidInputError(str(exc)) from None

    def recover(self, series_id: UUID) -> int:
        """Publish all pending receipts under one series lock and one clock reading."""
        with self._engine.connect() as conn:
            if repository.lock_series(conn, series_id) is None:
                raise SeriesNotFoundError("The requested series does not exist")
            pending = repository.unmarked_receipts(conn, series_id)
            if not pending:
                # Closing rolls back the no-op SQLite lock update.
                return 0
            instant = self._clock()
            last = repository.last_marker(conn, series_id)
            if (last is not None and instant < last) or any(
                instant < receipt.imported_at for receipt in pending
            ):
                raise PublicationPausedError()
            for receipt in pending:
                if not repository.mark_available(conn, receipt.id, instant):
                    raise RuntimeError("A pending receipt could not be marked available")
            conn.commit()
            return len(pending)

    def _plan_batch(
        self, conn: Connection, request: BatchRequest, generation: int
    ) -> Receipt | _BatchPlan:
        definition_hash, profile_hash = repository.series_identity(conn, request.series_id)
        authorities = {
            bar.session_date: bar.authority for bar in request.incoming if bar.authority is not None
        }
        digest = request_digest(
            definition_hash=definition_hash,
            profile_hash=profile_hash,
            checksum=request.checksum,
            parser_version=request.parser_version,
            operation=request.operation,
            vintage=request.vintage,
            captured_at=request.captured_at,
            capture_trusted=request.capture_trusted,
            signer_reference=request.signer_reference,
            authorities=authorities,
        )
        if request.allow_zero_range is not None:
            digest = canonical_hash(
                dict(
                    kind="csv-import-request",
                    version=1,
                    request_digest=digest,
                    allow_zero_range=request.allow_zero_range,
                )
            )
        prior = repository.find_receipt(conn, request.series_id, digest)
        if prior is not None:
            return _receipt(*prior, replay=True)
        if request.operation == "ADMINISTRATIVE" and repository.has_receipt_source(
            conn, request.series_id, ADMINISTRATIVE_PARSER, request.source_name
        ):
            raise AuthorizationReusedError()
        if request.expected_generation is not None and request.expected_generation != generation:
            raise StalePreviewError()

        labels = {bar.session_date for bar in request.incoming}
        stored = repository.current_revisions(conn, request.series_id, labels)
        for bar in request.incoming:
            existing = stored.get(bar.session_date)
            if existing is not None and (
                existing.timestamp != bar.timestamp or existing.session_start != bar.session_start
            ):
                raise ValueError("Incoming session bounds differ from the stored bar")
        current = {day: bar.revision for day, bar in stored.items() if bar.revision is not None}
        plan = plan_revisions(current, request.incoming)
        issues = (
            (request.file_issue,)
            if request.file_issue is not None
            else request.issues
            + tuple(_plan_issue(entry, entry.rule) for entry in plan if entry.rule is not None)
        )
        counts = summarize(
            plan,
            original=request.original,
            rejected_before=sum(note.disposition == "REJECTED" for note in request.notes),
            duplicates=sum(note.disposition == "DUPLICATE" for note in request.notes),
        )
        status = "WITH_ISSUES" if issues else "ACCEPTED"
        if request.file_issue is not None:
            status = "REJECTED"
        ordered = tuple(sorted(issues, key=_ISSUE_ORDER))
        return _BatchPlan(digest, counts, status, ordered, plan, stored, authorities)

    def _store_batch(
        self, conn: Connection, request: BatchRequest, generation: int, plan: _BatchPlan
    ) -> Receipt:
        # Store the instant that judged the batch. Publication then waits for the clock to reach it.
        receipt_id, imported_at = self._id_factory(), request.received_at or self._clock()
        if request.captured_at is not None and request.captured_at > imported_at:
            raise InvalidEvidenceError("FUTURE_CAPTURE")
        revision_ids = {
            entry.incoming.session_date: self._id_factory()
            for entry in plan.entries
            if entry.revision_no is not None
        }
        corrections = [
            dict(session_date=day.isoformat(), **asdict(correction))
            for day, correction in sorted(plan.authorities.items())
        ]
        authority = {
            name: getattr(request, name) for name in ("operation", "actor", "grant_version")
        }
        evidence_fields = ("vintage", "captured_at", "capture_trusted", "signer_reference")
        evidence = {name: getattr(request, name) for name in evidence_fields}
        if request.allow_zero_range is not None:
            evidence["allow_zero_range"] = request.allow_zero_range
        if request.change_percent is not None:
            evidence["change_percent"] = dict(unit="percentage_points", rows=request.change_percent)
        receipt_fields = ("series_id", "checksum", "source_name", "parser_version")
        row = dict(
            **{name: getattr(request, name) for name in receipt_fields},
            id=receipt_id,
            generation=generation + 1,
            request_digest=plan.digest,
            imported_at=imported_at,
            available_at=None,
            authority=json.loads(
                canonical_json(dict(version=1, corrections=corrections, **authority))
            ),
            evidence=json.loads(canonical_json(dict(version=1, **evidence))),
            row_map=_row_map(request.notes, plan.entries, revision_ids),
            status=plan.status,
            **asdict(plan.counts),
        )
        repository.insert_receipt(conn, row)
        issue_rows = [
            asdict(issue) | dict(id=self._id_factory(), import_id=receipt_id)
            for issue in plan.issues
        ]
        repository.insert_issues(conn, issue_rows)
        for entry in plan.entries:
            if entry.revision_no is not None:
                day = entry.incoming.session_date
                self._insert_revision(
                    conn,
                    request.series_id,
                    receipt_id,
                    entry,
                    revision_ids[day],
                    plan.stored.get(day),
                )
        repository.advance_generation(conn, request.series_id, generation + 1)
        return _receipt(row, plan.issues, replay=False)

    def _insert_revision(
        self,
        conn: Connection,
        series_id: UUID,
        receipt_id: UUID,
        entry: PlannedBar,
        revision_id: UUID,
        stored: repository.StoredBar | None,
    ) -> None:
        bar = entry.incoming
        bar_id = stored.bar_id if stored is not None else self._id_factory()
        if stored is None:
            bounds = dict(
                timestamp=bar.timestamp,
                session_date=bar.session_date,
                session_start=bar.session_start,
            )
            row = dict(id=bar_id, series_id=series_id, timeframe="1D", **bounds)
            repository.insert_bar(conn, row)
        withdrawn = bar.values is None
        values = (
            asdict(bar.values)
            if bar.values is not None
            else dict.fromkeys(("open", "high", "low", "close", "volume"))
        )
        fields = ("row_number", "is_final", "evidence_kind", "vintage", "published_at")
        previous_id = entry.predecessor.revision_id if entry.predecessor is not None else None
        revision = dict(
            **{name: getattr(bar, name) for name in fields},
            id=revision_id,
            bar_id=bar_id,
            revision_no=entry.revision_no,
            previous_id=previous_id,
            import_id=receipt_id,
            **values,
            withdrawn=withdrawn,
            validation="WITHDRAWN" if withdrawn else "ACCEPTED",
            content_hash=entry.content_hash,
        )
        repository.insert_revision(conn, revision)
