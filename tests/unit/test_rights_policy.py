"""TC-011a policy cases with synthetic grants and an explicit decision table."""

from collections.abc import Callable
from dataclasses import astuple, fields, replace
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from trading_analysis.domain.rights import DestinationClass as Dest
from trading_analysis.domain.rights import Grant, Outcome, RightsEvent, RightsRequest, decide
from trading_analysis.domain.rights import Operation as Op
from trading_analysis.domain.rights import ReasonCode as Reason

NOW = datetime(2027, 1, 1, tzinfo=UTC)
ACTOR, PROFILE = "synthetic-owner", "synthetic-series"
SERIES = UUID(int=17)
CORRELATION = "0123456789abcdef" * 2

OPERATIONS = [
    (Op.PREVIEW, Dest.LOCAL_SESSION, False),
    (Op.IMPORT, Dest.LOCAL_DATABASE, True),
    (Op.REPLAY, Dest.LOCAL_DATABASE, True),
    (Op.SYNC, Dest.LOCAL_DATABASE, True),
    (Op.BACKUP, Dest.BACKUP, True),
    (Op.REPORT, Dest.LOCAL_FILE, True),
    (Op.API, Dest.API_RESPONSE, True),
    (Op.LLM, Dest.LLM, True),
    (Op.TELEGRAM, Dest.TELEGRAM, True),
]
INVALID_STATES = [
    ("missing", Reason.GRANT_MISSING, None),
    ("expired", Reason.GRANT_EXPIRED, 1),
    ("revoked", Reason.GRANT_REVOKED, 1),
    ("wrong-destination", Reason.DESTINATION_NOT_GRANTED, 1),
]
REQUEST = RightsRequest(ACTOR, SERIES, PROFILE, Op.QUERY, Dest.LOCAL_SESSION)
GRANT = Grant(
    PROFILE, ACTOR, 1, frozenset({Op.QUERY}), frozenset({Dest.LOCAL_SESSION}), None, False, False
)
REVOKED_V2 = replace(GRANT, grant_version=2, revoked=True, expires_at=NOW)


def matching_grant(operation: Op, destination: Dest) -> Grant:
    return replace(GRANT, operations=frozenset({operation}), destinations=frozenset({destination}))


def invalid_grants(grant: Grant, state: str) -> tuple[Grant, ...]:
    if state == "missing":
        return ()
    if state == "expired":
        return (replace(grant, expires_at=NOW - timedelta(days=1)),)
    if state == "revoked":
        return (replace(grant, revoked=True),)
    assert state == "wrong-destination"
    return (replace(grant, destinations=frozenset({Dest.LLM, Dest.TELEGRAM} - grant.destinations)),)


def assert_denied(
    request: RightsRequest, grants: tuple[Grant, ...], reason: Reason, version: int | None
) -> None:
    for claims_local in (False, True):
        decision = decide(replace(request, caller_claims_local=claims_local), grants, NOW)
        assert decision.outcome is Outcome.DENY
        assert (decision.reason, decision.grant_version) == (reason, version)
        assert decision.record_required is True


@pytest.mark.parametrize("operation,destination,_record", OPERATIONS)
@pytest.mark.parametrize("state,reason,version", INVALID_STATES)
def test_tc_011a_policy_denies_invalid_grant(
    operation: Op, destination: Dest, _record: bool, state: str, reason: Reason, version: int | None
) -> None:
    request = replace(REQUEST, operation=operation, destination=destination)
    assert_denied(
        request, invalid_grants(matching_grant(operation, destination), state), reason, version
    )


