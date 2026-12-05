"""TC-007e checks with a bounded synthetic New York session profile."""

from collections import Counter
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

import pytest

from trading_analysis.data.validators.sessions import (
    ScheduledRow,
    SessionReport,
    classify_sessions,
    continuity_segments,
)
from trading_analysis.domain.bars import Disposition, Severity, SourceRow
from trading_analysis.domain.sessions import SessionProfile, SessionResolution, profile_hash_for


def _day(day: int) -> date:
    return date(2024, 3, day)


def _row(day: int, line: int = 2) -> SourceRow:
    return SourceRow(line, _day(day), Decimal(10), Decimal(12), Decimal(9), Decimal(11), None, None)


@pytest.fixture
def profile() -> SessionProfile:
    rules = {
        "version": 1,
        "weekdays": [1, 2, 3, 4, 5],
        "open": "09:00",
        "close": "17:00",
        "close_day_offset": 0,
        "coverage": {"start": "2024-03-07", "end": "2024-03-18"},
        "exceptions": {"2024-03-11": {"close": "13:00"}, "2024-03-12": {"closed": True}},
        "week_start": "monday",
        "finality": {"trusted_evidence": ["EXPORT"], "refresh_guarantee": False},
    }
    definition = ("synthetic", "1", "America/New_York", "2026f", rules, 3600, "SYNTHETIC")
    pinned_at = datetime.fromisoformat("2024-03-01T00:00:00Z")
    unsealed = SessionProfile(UUID(int=1), *definition, pinned_at, "")
    return replace(unsealed, profile_hash=profile_hash_for(unsealed))


def _report(
    rows: tuple[SourceRow, ...], profile: SessionProfile | None, receipt: str
) -> SessionReport:
    result = classify_sessions(rows, profile, received_at=datetime.fromisoformat(receipt))
    assert len(rows) == len(result.scheduled) + len(result.quarantined_lines)
    assert Counter(row.line for row in rows) == (
        Counter(entry.row.line for entry in result.scheduled) + Counter(result.quarantined_lines)
    )
    assert all(any(entry.row is row for row in rows) for entry in result.scheduled)
    return result


@pytest.mark.parametrize(
    ("day", "bounds", "shortened"),
    [
        pytest.param(8, ("14:00", "22:00", "23:00"), False, id="normal"),
        pytest.param(11, ("13:00", "17:00", "18:00"), True, id="shortened"),
    ],
)
def test_tc_007e_scheduled(
    profile: SessionProfile, day: int, bounds: tuple[str, str, str], shortened: bool
) -> None:
    row = _row(day)
    label = _day(day)
    report = _report((row,), profile, f"{label}T{bounds[2]}Z")
    opens, closes, finality = (datetime.fromisoformat(f"{label}T{hm}Z") for hm in bounds)
    assert report.scheduled == (
        ScheduledRow(row, SessionResolution("OPEN", label, opens, closes, finality, shortened)),
    )
    assert report.certifiable
    assert report.partial == report.missing == report.late == report.pending == ()
    assert report.shortened == ((label,) if shortened else ())
    assert [(i.location, i.field, i.rule, i.severity, i.disposition) for i in report.issues] == (
        [("2", "ROW", "SHORTENED_SESSION", Severity.INFO, Disposition.ACCEPT)] if shortened else []
    )


@pytest.mark.parametrize(
    ("day", "has_profile", "rule"),
    [
        pytest.param(12, True, "UNEXPECTED_SESSION", id="closed-exception"),
        pytest.param(9, True, "UNEXPECTED_SESSION", id="weekend"),
        pytest.param(6, True, "UNKNOWN_SESSION", id="before-coverage"),
        pytest.param(19, True, "UNKNOWN_SESSION", id="after-coverage"),
        pytest.param(8, False, "UNKNOWN_SESSION", id="no-profile"),
        pytest.param(15, True, "FUTURE_SESSION", id="future-open"),
    ],
)
def test_tc_007e_quarantined(
    profile: SessionProfile, day: int, has_profile: bool, rule: str
) -> None:
    report = _report((_row(day),), profile if has_profile else None, "2024-03-15T12:59:59Z")
    assert report.quarantined_lines == (2,)
    assert report.scheduled == report.shortened == report.partial == ()
    assert report.missing == report.late == report.pending == continuity_segments(report) == ()
    assert not report.certifiable
    (issue,) = report.issues
    assert (issue.location, issue.field, issue.rule) == ("2", "ROW", rule)
    assert (issue.severity, issue.disposition) == (Severity.ERROR, Disposition.QUARANTINE)


