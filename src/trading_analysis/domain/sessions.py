"""Validate versioned calendars and resolve local session labels in pinned tzdata."""

import re
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from importlib.resources import files
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo

import tzdata  # type: ignore[import-untyped]

from trading_analysis.core.canonical import canonical_hash
from trading_analysis.core.errors import TradingAnalysisError

TZDATA_VERSION: str = tzdata.IANA_VERSION

type SessionStatus = Literal["OPEN", "CLOSED", "OUTSIDE_COVERAGE", "NO_PROFILE"]
type Bounds = tuple[time, time, int]
type BoundaryOverride = tuple[Bounds, timedelta | None, timedelta | None]


class ProfileError(TradingAnalysisError):
    """Session profile input, resolution or identity error."""

    exit_code = 2


class InvalidProfileError(ProfileError):
    """The profile definition or stored hash is invalid."""

    code = "INVALID_PROFILE"


class AmbiguousBoundaryError(ProfileError):
    """A wall time inside a clock change needs an explicit offset."""

    code = "AMBIGUOUS_SESSION_BOUNDARY"


class TzdataMismatchError(ProfileError):
    """The profile's timezone rules version differs from the installed pin."""

    code = "TZDATA_MISMATCH"


class DuplicateProfileError(ProfileError):
    """The profile ID or named edition is already registered."""

    code = "DUPLICATE_PROFILE"


class UnknownProfileError(ProfileError):
    """The requested profile ID has no stored row."""

    code = "UNKNOWN_PROFILE"


@dataclass(frozen=True)
class SessionProfile:
    id: UUID
    name: str
    version: str
    zone: str
    tzdata_version: str
    rules: dict[str, object]
    grace_seconds: int
    verification: str
    available_at: datetime
    profile_hash: str


@dataclass(frozen=True)
class SessionResolution:
    status: SessionStatus
    label: date
    start: datetime | None = None
    end: datetime | None = None
    finality_boundary: datetime | None = None
    shortened: bool = False

    @property
    def certifiable(self) -> bool:
        return self.status == "OPEN"


@dataclass(frozen=True)
class _Calendar:
    zone: ZoneInfo
    grace_seconds: int
    weekdays: list[int]
    first: date
    last: date
    bounds: Bounds
    exceptions: dict[date, BoundaryOverride | None]


def profile_hash_for(profile: SessionProfile) -> str:
    """Hash the calendar definition using the version 1 canonical envelope."""
    return canonical_hash(
        dict(
            kind="session-profile",
            version=1,
            name=profile.name,
            profile_version=profile.version,
            zone=profile.zone,
            tzdata_version=profile.tzdata_version,
            rules=profile.rules,
            grace_seconds=profile.grace_seconds,
            verification=profile.verification,
        )
    )


def _zone(key: str) -> ZoneInfo:
    if isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_+\-]+(/[A-Za-z0-9_+\-]+)*", key):
        try:
            with files("tzdata.zoneinfo").joinpath(*key.split("/")).open("rb") as resource:
                return ZoneInfo.from_file(resource, key=key)
        except (OSError, ValueError):
            pass
    raise InvalidProfileError("Unknown IANA timezone")


def _object(
    value: object, required: set[str], optional: frozenset[str] = frozenset()
) -> dict[str, object]:
    if not isinstance(value, dict) or not required <= value.keys() <= required | optional:
        raise InvalidProfileError("Session rules object has missing or unknown keys")
    return value


def _date(value: object) -> date:
    if isinstance(value, str):
        try:
            parsed = date.fromisoformat(value)
            if parsed.isoformat() == value:
                return parsed
        except ValueError:
            pass
    raise InvalidProfileError("Expected a calendar date in YYYY-MM-DD form")


def _time(value: object) -> time:
    if isinstance(value, str) and re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", value):
        return time.fromisoformat(value)
    raise InvalidProfileError("Expected a wall time in HH:MM form")


def _offset(value: object) -> timedelta:
    if not isinstance(value, str) or value[:1] not in ("+", "-"):
        raise InvalidProfileError("Expected a signed UTC offset in HH:MM form")
    wall = _time(value[1:])
    offset = timedelta(hours=wall.hour, minutes=wall.minute)
    return -offset if value[0] == "-" else offset


def _bounds(start: time, end: time, day_offset: object) -> Bounds:
    if type(day_offset) is not int or day_offset not in (0, 1):
        raise InvalidProfileError("Close day offset must be 0 or 1")
    if day_offset == 0 and end <= start:
        raise InvalidProfileError("Session close must be after its open")
    return start, end, day_offset


def _exceptions(value: object, default: Bounds) -> dict[date, BoundaryOverride | None]:
    if not isinstance(value, dict):
        raise InvalidProfileError("Session exceptions must be an object")
    result: dict[date, BoundaryOverride | None] = {}
    allowed = frozenset(
        {"open", "close", "close_day_offset", "open_utc_offset", "close_utc_offset"}
    )
    for key, entry in value.items():
        label = _date(key)
        if isinstance(entry, dict) and entry.keys() == {"closed"} and entry["closed"] is True:
            result[label] = None
            continue
        override = _object(entry, set(), allowed)
        bounds = _bounds(
            _time(override["open"]) if "open" in override else default[0],
            _time(override["close"]) if "close" in override else default[1],
            override.get("close_day_offset", default[2]),
        )
        result[label] = (
            bounds,
            _offset(override["open_utc_offset"]) if "open_utc_offset" in override else None,
            _offset(override["close_utc_offset"]) if "close_utc_offset" in override else None,
        )
    return result


