"""TC-005b unit tests with independently specified UTC instants."""

import hashlib
import os
import time
from dataclasses import replace
from datetime import date, datetime, timedelta
from uuid import UUID

import pytest

from trading_analysis.domain import sessions as domain

LABEL = date(2024, 3, 8)
RULES = {
    "version": 1,
    "weekdays": [1, 2, 3, 4, 5],
    "open": "09:00",
    "close": "17:00",
    "close_day_offset": 0,
    "coverage": {"start": "2024-03-01", "end": "2024-11-30"},
    "exceptions": {"2024-03-11": {"close": "13:00"}, "2024-03-12": {"closed": True}},
    "week_start": "monday",
    "finality": {"trusted_evidence": ["EXPORT"], "refresh_guarantee": False},
}
DEFINITION = ("synthetic", "1", "America/New_York", "2026f", RULES, 3600, "SYNTHETIC")
CANONICAL_PROFILE = (
    b'{"grace_seconds":3600,"kind":"session-profile","name":"synthetic","profile_version":"1",'
    b'"rules":{"close":"17:00","close_day_offset":0,"coverage":{"end":"2024-11-30","start":"2024-03-01"},'
    b'"exceptions":{"2024-03-11":{"close":"13:00"},"2024-03-12":{"closed":true}},'
    b'"finality":{"refresh_guarantee":false,"trusted_evidence":["EXPORT"]},"open":"09:00",'
    b'"version":1,"week_start":"monday","weekdays":[1,2,3,4,5]},"tzdata_version":"2026f",'
    b'"verification":"SYNTHETIC","version":1,"zone":"America/New_York"}'
)
PROFILE_HASH = hashlib.sha256(CANONICAL_PROFILE).hexdigest()


@pytest.fixture
def profile() -> domain.SessionProfile:
    return domain.SessionProfile(
        UUID(int=1), *DEFINITION, datetime.fromisoformat("2024-03-01T00:00:00Z"), PROFILE_HASH
    )


@pytest.mark.parametrize(
    ("label", "start", "end", "boundary", "shortened"),
    [
        ("2024-03-08", "14:00", "22:00", "23:00", False),
        ("2024-03-11", "13:00", "17:00", "18:00", True),
    ],
)
def test_tc_005b_open_sessions(
    profile: domain.SessionProfile, label: str, start: str, end: str, boundary: str, shortened: bool
) -> None:
    day = date.fromisoformat(label)
    opens, closes, finality = (
        datetime.fromisoformat(f"{label}T{hm}:00Z") for hm in (start, end, boundary)
    )
    result = domain.resolve_session(profile, day)
    assert result == domain.SessionResolution("OPEN", day, opens, closes, finality, shortened)
    assert result.certifiable


@pytest.mark.parametrize(
    ("label", "status"),
    [
        ("2024-03-09", "CLOSED"),
        ("2024-03-10", "CLOSED"),
        ("2024-03-12", "CLOSED"),
        ("2024-02-29", "OUTSIDE_COVERAGE"),
        ("2024-12-02", "OUTSIDE_COVERAGE"),
        ("2024-03-08", "NO_PROFILE"),
    ],
)
def test_tc_005b_non_certifiable(
    profile: domain.SessionProfile, label: str, status: domain.SessionStatus
) -> None:
    day = date.fromisoformat(label)
    result = domain.resolve_session(None if status == "NO_PROFILE" else profile, day)
    assert result == domain.SessionResolution(status, day)
    assert not result.certifiable


def test_tc_005b_expected_sessions(profile: domain.SessionProfile) -> None:
    days = domain.expected_sessions(profile, LABEL, date(2024, 3, 12))
    assert [day.status for day in days] == ["OPEN", "CLOSED", "CLOSED", "OPEN", "CLOSED"]
    assert days[0] == domain.resolve_session(profile, LABEL)
    assert len(domain.expected_sessions(None, LABEL, LABEL + timedelta(days=3659))) == 3660
    with pytest.raises(domain.InvalidProfileError):
        domain.expected_sessions(profile, LABEL, LABEL + timedelta(days=3660))


