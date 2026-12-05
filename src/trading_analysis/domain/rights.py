"""Pure rights policy and its validated inputs and decisions."""

import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import UUID

Operation = StrEnum(
    "Operation", "QUERY RECEIPT_READ PREVIEW IMPORT REPLAY SYNC BACKUP REPORT API LLM TELEGRAM"
)
DestinationClass = StrEnum(
    "DestinationClass",
    "LOCAL_SESSION LOCAL_DATABASE LOCAL_FILE BACKUP API_RESPONSE LLM TELEGRAM UNKNOWN",
)


class Outcome(StrEnum):
    ALLOW = "ALLOW"
    DENY = "DENY"


class ReasonCode(StrEnum):
    PERMITTED = "PERMITTED"
    GRANT_MISSING = "GRANT_MISSING"
    GRANT_AMBIGUOUS = "GRANT_AMBIGUOUS"
    GRANT_EXPIRED = "GRANT_EXPIRED"
    GRANT_REVOKED = "GRANT_REVOKED"
    OPERATION_NOT_GRANTED = "OPERATION_NOT_GRANTED"
    DESTINATION_NOT_GRANTED = "DESTINATION_NOT_GRANTED"
    DESTINATION_UNKNOWN = "DESTINATION_UNKNOWN"


_READ_ONLY = frozenset({Operation.QUERY, Operation.RECEIPT_READ, Operation.PREVIEW})
_ACTOR_PATTERN = "[a-z][a-z0-9_-]{0,31}"


def _require_utc(value: datetime) -> None:
    if not isinstance(value, datetime) or value.utcoffset() != timedelta(0):
        raise ValueError("expected a UTC-aware datetime")


def _require_pattern(value: str, pattern: str, message: str) -> None:
    if not isinstance(value, str) or re.fullmatch(pattern, value) is None:
        raise ValueError(message)


def _validate_identity(actor: str, profile: str) -> None:
    _require_pattern(actor, _ACTOR_PATTERN, "invalid actor alias")
    _require_pattern(profile, "[a-z0-9][a-z0-9_-]{0,63}", "invalid rights profile")


def _validate_target(series_id: UUID, operation: Operation, destination: DestinationClass) -> None:
    if not isinstance(series_id, UUID):
        raise ValueError("invalid series identifier")
    if not isinstance(operation, Operation) or not isinstance(destination, DestinationClass):
        raise ValueError("invalid operation or destination")


def _validate_version(version: int) -> None:
    if type(version) is not int or version < 1:
        raise ValueError("invalid grant version")


@dataclass(frozen=True)
class Grant:
    rights_profile: str
    actor: str
    grant_version: int
    operations: frozenset[Operation]
    destinations: frozenset[DestinationClass]
    expires_at: datetime | None
    revoked: bool
    access_record_required: bool

    def __post_init__(self) -> None:
        _validate_identity(self.actor, self.rights_profile)
        _validate_version(self.grant_version)
        if DestinationClass.UNKNOWN in self.destinations:
            raise ValueError("cannot grant an unknown destination")
        if self.expires_at is not None:
            _require_utc(self.expires_at)


@dataclass(frozen=True)
class RightsRequest:
    actor: str
    series_id: UUID
    rights_profile: str
    operation: Operation
    destination: DestinationClass
    caller_claims_local: bool = False

    def __post_init__(self) -> None:
        _validate_identity(self.actor, self.rights_profile)
        _validate_target(self.series_id, self.operation, self.destination)


@dataclass(frozen=True)
class RightsDecision:
    outcome: Outcome
    reason: ReasonCode
    grant_version: int | None
    record_required: bool


@dataclass(frozen=True)
class RightsEvent:
    occurred_at: datetime
    correlation_id: str
    actor: str
    series_id: UUID
    operation: Operation
    destination: DestinationClass
    grant_version: int | None
    outcome: Outcome
    reason: ReasonCode

    def __post_init__(self) -> None:
        _require_utc(self.occurred_at)
        _require_pattern(self.correlation_id, "[0-9a-f]{32}", "invalid correlation identifier")
        _require_pattern(self.actor, _ACTOR_PATTERN, "invalid actor alias")
        _validate_target(self.series_id, self.operation, self.destination)
        if self.grant_version is not None:
            _validate_version(self.grant_version)
        if not isinstance(self.outcome, Outcome) or not isinstance(self.reason, ReasonCode):
            raise ValueError("invalid outcome or reason")


def decide(request: RightsRequest, grants: Sequence[Grant], now: datetime) -> RightsDecision:
    """Evaluate current rights and whether the decision requires recording."""
    _require_utc(now)
    if request.destination is DestinationClass.UNKNOWN:
        return RightsDecision(Outcome.DENY, ReasonCode.DESTINATION_UNKNOWN, None, True)
    candidates = [
        grant
        for grant in grants
        if grant.rights_profile == request.rights_profile and grant.actor == request.actor
    ]
    current = max(candidates, key=lambda grant: grant.grant_version, default=None)
    if current is None:
        return RightsDecision(Outcome.DENY, ReasonCode.GRANT_MISSING, None, True)
    version = current.grant_version
    if sum(grant.grant_version == version for grant in candidates) > 1:
        return RightsDecision(Outcome.DENY, ReasonCode.GRANT_AMBIGUOUS, None, True)
    if current.revoked:
        reason = ReasonCode.GRANT_REVOKED
    elif current.expires_at is not None and now >= current.expires_at:
        reason = ReasonCode.GRANT_EXPIRED
    elif request.operation not in current.operations:
        reason = ReasonCode.OPERATION_NOT_GRANTED
    elif request.destination not in current.destinations:
        reason = ReasonCode.DESTINATION_NOT_GRANTED
    else:
        private_read = (
            request.operation in _READ_ONLY
            and request.destination is DestinationClass.LOCAL_SESSION
            and not current.access_record_required
        )
        return RightsDecision(Outcome.ALLOW, ReasonCode.PERMITTED, version, not private_read)
    return RightsDecision(Outcome.DENY, reason, version, True)