def _calendar(
    key: str, rules: dict[str, object], grace_seconds: int, verification: str
) -> _Calendar:
    if type(grace_seconds) is not int or not 0 <= grace_seconds <= 604800:
        raise InvalidProfileError("Grace must be an integer from 0 to 604800 seconds")
    if verification not in ("VERIFIED", "ASSUMED", "SYNTHETIC"):
        raise InvalidProfileError("Unknown profile verification")
    rules = _object(
        rules,
        {
            "version",
            "weekdays",
            "open",
            "close",
            "close_day_offset",
            "coverage",
            "exceptions",
            "week_start",
            "finality",
        },
    )
    if (
        type(rules["version"]) is not int
        or rules["version"] != 1
        or rules["week_start"] != "monday"
    ):
        raise InvalidProfileError("Expected version 1 session rules with a Monday week start")
    weekdays = rules["weekdays"]
    if not isinstance(weekdays, list) or any(
        type(day) is not int or not 1 <= day <= 7 for day in weekdays
    ):
        raise InvalidProfileError("Expected a list of ISO weekdays")
    coverage = _object(rules["coverage"], {"start", "end"})
    first, last = _date(coverage["start"]), _date(coverage["end"])
    if last < first:
        raise InvalidProfileError("Session coverage end precedes its start")
    finality = _object(rules["finality"], {"trusted_evidence", "refresh_guarantee"})
    evidence = finality["trusted_evidence"]
    if (
        not isinstance(evidence, list)
        or any(kind not in ("EXPORT", "LATER_ROW", "PROVIDER") for kind in evidence)
        or type(finality["refresh_guarantee"]) is not bool
    ):
        raise InvalidProfileError("Invalid finality evidence policy")
    bounds = _bounds(_time(rules["open"]), _time(rules["close"]), rules["close_day_offset"])
    return _Calendar(
        _zone(key),
        grace_seconds,
        weekdays,
        first,
        last,
        bounds,
        _exceptions(rules["exceptions"], bounds),
    )


def validate_profile(
    zone: str, rules: dict[str, object], grace_seconds: int, verification: str
) -> None:
    """Validate a new profile's rule schema and pinned IANA zone."""
    _calendar(zone, rules, grace_seconds, verification)


def _instant(local: datetime, zone: ZoneInfo, explicit: timedelta | None) -> datetime:
    candidates = {}
    for fold in (0, 1):
        zoned = local.replace(tzinfo=zone, fold=fold)
        candidates[zoned.utcoffset()] = zoned.astimezone(UTC)
    valid = [
        instant
        for instant in candidates.values()
        if instant.astimezone(zone).replace(tzinfo=None) == local
    ]
    if explicit is not None:
        if explicit not in candidates:
            raise InvalidProfileError("Explicit UTC offset does not match the pinned timezone")
        return candidates[explicit]
    if len(valid) != 1:
        raise AmbiguousBoundaryError("Session boundary requires an explicit UTC offset")
    return valid[0]


def _resolve(label: date, calendar: _Calendar | None) -> SessionResolution:
    if calendar is None:
        return SessionResolution("NO_PROFILE", label)
    if not calendar.first <= label <= calendar.last:
        return SessionResolution("OUTSIDE_COVERAGE", label)
    override = calendar.exceptions.get(label, (calendar.bounds, None, None))
    if label.isoweekday() not in calendar.weekdays or override is None:
        return SessionResolution("CLOSED", label)
    bounds, open_offset, close_offset = override
    opens, closes, day_offset = bounds
    try:
        start = _instant(datetime.combine(label, opens), calendar.zone, open_offset)
        end_label = label + timedelta(days=day_offset)
        end = _instant(datetime.combine(end_label, closes), calendar.zone, close_offset)
        boundary = end + timedelta(seconds=calendar.grace_seconds)
    except OverflowError:
        raise InvalidProfileError("Session instants exceed the supported datetime range") from None
    if end <= start:
        raise InvalidProfileError("Resolved session end must be after its start")
    return SessionResolution("OPEN", label, start, end, boundary, bounds != calendar.bounds)


def _profile_calendar(profile: SessionProfile | None) -> _Calendar | None:
    if profile is None:
        return None
    if profile.tzdata_version != TZDATA_VERSION:
        raise TzdataMismatchError(
            "Session profile requires a different IANA timezone rules version"
        )
    return _calendar(profile.zone, profile.rules, profile.grace_seconds, profile.verification)


def resolve_session(profile: SessionProfile | None, label: date) -> SessionResolution:
    """Resolve one label, rejecting local clock changes without an explicit offset."""
    return _resolve(label, _profile_calendar(profile))


def expected_sessions(
    profile: SessionProfile | None, first_label: date, last_label: date
) -> list[SessionResolution]:
    """Resolve each label in the inclusive range, up to 3660 dates."""
    length = (last_label - first_label).days + 1
    if length > 3660:
        raise InvalidProfileError("Session range exceeds 3660 calendar dates")
    calendar = _profile_calendar(profile)
    return [_resolve(first_label + timedelta(days=i), calendar) for i in range(length)]
