"""Plan successor revisions and identify import requests from canonical inputs."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from trading_analysis.core.canonical import canonical_hash
from trading_analysis.domain.finality import EvidenceKind


@dataclass(frozen=True)
class BarValues:
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal | None


@dataclass(frozen=True)
class CorrectionAuthority:
    reference: str
    reason_code: str
    expected_predecessor: UUID | None = None

    def __post_init__(self) -> None:
        for label in (self.reference, self.reason_code):
            if not 1 <= len(label) <= 255 or "\x00" in label:
                raise ValueError("Expected a nonempty UTF-8 label of at most 255 characters")
            label.encode("utf-8")
        if not self.reason_code.isupper():
            raise ValueError("Expected an uppercase correction reason code")


@dataclass(frozen=True)
class IncomingBar:
    session_date: date
    timestamp: datetime
    session_start: datetime
    row_number: int | None
    values: BarValues | None
    is_final: bool
    evidence_kind: EvidenceKind
    vintage: str | None = None
    published_at: datetime | None = None
    authority: CorrectionAuthority | None = None
    # C4 later-row evidence: an accepted row of this batch must start at or after this boundary.
    witness_from: datetime | None = None
    may_witness: bool = False

    def __post_init__(self) -> None:
        bounds = [self.timestamp, self.session_start]
        if self.witness_from is not None:
            bounds.append(self.witness_from)
        if any(instant.utcoffset() != timedelta(0) for instant in bounds):
            raise ValueError("Session bounds must be UTC-aware")
        if self.session_start >= self.timestamp:
            raise ValueError("Session start must precede its scheduled end")
        if self.values is None:
            valid = not self.is_final and self.evidence_kind == EvidenceKind.WITHDRAWAL
        elif self.is_final:
            valid = self.evidence_kind in (
                EvidenceKind.EXPORT,
                EvidenceKind.LATER_ROW,
                EvidenceKind.PROVIDER,
            )
        else:
            valid = self.evidence_kind == EvidenceKind.PARTIAL
        if not valid:
            raise ValueError(
                "Bar values, finality and evidence must describe the same revision state"
            )
        if self.evidence_kind == EvidenceKind.LATER_ROW and self.row_number is None:
            raise ValueError("LATER_ROW evidence requires a source row number")
        if (self.evidence_kind == EvidenceKind.LATER_ROW) != (self.witness_from is not None):
            raise ValueError("LATER_ROW evidence and a witness boundary require each other")


@dataclass(frozen=True)
class CurrentRevision:
    revision_id: UUID
    revision_no: int
    content_hash: str
    is_final: bool
    withdrawn: bool


class Outcome(StrEnum):
    INSERTED = "INSERTED"
    UPDATED = "UPDATED"
    UNCHANGED = "UNCHANGED"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class PlannedBar:
    incoming: IncomingBar
    outcome: Outcome
    content_hash: str
    predecessor: CurrentRevision | None
    revision_no: int | None
    rule: str | None


@dataclass(frozen=True)
class Counts:
    original: int
    valid: int
    rejected: int
    duplicates: int
    inserted: int
    updated: int
    unchanged: int
    first_end: datetime | None
    last_end: datetime | None


def _values_payload(values: BarValues | None) -> dict[str, Decimal | None]:
    if values is None:
        return dict(open=None, high=None, low=None, close=None, volume=None)
    return dict(
        open=values.open, high=values.high, low=values.low, close=values.close, volume=values.volume
    )


def content_hash(values: BarValues | None, *, is_final: bool, withdrawn: bool) -> str:
    """Hash semantic bar state using canonical decimal text and explicit nulls."""
    return canonical_hash(
        dict(
            kind="bar-state",
            version=1,
            **_values_payload(None if withdrawn else values),
            is_final=is_final,
            withdrawn=withdrawn,
            validation="WITHDRAWN" if withdrawn else "ACCEPTED",
        )
    )


def _rejection(bar: IncomingBar, prior: CurrentRevision | None, digest: str) -> str | None:
    if prior is None:
        if bar.values is None:
            return "NOTHING_TO_WITHDRAW"
        return "UNKNOWN_BAR" if bar.row_number is None else None
    if bar.row_number is None:
        if bar.authority is None:
            return "AUTHORIZATION_REQUIRED"
        if bar.authority.expected_predecessor != prior.revision_id:
            return "PREDECESSOR_MISMATCH"
    if digest == prior.content_hash or bar.authority is not None:
        return None
    if prior.withdrawn or bar.values is None:
        return "AUTHORIZATION_REQUIRED"
    if prior.is_final:
        return "FINAL_VALUE_CONFLICT" if bar.is_final else "STALE_PARTIAL"
    return None


def plan_revisions(
    current: Mapping[date, CurrentRevision], incoming: Sequence[IncomingBar]
) -> tuple[PlannedBar, ...]:
    """Plan in session-date order. Raise ValueError for a repeated session date.

    A LATER_ROW bar stays final only if this plan accepts a row that may witness it.
    Without one it is planned as PARTIAL, so a rejected row never confirms another.
    """
    if len({bar.session_date for bar in incoming}) != len(incoming):
        raise ValueError("A batch may address each session date only once")
    plan = []
    witness: datetime | None = None
    # A witness starts after the bar it confirms, so settle the latest sessions first.
    for bar in sorted(incoming, key=lambda bar: bar.session_start, reverse=True):
        if bar.witness_from is not None and (witness is None or witness < bar.witness_from):
            bar = replace(
                bar, is_final=False, evidence_kind=EvidenceKind.PARTIAL, witness_from=None
            )
        prior = current.get(bar.session_date)
        digest = content_hash(bar.values, is_final=bar.is_final, withdrawn=bar.values is None)
        rule = _rejection(bar, prior, digest)
        if rule is not None:
            planned = PlannedBar(bar, Outcome.REJECTED, digest, prior, None, rule)
        elif prior is None:
            planned = PlannedBar(bar, Outcome.INSERTED, digest, None, 1, None)
        elif digest == prior.content_hash:
            planned = PlannedBar(bar, Outcome.UNCHANGED, digest, prior, None, None)
        else:
            planned = PlannedBar(bar, Outcome.UPDATED, digest, prior, prior.revision_no + 1, None)
        if witness is None and bar.may_witness and planned.outcome != Outcome.REJECTED:
            witness = bar.session_start
        plan.append(planned)
    return tuple(sorted(plan, key=lambda entry: entry.incoming.session_date))


def _authority_payload(authority: CorrectionAuthority) -> dict[str, str | UUID | None]:
    return dict(
        reference=authority.reference,
        reason_code=authority.reason_code,
        expected_predecessor=authority.expected_predecessor,
    )


def request_digest(
    *,
    definition_hash: str,
    profile_hash: str,
    checksum: str,
    parser_version: str,
    operation: str,
    vintage: str | None,
    captured_at: datetime | None,
    capture_trusted: bool,
    signer_reference: str | None,
    authorities: Mapping[date, CorrectionAuthority],
) -> str:
    """Identify a request from its inputs and evidence, using canonical UTC instants."""
    return canonical_hash(
        dict(
            kind="import-request",
            version=1,
            definition_hash=definition_hash,
            profile_hash=profile_hash,
            checksum=checksum,
            parser_version=parser_version,
            operation=operation,
            vintage=vintage,
            captured_at=captured_at,
            capture_trusted=capture_trusted,
            signer_reference=signer_reference,
            authorities=[
                dict(session_date=day.isoformat(), **_authority_payload(authority))
                for day, authority in sorted(authorities.items())
            ],
        )
    )


def administrative_checksum(incoming: Sequence[IncomingBar]) -> str:
    """Hash administrative records. Raise ValueError for missing authority or source rows."""
    records = []
    for bar in sorted(incoming, key=lambda bar: bar.session_date):
        if bar.row_number is not None or bar.authority is None:
            raise ValueError("An administrative record requires authority and a null row number")
        records.append(
            dict(
                session_date=bar.session_date.isoformat(),
                action="WITHDRAW" if bar.values is None else "CORRECT",
                values=None if bar.values is None else _values_payload(bar.values),
                is_final=bar.is_final,
                evidence_kind=bar.evidence_kind,
                **_authority_payload(bar.authority),
            )
        )
    return canonical_hash(dict(kind="administrative-batch", version=1, records=records))


def summarize(
    plan: Sequence[PlannedBar], *, original: int, rejected_before: int, duplicates: int
) -> Counts:
    """Summarize receipt counts and accepted ends. Raise ValueError for an unbalanced count."""
    totals = dict.fromkeys(Outcome, 0)
    ends = []
    for entry in plan:
        totals[entry.outcome] += 1
        if entry.outcome != Outcome.REJECTED:
            ends.append(entry.incoming.timestamp)
    inserted, updated, unchanged = (
        totals[kind] for kind in (Outcome.INSERTED, Outcome.UPDATED, Outcome.UNCHANGED)
    )
    valid = inserted + updated + unchanged
    rejected = rejected_before + totals[Outcome.REJECTED]
    if original != valid + rejected + duplicates:
        raise ValueError("Original count must equal valid, rejected and duplicate counts combined")
    first_end, last_end = min(ends, default=None), max(ends, default=None)
    return Counts(
        original, valid, rejected, duplicates, inserted, updated, unchanged, first_end, last_end
    )
