"""TC-011a service checks without market storage or disclosure adapters."""

import json
from collections.abc import Sequence
from dataclasses import astuple, replace
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.unit.test_rights_policy import (
    ACTOR,
    CORRELATION,
    INVALID_STATES,
    NOW,
    OPERATIONS,
    PROFILE,
    REQUEST,
    SERIES,
    invalid_grants,
    matching_grant,
)
from trading_analysis.core.errors import ConfigurationError, UnauthorizedError
from trading_analysis.domain.rights import DestinationClass as Dest
from trading_analysis.domain.rights import Grant, RightsEvent
from trading_analysis.domain.rights import Operation as Op
from trading_analysis.domain.rights import ReasonCode as Reason
from trading_analysis.services.rights import FileGrantSource, GrantSource, RightsService


class FakeSinks:
    def __init__(self, failure: RuntimeError | None = None) -> None:
        self.events: list[RightsEvent] = []
        self.order: list[str] = []
        self.failure = failure

    def append(self, event: RightsEvent) -> None:
        self.order.append("append")
        if self.failure is not None:
            raise self.failure
        self.events.append(event)

    def protect(self) -> str:
        self.order.append("protected")
        return "synthetic result"


class FakeGrantSource:
    def __init__(self, *snapshots: Sequence[Grant]) -> None:
        self._snapshots = iter(snapshots)

    def current_grants(self) -> Sequence[Grant]:
        return next(self._snapshots)


def service(source: GrantSource, sinks: FakeSinks) -> RightsService:
    return RightsService(source, sinks, lambda: NOW, lambda: CORRELATION)


@pytest.mark.parametrize("operation,destination,_record", OPERATIONS)
@pytest.mark.parametrize("state,reason,version", INVALID_STATES)
def test_tc_011a_service_records_denial_before_access(
    operation: Op, destination: Dest, _record: bool, state: str, reason: Reason, version: int | None
) -> None:
    request = replace(REQUEST, operation=operation, destination=destination)
    source = FakeGrantSource(invalid_grants(matching_grant(operation, destination), state))
    sinks = FakeSinks()
    with pytest.raises(UnauthorizedError) as failure:
        service(source, sinks).run(request, sinks.protect)
    error = failure.value
    assert (error.code, error.exit_code, str(error)) == ("UNAUTHORIZED", 3, reason)
    assert sinks.order == ["append"]
    assert [astuple(event) for event in sinks.events] == [
        (NOW, CORRELATION, ACTOR, SERIES, operation, destination, version, "DENY", reason)
    ]


@pytest.mark.parametrize(
    "operation,destination,record",
    [
        *OPERATIONS,
        (Op.QUERY, Dest.LOCAL_SESSION, False),
        (Op.RECEIPT_READ, Dest.LOCAL_SESSION, False),
    ],
)
def test_tc_011a_service_records_allow_before_access(
    operation: Op, destination: Dest, record: bool
) -> None:
    request = replace(REQUEST, operation=operation, destination=destination)
    source = FakeGrantSource([matching_grant(operation, destination)])
    sinks = FakeSinks()
    assert service(source, sinks).run(request, sinks.protect) == "synthetic result"
    assert sinks.order == (["append", "protected"] if record else ["protected"])
    expected = (NOW, CORRELATION, ACTOR, SERIES, operation, destination, 1, "ALLOW", "PERMITTED")
    assert [astuple(event) for event in sinks.events] == ([expected] if record else [])


IMPORT = replace(REQUEST, operation=Op.IMPORT, destination=Dest.LOCAL_DATABASE)
IMPORT_GRANT = matching_grant(Op.IMPORT, Dest.LOCAL_DATABASE)


@pytest.mark.parametrize("grants", [[], [IMPORT_GRANT]], ids=["deny", "allow"])
def test_tc_011a_required_sink_failure_blocks_access(grants: list[Grant]) -> None:
    from trading_analysis.core.errors import AuditUnavailableError

    error = RuntimeError("injected sink failure")
    sinks = FakeSinks(error)
    with pytest.raises(AuditUnavailableError) as failure:
        service(FakeGrantSource(grants), sinks).run(IMPORT, sinks.protect)
    assert (failure.value.code, failure.value.exit_code) == ("AUDIT_UNAVAILABLE", 4)
    assert sinks.order == ["append"]


def test_tc_011a_service_reads_grants_for_each_request() -> None:
    revoked = replace(IMPORT_GRANT, grant_version=2, revoked=True)
    sinks = FakeSinks()
    rights = service(FakeGrantSource([IMPORT_GRANT], [IMPORT_GRANT, revoked]), sinks)
    assert rights.run(IMPORT, sinks.protect) == "synthetic result"
    with pytest.raises(UnauthorizedError, match="^GRANT_REVOKED$"):
        rights.run(IMPORT, sinks.protect)
    assert sinks.order == ["append", "protected", "append"]