@pytest.mark.parametrize(
    ("time", "partial"),
    [
        pytest.param("13:00", (_day(13),), id="at-open"),
        pytest.param("16:00", (_day(13),), id="in-session"),
        pytest.param("21:30", (_day(13),), id="in-grace"),
        pytest.param("22:00", (), id="at-boundary"),
    ],
)
def test_tc_007e_partial(profile: SessionProfile, time: str, partial: tuple[date, ...]) -> None:
    rows = (_row(13, 3), _row(11))
    report = _report(rows, profile, f"2024-03-13T{time}Z")
    assert tuple(entry.row for entry in report.scheduled) == (rows[1], rows[0])
    assert report.partial == partial
    assert report.certifiable


@pytest.mark.parametrize(
    ("days", "missing", "segments"),
    [
        pytest.param(
            (11, 14), (_day(13),), ((_day(11), _day(11)), (_day(14), _day(14))), id="missing"
        ),
        pytest.param((11, 13), (), ((_day(11), _day(13)),), id="closure"),
        pytest.param(
            (8, 15),
            (_day(11), _day(13), _day(14)),
            ((_day(8), _day(8)), (_day(15), _day(15))),
            id="consecutive-missing",
        ),
    ],
)
def test_tc_007e_continuity(
    profile: SessionProfile,
    days: tuple[int, int],
    missing: tuple[date, ...],
    segments: tuple[tuple[date, date], ...],
) -> None:
    receipt = f"{_day(days[1])}T22:00Z"
    report = _report((_row(days[1], 3), _row(days[0])), profile, receipt)
    assert report.missing == missing
    assert report.certifiable is (not missing)
    assert continuity_segments(report) == segments
    expected = (
        [("2", "ROW", "SHORTENED_SESSION", Severity.INFO, Disposition.ACCEPT)]
        if days[0] == 11
        else []
    )
    expected.extend(
        (day.isoformat(), "ROW", "MISSING_SESSION", Severity.WARNING, Disposition.ACCEPT)
        for day in missing
    )
    assert [
        (i.location, i.field, i.rule, i.severity, i.disposition) for i in report.issues
    ] == expected


@pytest.mark.parametrize(
    ("receipt", "late", "pending"),
    [
        pytest.param("2024-03-15T13:00Z", (_day(14),), (_day(15),), id="pending-at-open"),
        pytest.param("2024-03-15T21:30Z", (_day(14),), (_day(15),), id="pending-in-grace"),
        pytest.param("2024-03-15T22:00Z", (_day(14), _day(15)), (), id="late-at-boundary"),
        pytest.param("2024-03-20T22:00Z", (_day(14), _day(15), _day(18)), (), id="coverage-end"),
    ],
)
def test_tc_007e_trailing(
    profile: SessionProfile, receipt: str, late: tuple[date, ...], pending: tuple[date, ...]
) -> None:
    report = _report((_row(13),), profile, receipt)
    assert report.late == late
    assert report.pending == pending
    assert report.missing == report.partial == ()
    assert report.certifiable
    assert [(i.location, i.field, i.rule, i.severity, i.disposition) for i in report.issues] == [
        (day.isoformat(), "ROW", "LATE_SESSION", Severity.WARNING, Disposition.ACCEPT)
        for day in late
    ]


def test_tc_007e_trailing_next_utc_date(profile: SessionProfile) -> None:
    variant = replace(profile, zone="Asia/Tokyo", rules=profile.rules | {"open": "00:00"})
    variant = replace(variant, profile_hash=profile_hash_for(variant))
    report = _report((_row(13),), variant, "2024-03-13T15:00Z")
    assert report.pending == (_day(14),)
    assert report.late == report.issues == ()


@pytest.mark.parametrize("has_profile", [True, False], ids=["with-profile", "without-profile"])
def test_tc_007e_empty(profile: SessionProfile, has_profile: bool) -> None:
    report = _report((), profile if has_profile else None, "2024-03-15T13:00Z")
    assert report == SessionReport((), (), (), (), (), (), (), (), has_profile)
    assert continuity_segments(report) == ()


@pytest.mark.parametrize("offset", ["", "+07:00"], ids=["naive", "non-utc"])
def test_tc_007e_receipt_requires_utc(profile: SessionProfile, offset: str) -> None:
    with pytest.raises(ValueError, match="UTC-aware"):
        _report((_row(8),), profile, f"2024-03-15T13:00{offset}")
