"""Evaluate C4 finality for scheduled rows of one series and session profile."""

from bisect import bisect_left
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from typing import TypedDict, cast

from trading_analysis.core.errors import InvalidInputError
from trading_analysis.domain.sessions import SessionResolution


class EvidenceKind(StrEnum):
    PARTIAL = "PARTIAL"
    EXPORT = "EXPORT"
    LATER_ROW = "LATER_ROW"
    PROVIDER = "PROVIDER"
    WITHDRAWAL = "WITHDRAWAL"


class FinalityState(StrEnum):
    PARTIAL = "PARTIAL"
    FINAL = "FINAL"
    QUARANTINE = "QUARANTINE"


@dataclass(frozen=True)
class FinalityPolicy:
    trusted_evidence: frozenset[EvidenceKind]
    refresh_guarantee: bool


class _FinalityRules(TypedDict):
    trusted_evidence: list[str]
    refresh_guarantee: bool


def policy_from_rules(rules: Mapping[str, object]) -> FinalityPolicy:
    """Extract the finality policy from validated session rules."""
    finality = cast("_FinalityRules", rules["finality"])
    return FinalityPolicy(
        frozenset(EvidenceKind(kind) for kind in finality["trusted_evidence"]),
        finality["refresh_guarantee"],
    )


@dataclass(frozen=True)
class Candidate:
    line: int
    session: SessionResolution
    export_id: str
    provider_final: bool | None = None
    published_at: datetime | None = None

    def __post_init__(self) -> None:
        if (
            self.session.status != "OPEN"
            or self.session.start is None
            or self.session.end is None
            or self.session.finality_boundary is None
        ):
            raise ValueError("A finality candidate requires an open session with complete bounds.")


@dataclass(frozen=True)
class BatchEvidence:
    received_at: datetime
    captured_at: datetime | None = None
    capture_trusted: bool = False


@dataclass(frozen=True)
class FinalityDecision:
    line: int
    state: FinalityState
    evidence_kind: EvidenceKind | None
    reason: str
    witness_line: int | None = None


class InvalidEvidenceError(InvalidInputError):
    """Reject invalid batch evidence with a stable rule and a safe message."""

    def __init__(self, rule: str) -> None:
        super().__init__("Invalid finality evidence.")
        self.rule = rule


def _validate_batch(candidates: Sequence[Candidate], evidence: BatchEvidence) -> None:
    received, captured = evidence.received_at, evidence.captured_at
    if received.utcoffset() != timedelta(0):
        raise InvalidEvidenceError("NON_UTC_RECEIPT")
    if captured is not None:
        if captured.utcoffset() != timedelta(0):
            raise InvalidEvidenceError("NON_UTC_CAPTURE")
        if captured > received:
            raise InvalidEvidenceError("FUTURE_CAPTURE")
    elif evidence.capture_trusted:
        raise InvalidEvidenceError("CAPTURE_WITHOUT_TIME")
    if len({row.line for row in candidates}) != len(candidates) or len(
        {row.session.label for row in candidates}
    ) != len(candidates):
        raise InvalidEvidenceError("DUPLICATE_CANDIDATE")


def _quarantine_reason(row: Candidate, received: datetime) -> str | None:
    start = row.session.start
    assert start is not None
    if received < start:
        return "FUTURE_SESSION"
    if row.published_at is not None and row.published_at > received:
        return "FUTURE_PUBLICATION"
    return None


def may_witness(row: Candidate, policy: FinalityPolicy, evidence: BatchEvidence) -> bool:
    """Whether this row, once accepted, may confirm an earlier label of its export."""
    start = row.session.start
    assert start is not None
    return (
        policy.refresh_guarantee
        and EvidenceKind.LATER_ROW in policy.trusted_evidence
        and _quarantine_reason(row, evidence.received_at) is None
        and (evidence.captured_at is None or start <= evidence.captured_at)
    )


def _decide(
    row: Candidate,
    policy: FinalityPolicy,
    evidence: BatchEvidence,
    quarantine_reason: str | None,
    witnesses: Sequence[tuple[datetime, int]],
) -> FinalityDecision:
    if quarantine_reason is not None:
        return FinalityDecision(row.line, FinalityState.QUARANTINE, None, quarantine_reason)
    if row.provider_final is False:
        return FinalityDecision(
            row.line, FinalityState.PARTIAL, EvidenceKind.PARTIAL, "EXPLICIT_PARTIAL"
        )

    boundary = row.session.finality_boundary
    assert boundary is not None
    if evidence.received_at < boundary:
        return FinalityDecision(
            row.line, FinalityState.PARTIAL, EvidenceKind.PARTIAL, "BEFORE_BOUNDARY"
        )
    if row.provider_final is True and EvidenceKind.PROVIDER in policy.trusted_evidence:
        return FinalityDecision(
            row.line, FinalityState.FINAL, EvidenceKind.PROVIDER, "PROVIDER_FLAG"
        )
    capture = evidence.captured_at
    if (
        EvidenceKind.EXPORT in policy.trusted_evidence
        and evidence.capture_trusted
        and (capture is not None and boundary <= capture)
    ):
        return FinalityDecision(
            row.line, FinalityState.FINAL, EvidenceKind.EXPORT, "TRUSTED_CAPTURE"
        )

    index = bisect_left(witnesses, boundary, key=lambda witness: witness[0])
    if index < len(witnesses) and witnesses[index][1] == row.line:
        index += 1
    if index < len(witnesses):
        return FinalityDecision(
            row.line,
            FinalityState.FINAL,
            EvidenceKind.LATER_ROW,
            "LATER_ROW_WITNESS",
            witnesses[index][1],
        )
    return FinalityDecision(
        row.line, FinalityState.PARTIAL, EvidenceKind.PARTIAL, "NO_TRUSTED_EVIDENCE"
    )


def evaluate_finality(
    candidates: Sequence[Candidate], policy: FinalityPolicy, evidence: BatchEvidence
) -> tuple[FinalityDecision, ...]:
    """Return input-ordered decisions or raise InvalidEvidenceError for the whole batch.

    A LATER_ROW decision is provisional. Revision planning keeps it only while a
    witness row is accepted against the stored revisions.
    """
    _validate_batch(candidates, evidence)
    quarantined: dict[int, str] = {}
    witnesses: dict[str, list[tuple[datetime, int]]] = {}
    for row in candidates:
        reason = _quarantine_reason(row, evidence.received_at)
        if reason is not None:
            quarantined[row.line] = reason
        elif may_witness(row, policy, evidence):
            start = row.session.start
            assert start is not None
            witnesses.setdefault(row.export_id, []).append((start, row.line))
    for eligible in witnesses.values():
        eligible.sort()
    return tuple(
        _decide(row, policy, evidence, quarantined.get(row.line), witnesses.get(row.export_id, ()))
        for row in candidates
    )