def entry(**changes: object) -> dict[str, object]:
    return {
        "rights_profile": PROFILE,
        "actor": ACTOR,
        "grant_version": 1,
        "operations": ["import"],
        "destinations": ["local_database"],
        "expires_at": None,
        "revoked": False,
        "access_record_required": False,
        **changes,
    }


def grants_payload(*grants: dict[str, object]) -> bytes:
    return json.dumps({"version": 1, "grants": grants}).encode("utf-8")


def test_tc_011a_file_round_trip_and_reload(tmp_path: Path) -> None:
    path = tmp_path / "grants.json"
    source = FileGrantSource(path)
    path.write_bytes(
        grants_payload(entry(expires_at="2027-01-01T00:00:00Z"), entry(grant_version=2))
    )
    ops, dests = frozenset({Op.IMPORT}), frozenset({Dest.LOCAL_DATABASE})
    assert [astuple(grant) for grant in source.current_grants()] == [
        (PROFILE, ACTOR, 1, ops, dests, NOW, False, False),
        (PROFILE, ACTOR, 2, ops, dests, None, False, False),
    ]
    sinks = FakeSinks()
    rights = service(source, sinks)
    authorization = rights.authorize(IMPORT)
    assert authorization.request == IMPORT
    assert astuple(authorization.decision) == ("ALLOW", "PERMITTED", 2, True)
    assert authorization.correlation_id == CORRELATION
    path.write_bytes(grants_payload(entry(grant_version=2), entry(grant_version=3, revoked=True)))
    with pytest.raises(UnauthorizedError, match="^GRANT_REVOKED$"):
        rights.run(IMPORT, sinks.protect)
    assert sinks.order == ["append", "append"]
    assert [event.grant_version for event in sinks.events] == [2, 3]


def test_tc_011a_missing_grants_file_denies(tmp_path: Path) -> None:
    source = FileGrantSource(tmp_path / "missing" / "grants.json")
    assert tuple(source.current_grants()) == ()
    sinks = FakeSinks()
    with pytest.raises(UnauthorizedError, match="^GRANT_MISSING$"):
        service(source, sinks).run(IMPORT, sinks.protect)
    assert sinks.order == ["append"]


@pytest.mark.parametrize(
    "payload",
    [
        b"invalid JSON",
        b"\xff",
        b'{"version":2,"grants":[]}',
        b'{"version":true,"grants":[]}',
        b'{"version":1,"grants":[],"extra":0}',
        b'{"version":1,"version":1,"grants":[]}',
        b" " * (1024 * 1024) + b'{"version":1,"grants":[]}',
        grants_payload(entry(extra="extra field")),
        grants_payload(entry(operations=["unknown"])),
        grants_payload(entry(destinations=["unknown"])),
        grants_payload(entry(destinations=["external"])),
        grants_payload(entry(expires_at="2027-01-01T00:00:00")),
        grants_payload(entry(expires_at="2027-01-01T00:00:00+01:00")),
        grants_payload(entry(expires_at="2027-01-01T00:00:00+00:00:00.1")),
        grants_payload(entry(actor="bad actor")),
        grants_payload(entry(rights_profile="/bad-profile")),
        grants_payload(entry(grant_version=0)),
        grants_payload(entry(grant_version="1")),
        grants_payload(entry(revoked=0)),
    ],
    ids=(
        "json utf8 version version-type extra duplicate size entry-extra operation unknown "
        "destination naive non-utc offset actor profile grant-version version-string flags"
    ).split(),
)
def test_tc_011a_invalid_grants_document(tmp_path: Path, payload: bytes) -> None:
    path = tmp_path / "grants.json"
    path.write_bytes(payload)
    with pytest.raises(ConfigurationError, match=r"^rights_grants \(invalid\)$"):
        FileGrantSource(path).current_grants()


@pytest.mark.parametrize("kind", ["symlink", "dangling", "parent-symlink", "unreadable"])
def test_tc_011a_invalid_grants_path(tmp_path: Path, kind: str) -> None:
    path = tmp_path / "grants.json"
    target = tmp_path / "separate.json"
    if kind == "symlink":
        target.write_bytes(grants_payload(entry()))
    with pytest.raises(ConfigurationError, match=r"^rights_grants \(invalid\)$"):
        if kind == "unreadable":
            path.write_bytes(grants_payload(entry()))
            with patch(
                "trading_analysis.services.rights.os.open", side_effect=PermissionError(path)
            ):
                FileGrantSource(path).current_grants()
        elif kind == "parent-symlink":
            path.symlink_to(tmp_path, target_is_directory=True)
            FileGrantSource(path / target.name).current_grants()
        else:
            path.symlink_to(target)
            FileGrantSource(path).current_grants()
