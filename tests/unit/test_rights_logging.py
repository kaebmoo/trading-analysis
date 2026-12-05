"""TC-011b/c service checks with a real log. Run permission cases as non-root."""

import json
import os
import sqlite3
from collections.abc import Callable
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from typing import cast

import pytest

from tests.unit.test_audit_log import LOG, file_snapshot, full_disk
from tests.unit.test_rights_policy import (
    ACTOR,
    CORRELATION,
    GRANT,
    NOW,
    PROFILE,
    REQUEST,
    REVOKED_V2,
    SERIES,
    invalid_grants,
    matching_grant,
)
from trading_analysis.core.errors import AuditUnavailableError, UnauthorizedError
from trading_analysis.domain.rights import DestinationClass as Dest
from trading_analysis.domain.rights import Grant, RightsEvent, RightsRequest
from trading_analysis.domain.rights import Operation as Op
from trading_analysis.services.audit_log import JsonlAuditLog
from trading_analysis.services.rights import RightsService

READS = (Op.QUERY, Op.RECEIPT_READ, Op.PREVIEW)
PREVIEW = replace(REQUEST, operation=Op.PREVIEW)
IMPORT = replace(REQUEST, operation=Op.IMPORT, destination=Dest.LOCAL_DATABASE)
TELEGRAM = replace(REQUEST, operation=Op.TELEGRAM, destination=Dest.TELEGRAM)
REPORT = replace(REQUEST, operation=Op.REPORT, destination=Dest.LOCAL_FILE)
REDIRECTED = replace(REQUEST, destination=Dest.LOCAL_FILE)


