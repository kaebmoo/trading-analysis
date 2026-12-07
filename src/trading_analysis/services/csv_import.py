"""Prepare synthetic daily CSV bytes for revision planning and publication."""

import hashlib
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import Engine

from trading_analysis.core.clock import Clock
from trading_analysis.core.errors import UnknownCorrectionError
from trading_analysis.data.importers import csv_parser
from trading_analysis.data.repositories.registry import fetch_series
from trading_analysis.data.validators.rows import validate_rows
from trading_analysis.data.validators.sessions import classify_sessions
from trading_analysis.domain.bars import Disposition, RowIssue, Severity
from trading_analysis.domain.finality import (
    BatchEvidence,
    Candidate,
    EvidenceKind,
    FinalityPolicy,
    FinalityState,
    evaluate_finality,
    may_witness,
    policy_from_rules,
)
from trading_analysis.domain.registry import SeriesNotFoundError
from trading_analysis.domain.revisions import BarValues, CorrectionAuthority, IncomingBar
from trading_analysis.domain.sessions import ProfileError
from trading_analysis.services import importing
from trading_analysis.services.profiles import ProfileService


@dataclass(frozen=True)
class CsvImportRequest:
    series_id: UUID
    data: bytes
    source_name: str
    actor: str
    grant_version: int | None
    allow_zero_range: bool = False
    corrections: Mapping[date, CorrectionAuthority] = field(default_factory=dict)
    captured_at: datetime | None = None
    capture_trusted: bool = False
    signer_reference: str | None = None
    vintage: str | None = None
    expected_generation: int | None = None


class CsvImportService:
    """Import or preview a bounded daily CSV for an existing series."""

    def __init__(
        self,
        engine: Engine,
        *,
        clock: Clock,
        csv_profile: csv_parser.CsvProfile = csv_parser.SYNTHETIC_DAILY_PROFILE,
        max_bytes: int,
        max_rows: int,
        id_factory: Callable[[], UUID] = uuid4,
    ) -> None:
        self._engine = engine
        self._clock = clock
        self._csv_profile = csv_profile
        self._max_bytes = max_bytes
        self._max_rows = max_rows
        self._profiles = ProfileService(engine, clock=clock)
        self._writer = importing.RevisionWriter(engine, clock=clock, id_factory=id_factory)

    def preview(self, request: CsvImportRequest) -> importing.Preview:
        """Show the planned import at the current series generation."""
        return self._writer.preview(self._prepare(request))

    def commit(self, request: CsvImportRequest) -> importing.Receipt:
        """Commit the prepared receipt and any accepted revisions."""
        return self._writer.commit(self._prepare(request))

    def _prepare(self, request: CsvImportRequest) -> importing.BatchRequest:
        if len(request.data) > self._max_bytes:
            raise csv_parser.FileTooLargeError
        with self._engine.connect() as conn:
            series = fetch_series(conn, request.series_id)
        if series is None:
            raise SeriesNotFoundError("The requested series does not exist")

        batch = importing.BatchRequest(
            series_id=request.series_id,
            operation="IMPORT",
            checksum=hashlib.sha256(request.data).hexdigest(),
            source_name=request.source_name,
            parser_version=self._csv_profile.parser_version,
            incoming=(),
            issues=(),
            notes=(),
            original=0,
            actor=request.actor,
            grant_version=request.grant_version,
            vintage=request.vintage,
            captured_at=request.captured_at,
            capture_trusted=request.capture_trusted,
            signer_reference=request.signer_reference,
            expected_generation=request.expected_generation,
            allow_zero_range=request.allow_zero_range,
        )
        try:
            parsed = csv_parser.parse_csv(
                request.data, self._csv_profile, max_bytes=self._max_bytes, max_rows=self._max_rows
            )
        except csv_parser.CsvFileError as error:
            issue = RowIssue(
                "FILE", "FILE", error.rule, Severity.ERROR, Disposition.REJECT, error.message
            )
            return replace(batch, file_issue=issue)

        validated = validate_rows(parsed.rows, allow_zero_range=request.allow_zero_range)
        received_at = self._clock()
        try:
            profile = self._profiles.get_profile(series.profile_id)
            sessions = classify_sessions(validated.accepted, profile, received_at=received_at)
        except ProfileError:
            profile = None
            sessions = classify_sessions(validated.accepted, None, received_at=received_at)
        policy = policy_from_rules(profile.rules) if profile else FinalityPolicy(frozenset(), False)
        candidates = [
            Candidate(item.row.line, item.session, batch.checksum) for item in sessions.scheduled
        ]
        evidence = BatchEvidence(received_at, request.captured_at, request.capture_trusted)
        decisions = evaluate_finality(candidates, policy, evidence)

        issues = [*parsed.issues, *validated.issues, *sessions.issues]
        incoming = []
        for entry, candidate, decision in zip(
            sessions.scheduled, candidates, decisions, strict=True
        ):
            row, session = entry.row, entry.session
            if decision.state == FinalityState.QUARANTINE:
                issue = RowIssue(
                    str(row.line),
                    "ROW",
                    decision.reason,
                    Severity.ERROR,
                    Disposition.QUARANTINE,
                    "The row has ineligible finality evidence.",
                )
                issues.append(issue)
                continue
            assert session.end is not None and session.start is not None
            assert decision.evidence_kind is not None
            incoming.append(
                IncomingBar(
                    row.session_date,
                    session.end,
                    session.start,
                    row.line,
                    BarValues(row.open, row.high, row.low, row.close, row.volume),
                    decision.state == FinalityState.FINAL,
                    decision.evidence_kind,
                    vintage=request.vintage,
                    authority=request.corrections.get(row.session_date),
                    witness_from=session.finality_boundary
                    if decision.evidence_kind == EvidenceKind.LATER_ROW
                    else None,
                    may_witness=may_witness(candidate, policy, evidence),
                )
            )
        if request.corrections.keys() - {bar.session_date for bar in incoming}:
            raise UnknownCorrectionError()
        notes = [
            importing.SourceRowNote(int(issue.location), "REJECTED", issue.rule)
            for issue in issues
            if issue.disposition in (Disposition.REJECT, Disposition.QUARANTINE)
        ]
        notes.extend(
            importing.SourceRowNote(line, "DUPLICATE", None) for line in validated.duplicate_lines
        )
        # The parser reads this column only where the CSV profile permits keeping it.
        percents = sorted((row.line, row.change_percent) for row in parsed.rows)
        return replace(
            batch,
            incoming=tuple(incoming),
            issues=tuple(issues),
            notes=tuple(notes),
            original=parsed.original,
            received_at=received_at,
            change_percent=tuple(percents)
            if any(value is not None for _, value in percents)
            else None,
        )
