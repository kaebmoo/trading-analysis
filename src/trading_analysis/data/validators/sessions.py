"""Classify parsed rows and gaps against a pinned daily session profile."""

from bisect import bisect_left
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import cast

from trading_analysis.domain.bars import Disposition, RowIssue, Severity, SourceRow
from trading_analysis.domain.sessions import (
    SessionProfile,
    SessionResolution,
    expected_sessions,
    resolve_session,
)

_DETAILS = {
    "SHORTENED_SESSION": "The row belongs to a shortened session.",
    "FUTURE_SESSION": "The session starts after receipt.",
    "UNEXPECTED_SESSION": "The calendar is closed for this session label.",
    "UNKNOWN_SESSION": "The session label has no covered profile.",
    "MISSING_SESSION": "An expected session between scheduled rows has no row.",
    "LATE_SESSION": "An expected session after the last row has passed its completion boundary.",
}


@dataclass(frozen=True)
class ScheduledRow:
    row: SourceRow
    session: SessionResolution


@dataclass(frozen=True)
class SessionReport:
    scheduled: tuple[ScheduledRow, ...]
    quarantined_lines: tuple[int, ...]
    issues: tuple[RowIssue, ...]
    shortened: tuple[date, ...]
    partial: tuple[date, ...]
    missing: tuple[date, ...]
    late: tuple[date, ...]
    pending: tuple[date, ...]
    certifiable: bool


def _issue(location: str, rule: str, severity: Severity, disposition: Disposition) -> RowIssue:
    return RowIssue(location, "ROW", rule, severity, disposition, _DETAILS[rule])


def _expected_after(
    profile: SessionProfile, first_label: date, received_at: datetime
) -> Iterator[SessionResolution]:
    # Resolving a scheduled row has already validated the coverage rule.
    coverage = cast("dict[str, str]", profile.rules["coverage"])
    # A positive UTC offset can put an already-started session on tomorrow's local label.
    last = min(date.fromisoformat(coverage["end"]).toordinal(), received_at.date().toordinal() + 1)
    for first in range(first_label.toordinal() + 1, last + 1, 3660):
        end = min(first + 3659, last)
        yield from expected_sessions(profile, date.fromordinal(first), date.fromordinal(end))


def classify_sessions(
    rows: Sequence[SourceRow], profile: SessionProfile | None, *, received_at: datetime
) -> SessionReport:
    """Classify accepted rows and gaps. Raise ValueError for a non-UTC receipt instant."""
    if received_at.utcoffset() != timedelta(0):
        raise ValueError("The receipt instant must be UTC-aware.")

    scheduled: list[ScheduledRow] = []
    quarantined: list[int] = []
    issues: list[RowIssue] = []
    shortened: list[date] = []
    partial: list[date] = []
    for row in sorted(rows, key=lambda row: row.session_date):
        session = resolve_session(profile, row.session_date)
        if session.status == "OPEN":
            assert session.start is not None and session.finality_boundary is not None
            if received_at >= session.start:
                scheduled.append(ScheduledRow(row, session))
                if session.shortened:
                    shortened.append(session.label)
                    issues.append(
                        _issue(
                            str(row.line), "SHORTENED_SESSION", Severity.INFO, Disposition.ACCEPT
                        )
                    )
                if received_at < session.finality_boundary:
                    partial.append(session.label)
                continue
            rule = "FUTURE_SESSION"
        else:
            rule = "UNEXPECTED_SESSION" if session.status == "CLOSED" else "UNKNOWN_SESSION"
        quarantined.append(row.line)
        issues.append(_issue(str(row.line), rule, Severity.ERROR, Disposition.QUARANTINE))

    issues.sort(key=lambda issue: (int(issue.location), issue.rule))
    missing: list[date] = []
    late: list[date] = []
    pending: list[date] = []
    if profile is not None and scheduled:
        labels = {entry.session.label for entry in scheduled}
        last_label = scheduled[-1].session.label
        for session in _expected_after(profile, scheduled[0].session.label, received_at):
            if session.status != "OPEN" or session.label in labels:
                continue
            assert session.start is not None and session.finality_boundary is not None
            if session.label < last_label:
                missing.append(session.label)
                rule = "MISSING_SESSION"
            elif session.finality_boundary <= received_at:
                late.append(session.label)
                rule = "LATE_SESSION"
            else:
                if session.start <= received_at:
                    pending.append(session.label)
                continue
            issues.append(
                _issue(session.label.isoformat(), rule, Severity.WARNING, Disposition.ACCEPT)
            )

    return SessionReport(
        tuple(scheduled),
        tuple(sorted(quarantined)),
        tuple(issues),
        tuple(shortened),
        tuple(partial),
        tuple(missing),
        tuple(late),
        tuple(pending),
        profile is not None and not quarantined and not missing,
    )


def continuity_segments(report: SessionReport) -> tuple[tuple[date, date], ...]:
    """Return maximal runs of scheduled labels across any planned closures."""
    if not report.scheduled:
        return ()
    labels = [entry.session.label for entry in report.scheduled]
    start = previous = labels[0]
    segments: list[tuple[date, date]] = []
    for label in labels[1:]:
        gap = bisect_left(report.missing, previous)
        if gap < len(report.missing) and report.missing[gap] < label:
            segments.append((start, previous))
            start = label
        previous = label
    segments.append((start, previous))
    return tuple(segments)