@pytest.mark.parametrize(
    "operation,destination,access_record,record",
    [
        *((op, dest, False, record) for op, dest, record in OPERATIONS),
        (Op.QUERY, Dest.LOCAL_SESSION, False, False),
        (Op.RECEIPT_READ, Dest.LOCAL_SESSION, False, False),
        (Op.PREVIEW, Dest.LOCAL_SESSION, False, False),
        (Op.QUERY, Dest.LOCAL_SESSION, True, True),
        (Op.RECEIPT_READ, Dest.LOCAL_SESSION, True, True),
        (Op.PREVIEW, Dest.LOCAL_SESSION, True, True),
        (Op.QUERY, Dest.LOCAL_FILE, False, True),
        (Op.IMPORT, Dest.LOCAL_SESSION, False, True),
        (Op.REPLAY, Dest.LOCAL_SESSION, False, True),
        (Op.SYNC, Dest.LOCAL_SESSION, False, True),
        (Op.BACKUP, Dest.LOCAL_SESSION, False, True),
        (Op.REPORT, Dest.LOCAL_SESSION, False, True),
        (Op.API, Dest.LOCAL_SESSION, False, True),
        (Op.LLM, Dest.LOCAL_SESSION, False, True),
        (Op.TELEGRAM, Dest.LOCAL_SESSION, False, True),
    ],
)
def test_tc_011a_access_record_matrix(
    operation: Op, destination: Dest, access_record: bool, record: bool
) -> None:
    request = replace(REQUEST, operation=operation, destination=destination)
    grant = replace(matching_grant(operation, destination), access_record_required=access_record)
    decision = decide(request, [grant], NOW)
    assert (decision.outcome, decision.reason, decision.grant_version) == ("ALLOW", "PERMITTED", 1)
    assert decision.record_required is record


def test_tc_011a_spoofed_local_and_redirected_reads() -> None:
    assert_denied(replace(REQUEST, destination=Dest.UNKNOWN), (), Reason.DESTINATION_UNKNOWN, None)
    assert_denied(
        replace(REQUEST, destination=Dest.LOCAL_FILE), (GRANT,), Reason.DESTINATION_NOT_GRANTED, 1
    )


@pytest.mark.parametrize(
    "grants,reason,version",
    [
        ((REVOKED_V2, GRANT), Reason.GRANT_REVOKED, 2),
        ((GRANT, replace(GRANT, grant_version=2, expires_at=NOW)), Reason.GRANT_EXPIRED, 2),
        ((GRANT, replace(GRANT, grant_version=2), REVOKED_V2), Reason.GRANT_AMBIGUOUS, None),
        ((replace(GRANT, actor="other-actor"),), Reason.GRANT_MISSING, None),
        ((replace(GRANT, rights_profile="other-profile"),), Reason.GRANT_MISSING, None),
        ((matching_grant(Op.IMPORT, Dest.LOCAL_DATABASE),), Reason.OPERATION_NOT_GRANTED, 1),
    ],
)
def test_tc_011a_current_grant_precedence(
    grants: tuple[Grant, ...], reason: Reason, version: int | None
) -> None:
    assert_denied(REQUEST, grants, reason, version)


def test_tc_011a_expiry_boundary_and_naive_clock() -> None:
    grant = replace(GRANT, grant_version=2, expires_at=NOW)
    assert_denied(REQUEST, (grant,), Reason.GRANT_EXPIRED, 2)
    before_expiry = NOW - timedelta(microseconds=1)
    decision = decide(REQUEST, [GRANT, GRANT, grant], before_expiry)
    assert astuple(decision) == ("ALLOW", "PERMITTED", 2, False)
    with pytest.raises(ValueError, match="UTC-aware"):
        decide(REQUEST, [grant], NOW.replace(tzinfo=None))


@pytest.mark.parametrize(
    "invalidate,sentinel",
    [
        (lambda event: replace(event, occurred_at=NOW.replace(tzinfo=None)), "2027-01-01"),
        (lambda event: replace(event, correlation_id="bad correlation"), "bad correlation"),
        (lambda event: replace(event, actor="bad actor"), "bad actor"),
    ],
)
def test_tc_011a_event_field_allowlist(
    invalidate: Callable[[RightsEvent], RightsEvent], sentinel: str
) -> None:
    assert tuple(field.name for field in fields(RightsEvent)) == (
        "occurred_at",
        "correlation_id",
        "actor",
        "series_id",
        "operation",
        "destination",
        "grant_version",
        "outcome",
        "reason",
    )
    op, dest = Op.QUERY, Dest.LOCAL_SESSION
    event = RightsEvent(
        NOW, CORRELATION, ACTOR, SERIES, op, dest, 1, Outcome.ALLOW, Reason.PERMITTED
    )
    with pytest.raises(ValueError) as failure:
        invalidate(event)
    assert sentinel not in str(failure.value)