class Boundary:
    def __init__(self, root: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.root, self.path = root, root / LOG
        self.monkeypatch = monkeypatch
        self.grants: tuple[Grant, ...] = ()
        self.now = NOW
        self.log = JsonlAuditLog(root, LOG)
        self.attempts = 0
        self.protected: list[list[dict[str, object]]] = []
        self.rights = RightsService(self, self, lambda: self.now, lambda: CORRELATION)

    def current_grants(self) -> tuple[Grant, ...]:
        return self.grants

    def permit(self, request: RightsRequest, *, record: bool = False) -> None:
        grant = matching_grant(request.operation, request.destination)
        self.grants = (replace(grant, access_record_required=record),)

    def set_log_state(self, state: str) -> None:
        self.log = JsonlAuditLog(self.root, LOG, enabled=state != "disabled")
        if state in {"working", "disabled"}:
            return
        self.path.parent.parent.mkdir(mode=0o700, exist_ok=True)
        self.path.parent.mkdir(mode=0o700, exist_ok=True)
        if not self.path.exists():
            self.path.touch(mode=0o600)
        if state == "full":
            self.monkeypatch.setattr(os, "write", full_disk)
        elif state == "symlinked":
            target = self.path.rename(self.root / "synthetic-target.jsonl")
            self.path.symlink_to(target)
        else:
            self.path.chmod({"unprotected": 0o644, "unwritable": 0o400}[state])

    def append(self, event: RightsEvent) -> None:
        self.attempts += 1
        self.log.append(event)

    def lines(self) -> list[dict[str, object]]:
        data = self.path.read_bytes() if self.path.exists() else b""
        return [json.loads(line) for line in data.splitlines()]

    def protect(self) -> str:
        self.protected.append(self.lines())
        return "synthetic result"

    def run(self, request: RightsRequest) -> str:
        return self.rights.run(request, self.protect)

    def assert_blocked(self, action: Callable[[], object], exit_code: int, reason: str) -> None:
        if exit_code == 4:
            with pytest.raises(AuditUnavailableError) as failure:
                action()
            error = failure.value
            assert (error.code, error.exit_code) == ("AUDIT_UNAVAILABLE", 4)
            assert str(error) == "rights audit log unavailable"
            for canary in (str(self.root), ACTOR, str(SERIES), PROFILE):
                assert canary not in str(error)
        else:
            assert exit_code == 3
            with pytest.raises(UnauthorizedError) as denied:
                action()
            assert (denied.value.code, denied.value.exit_code) == ("UNAUTHORIZED", 3)
            assert str(denied.value) == reason
        assert self.protected == []


def expected_event(
    request: RightsRequest,
    outcome: str = "ALLOW",
    reason: str = "PERMITTED",
    version: int | None = 1,
) -> dict[str, object]:
    return {
        "occurred_at": "2027-01-01T00:00:00.000000Z",
        "correlation_id": "0123456789abcdef0123456789abcdef",
        "actor": "synthetic-owner",
        "series_id": "00000000-0000-0000-0000-000000000011",
        "operation": request.operation.value,
        "destination": request.destination.value,
        "grant_version": version,
        "outcome": outcome,
        "reason": reason,
    }


@pytest.fixture
def boundary(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Boundary:
    return Boundary(tmp_path, monkeypatch)


def test_tc_011b_denied_import(boundary: Boundary) -> None:
    boundary.assert_blocked(lambda: boundary.run(IMPORT), 3, "GRANT_MISSING")
    assert boundary.attempts == 1
    expected = expected_event(IMPORT, "DENY", "GRANT_MISSING", None)
    expected.update(operation="import", destination="local_database")
    assert boundary.lines() == [expected]


def test_tc_011b_recheck_denial_survives_market_rollback(boundary: Boundary) -> None:
    boundary.permit(IMPORT)
    authorization = boundary.rights.authorize(IMPORT)
    expected = [expected_event(IMPORT), expected_event(IMPORT, "DENY", "GRANT_REVOKED", 2)]
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE synthetic (id INTEGER)")
        db.execute("BEGIN")
        db.execute("INSERT INTO synthetic VALUES (1)")
        boundary.grants += (REVOKED_V2,)
        boundary.assert_blocked(lambda: boundary.rights.recheck(authorization), 3, "GRANT_REVOKED")
        assert boundary.lines() == expected
        db.rollback()
        assert db.execute("SELECT COUNT(*) FROM synthetic").fetchone() == (0,)
    assert boundary.lines() == expected


@pytest.mark.parametrize("request_value,version", [(IMPORT, 2), (PREVIEW, 1)])
def test_tc_011b_recheck_records_only_changed_version_or_new_requirement(
    boundary: Boundary, request_value: RightsRequest, version: int
) -> None:
    boundary.permit(request_value)
    authorization = boundary.rights.authorize(request_value)
    before = [expected_event(IMPORT)] if request_value == IMPORT else []
    boundary.rights.recheck(authorization)
    assert boundary.lines() == before
    boundary.grants = (
        replace(boundary.grants[0], grant_version=version, access_record_required=True),
    )
    boundary.now = NOW.replace(second=1)
    boundary.rights.recheck(authorization)
    updated = expected_event(request_value, version=version)
    updated["occurred_at"] = "2027-01-01T00:00:01.000000Z"
    assert boundary.lines() == [*before, updated]


@pytest.fixture(
    params=[
        ("working", 0, 3),
        ("disabled", 4, 4),
        ("full", 4, 4),
        ("symlinked", 4, 4),
        ("unprotected", 4, 4),
        ("unwritable", 4, 4),
    ],
    ids=["working", "disabled", "full", "symlinked", "unprotected", "unwritable"],
)
def log_case(request: pytest.FixtureRequest) -> tuple[str, int, int]:
    return cast(tuple[str, int, int], request.param)


@pytest.mark.parametrize("operation", READS)
def test_tc_011c_private_read_without_record(
    boundary: Boundary, log_case: tuple[str, int, int], operation: Op
) -> None:
    boundary.set_log_state(log_case[0])
    request = replace(REQUEST, operation=operation)
    boundary.permit(request)
    before = file_snapshot(boundary.root)
    assert boundary.run(request) == "synthetic result"
    assert (boundary.protected, boundary.attempts) == ([[]], 0)
    assert file_snapshot(boundary.root) == before


@pytest.mark.parametrize(
    "request_value,access_record",
    [
        *((replace(REQUEST, operation=operation), True) for operation in READS),
        (IMPORT, False),
        (replace(REQUEST, operation=Op.SYNC, destination=Dest.LOCAL_DATABASE), False),
        (replace(REQUEST, operation=Op.BACKUP, destination=Dest.BACKUP), False),
        (REPORT, False),
        (REDIRECTED, False),
        (replace(REQUEST, operation=Op.LLM, destination=Dest.LLM), False),
    ],
)
def test_tc_011c_required_allow_precedes_protected_work(
    boundary: Boundary,
    log_case: tuple[str, int, int],
    request_value: RightsRequest,
    access_record: bool,
) -> None:
    state, allow_exit, _ = log_case
    boundary.set_log_state(state)
    boundary.permit(request_value, record=access_record)
    before = file_snapshot(boundary.root)
    if allow_exit == 0:
        expected = [expected_event(request_value)]
        assert boundary.run(request_value) == "synthetic result"
        assert boundary.protected == [expected]
        assert boundary.lines() == expected
    else:
        boundary.assert_blocked(lambda: boundary.run(request_value), allow_exit, "PERMITTED")
        assert file_snapshot(boundary.root) == before
    assert boundary.attempts == 1


def assert_required_denial(
    boundary: Boundary, request: RightsRequest, exit_code: int, reason: str, version: int | None
) -> None:
    before = file_snapshot(boundary.root)
    boundary.assert_blocked(lambda: boundary.run(request), exit_code, reason)
    assert boundary.attempts == 1
    if exit_code == 3:
        assert boundary.lines() == [expected_event(request, "DENY", reason, version)]
    else:
        assert file_snapshot(boundary.root) == before


@pytest.mark.parametrize(
    "grant_state,reason,version",
    [
        ("missing", "GRANT_MISSING", None),
        ("expired", "GRANT_EXPIRED", 1),
        ("revoked", "GRANT_REVOKED", 1),
    ],
)
@pytest.mark.parametrize("request_value", [REQUEST, IMPORT, REPORT])
def test_tc_011c_invalid_grant(
    boundary: Boundary,
    log_case: tuple[str, int, int],
    request_value: RightsRequest,
    grant_state: str,
    reason: str,
    version: int | None,
) -> None:
    state, _, deny_exit = log_case
    boundary.set_log_state(state)
    boundary.permit(request_value)
    boundary.grants = invalid_grants(boundary.grants[0], grant_state)
    assert_required_denial(boundary, request_value, deny_exit, reason, version)


def test_tc_011c_spoofed_local_flag(boundary: Boundary, log_case: tuple[str, int, int]) -> None:
    state, _, deny_exit = log_case
    boundary.set_log_state(state)
    boundary.grants = (GRANT,)
    request = replace(REQUEST, destination=Dest.UNKNOWN, caller_claims_local=True)
    assert_required_denial(boundary, request, deny_exit, "DESTINATION_UNKNOWN", None)


def test_tc_011c_local_read_does_not_grant_redirect(
    boundary: Boundary, log_case: tuple[str, int, int]
) -> None:
    state, _, deny_exit = log_case
    boundary.set_log_state(state)
    boundary.grants = (GRANT,)
    assert boundary.run(REQUEST) == "synthetic result"
    assert (boundary.protected, boundary.attempts) == ([[]], 0)
    boundary.protected.clear()
    assert_required_denial(boundary, REDIRECTED, deny_exit, "DESTINATION_NOT_GRANTED", 1)


@pytest.mark.parametrize(
    "request_value,initial_attempts", [(PREVIEW, 0), (IMPORT, 1), (TELEGRAM, 1)]
)
def test_tc_011b_tc_011c_revoke_before_publish(
    boundary: Boundary,
    log_case: tuple[str, int, int],
    request_value: RightsRequest,
    initial_attempts: int,
) -> None:
    state, _, deny_exit = log_case
    if initial_attempts == 0:
        boundary.set_log_state(state)
    boundary.permit(request_value)
    authorization = boundary.rights.authorize(request_value)
    initial_lines = [expected_event(request_value)] if initial_attempts else []
    assert boundary.lines() == initial_lines
    assert boundary.attempts == initial_attempts
    if initial_attempts:
        boundary.set_log_state(state)
    boundary.grants += (REVOKED_V2,)
    before = file_snapshot(boundary.root)

    def publish() -> None:
        boundary.rights.recheck(authorization)
        boundary.protect()

    boundary.assert_blocked(publish, deny_exit, "GRANT_REVOKED")
    assert boundary.attempts == initial_attempts + 1
    if deny_exit == 3:
        assert boundary.lines() == [
            *initial_lines,
            expected_event(request_value, "DENY", "GRANT_REVOKED", 2),
        ]
    else:
        assert file_snapshot(boundary.root) == before
