"""Authorize protected actions and load current grants from private settings."""

import json
import os
import re
from collections.abc import Callable, Sequence
from contextlib import ExitStack
from dataclasses import dataclass, fields
from datetime import datetime
from pathlib import Path
from stat import S_ISREG
from typing import Protocol
from uuid import uuid4

from trading_analysis.core.clock import Clock
from trading_analysis.core.errors import (
    AuditUnavailableError,
    ConfigurationError,
    UnauthorizedError,
)
from trading_analysis.domain.rights import (
    DestinationClass,
    Grant,
    Operation,
    Outcome,
    RightsDecision,
    RightsEvent,
    RightsRequest,
    decide,
)

_MAX_GRANTS_BYTES = 1024 * 1024
_GRANT_KEYS = {field.name for field in fields(Grant)}
_UTC_TIMESTAMP = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|\+00:00)")


class DecisionSink(Protocol):
    def append(self, event: RightsEvent) -> None: ...


class GrantSource(Protocol):
    def current_grants(self) -> Sequence[Grant]: ...


@dataclass(frozen=True)
class Authorization:
    request: RightsRequest
    decision: RightsDecision
    correlation_id: str


class RightsService:
    def __init__(
        self,
        grants: GrantSource,
        sink: DecisionSink,
        clock: Clock,
        new_correlation_id: Callable[[], str] = lambda: uuid4().hex,
    ) -> None:
        self._grants = grants
        self._sink = sink
        self._clock = clock
        self._new_correlation_id = new_correlation_id

    def authorize(self, request: RightsRequest) -> Authorization:
        decision, now = self._evaluate(request)
        correlation_id = self._new_correlation_id()
        if decision.record_required:
            self._record(request, decision, now, correlation_id)
        if decision.outcome is Outcome.DENY:
            raise UnauthorizedError(decision.reason.value)
        return Authorization(request, decision, correlation_id)

    def recheck(self, authorization: Authorization) -> None:
        """Reevaluate current rights immediately before publishing unpublished work."""
        request = authorization.request
        decision, now = self._evaluate(request)
        original = authorization.decision
        if decision.outcome is Outcome.DENY or (
            decision.record_required
            and (not original.record_required or decision.grant_version != original.grant_version)
        ):
            self._record(request, decision, now, authorization.correlation_id)
        if decision.outcome is Outcome.DENY:
            raise UnauthorizedError(decision.reason.value)

    def run[T](self, request: RightsRequest, action: Callable[[], T]) -> T:
        self.authorize(request)
        return action()

    def _evaluate(self, request: RightsRequest) -> tuple[RightsDecision, datetime]:
        grants = self._grants.current_grants()
        now = self._clock()
        return decide(request, grants, now), now

    def _record(
        self, request: RightsRequest, decision: RightsDecision, now: datetime, correlation_id: str
    ) -> None:
        event = RightsEvent(
            occurred_at=now,
            correlation_id=correlation_id,
            actor=request.actor,
            series_id=request.series_id,
            operation=request.operation,
            destination=request.destination,
            grant_version=decision.grant_version,
            outcome=decision.outcome,
            reason=decision.reason,
        )
        try:
            self._sink.append(event)
        except AuditUnavailableError:
            raise
        except Exception:
            raise AuditUnavailableError() from None


def _parse_grant(entry: object) -> Grant:
    if not isinstance(entry, dict) or entry.keys() != _GRANT_KEYS:
        raise ValueError("invalid grant fields")
    for key, enum in (("operations", Operation), ("destinations", DestinationClass)):
        values = entry[key]
        if not isinstance(values, list):
            raise ValueError("invalid grant operations or destinations")
        entry[key] = frozenset(enum(value) for value in values)
    if type(entry["revoked"]) is not bool or type(entry["access_record_required"]) is not bool:
        raise ValueError("invalid grant flags")
    expiry = entry["expires_at"]
    if expiry is not None:
        if not isinstance(expiry, str) or not _UTC_TIMESTAMP.fullmatch(expiry):
            raise ValueError("invalid grant expiry")
        entry["expires_at"] = datetime.fromisoformat(expiry)
    return Grant(**entry)


def _unique_members(pairs: list[tuple[str, object]]) -> dict[str, object]:
    members = dict(pairs)
    if len(members) != len(pairs):
        raise ValueError("duplicate grants file member")
    return members


def _open_grants(filename: str, flags: int) -> int:
    # Walk by directory descriptor so a symlink cannot redirect any part of the open.
    path = Path(filename)
    parents = path.parts[1:-1] if path.is_absolute() else path.parts[:-1]
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        directory = os.open(path.anchor or ".", directory_flags)
        stack.callback(os.close, directory)
        for parent in parents:
            directory = os.open(parent, directory_flags, dir_fd=directory)
            stack.callback(os.close, directory)
        return os.open(path.name, flags | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)


class FileGrantSource:
    def __init__(self, path: Path) -> None:
        self._path = path

    def current_grants(self) -> Sequence[Grant]:
        """Read and validate one bounded snapshot of the current grants."""
        try:
            try:
                stream = open(self._path, "rb", opener=_open_grants)
            except FileNotFoundError:
                return ()
            with stream:
                if not S_ISREG(os.fstat(stream.fileno()).st_mode):
                    raise ValueError("expected a regular grants file")
                payload = stream.read(_MAX_GRANTS_BYTES + 1)
            if len(payload) > _MAX_GRANTS_BYTES:
                raise ValueError("grants file exceeds size limit")
            document = json.loads(payload.decode("utf-8"), object_pairs_hook=_unique_members)
            if (
                not isinstance(document, dict)
                or document.keys() != {"version", "grants"}
                or type(document["version"]) is not int
                or document["version"] != 1
                or not isinstance(document["grants"], list)
            ):
                raise ValueError("unsupported grants file version")
            return tuple(_parse_grant(entry) for entry in document["grants"])
        except (OSError, ValueError, RecursionError):
            raise ConfigurationError("rights_grants (invalid)") from None