@pytest.mark.parametrize(
    ("label", "opens", "offset", "expected"),
    [
        ("2024-03-10", "02:30", None, domain.AmbiguousBoundaryError),
        ("2024-03-10", "02:30", "-05:00", "07:30"),
        ("2024-03-10", "02:30", "-04:00", "06:30"),
        ("2024-03-10", "02:30", "+00:00", domain.InvalidProfileError),
        ("2024-11-03", "01:30", None, domain.AmbiguousBoundaryError),
        ("2024-11-03", "01:30", "-04:00", "05:30"),
        ("2024-11-03", "01:30", "-05:00", "06:30"),
        ("2024-03-08", "09:00", "-05:00", "14:00"),
        ("2024-03-08", "09:00", "-04:00", domain.InvalidProfileError),
    ],
)
def test_tc_005b_boundary_offsets(
    profile: domain.SessionProfile,
    label: str,
    opens: str,
    offset: str | None,
    expected: str | type[domain.ProfileError],
) -> None:
    exceptions = {label: {"open_utc_offset": offset}} if offset is not None else {}
    rules = profile.rules | {"weekdays": list(range(1, 8)), "open": opens, "exceptions": exceptions}
    variant = replace(profile, rules=rules)
    day = date.fromisoformat(label)
    if isinstance(expected, str):
        assert domain.resolve_session(variant, day).start == datetime.fromisoformat(
            f"{label}T{expected}:00Z"
        )
    else:
        with pytest.raises(expected):
            domain.resolve_session(variant, day)


def test_tc_005b_overnight(profile: domain.SessionProfile) -> None:
    variant = replace(profile, rules=profile.rules | {"open": "18:00", "close_day_offset": 1})
    result = domain.resolve_session(variant, LABEL)
    assert result.start == datetime.fromisoformat("2024-03-08T23:00:00Z")
    assert result.end == datetime.fromisoformat("2024-03-09T22:00:00Z")


@pytest.mark.parametrize(
    "changes",
    [
        {"close": "09:00"},
        {"extra": 1},
        {"open": "9:00"},
        {"weekdays": [8]},
        {"version": True},
        {"coverage": {"start": "2024-04-01", "end": "2024-03-01"}},
        {"week_start": "sunday"},
        {"finality": {"trusted_evidence": ["UNKNOWN"], "refresh_guarantee": False}},
        {"exceptions": {"2024-03-08": {"closed": False}}},
    ],
)
def test_tc_005b_invalid_rules(profile: domain.SessionProfile, changes: dict[str, object]) -> None:
    with pytest.raises(domain.InvalidProfileError) as error:
        domain.resolve_session(replace(profile, rules=profile.rules | changes), LABEL)
    assert (error.value.code, error.value.exit_code) == ("INVALID_PROFILE", 2)


@pytest.mark.parametrize(
    ("zone", "grace", "verification"),
    [("America/Unknown", 0, "SYNTHETIC"), ("UTC", -1, "SYNTHETIC"), ("UTC", 0, "UNKNOWN")],
)
def test_tc_005b_invalid_profile(
    profile: domain.SessionProfile, zone: str, grace: int, verification: str
) -> None:
    with pytest.raises(domain.InvalidProfileError):
        domain.validate_profile(zone, profile.rules, grace, verification)


def test_tc_005b_tzdata_mismatch(profile: domain.SessionProfile) -> None:
    with pytest.raises(domain.TzdataMismatchError) as error:
        domain.resolve_session(replace(profile, tzdata_version="1999a"), LABEL)
    assert (error.value.code, error.value.exit_code) == ("TZDATA_MISMATCH", 2)


def test_tc_005b_process_timezone(
    profile: domain.SessionProfile, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = domain.resolve_session(profile, LABEL)
    try:
        with monkeypatch.context() as env:
            env.setenv(
                "TZ", "Asia/Bangkok" if os.getenv("TZ") != "Asia/Bangkok" else "America/New_York"
            )
            if hasattr(time, "tzset"):
                time.tzset()
            assert domain.resolve_session(profile, LABEL) == before
    finally:
        if hasattr(time, "tzset"):
            time.tzset()


def test_tc_005b_hash_envelope_and_exclusions(profile: domain.SessionProfile) -> None:
    assert domain.profile_hash_for(profile) == PROFILE_HASH
    other = replace(profile, id=UUID(int=2), available_at=profile.available_at + timedelta(days=1))
    assert domain.profile_hash_for(other) == PROFILE_HASH


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "changed"),
        ("version", "2"),
        ("zone", "UTC"),
        ("tzdata_version", "1999a"),
        ("rules", {"version": 1}),
        ("grace_seconds", 0),
        ("verification", "ASSUMED"),
    ],
)
def test_tc_005b_hash_changes_for_each_field(
    profile: domain.SessionProfile, field: str, value: object
) -> None:
    variant = replace(profile, **{field: value})  # type: ignore[arg-type]
    assert domain.profile_hash_for(variant) != PROFILE_HASH
