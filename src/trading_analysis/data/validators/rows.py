"""Validate V1 spot rows and partition within-file duplicate keys."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from trading_analysis.domain.bars import Disposition, RowIssue, Severity, SourceRow

_DETAILS = {
    "CONFLICTING_KEY": "Rows for the same session have conflicting values.",
    "NONPOSITIVE_PRICE": "The spot price must be positive.",
    "NEGATIVE_VOLUME": "The volume must be nonnegative.",
    "HIGH_BELOW_OPEN": "The high is below the open.",
    "HIGH_BELOW_CLOSE": "The high is below the close.",
    "HIGH_BELOW_LOW": "The high is below the low.",
    "LOW_ABOVE_OPEN": "The low is above the open.",
    "LOW_ABOVE_CLOSE": "The low is above the close.",
    "ZERO_RANGE": "All four spot prices are equal.",
}


@dataclass(frozen=True)
class RowValidation:
    accepted: tuple[SourceRow, ...]
    duplicate_lines: tuple[int, ...]
    rejected_lines: tuple[int, ...]
    issues: tuple[RowIssue, ...]


def _values(row: SourceRow) -> tuple[Decimal, Decimal, Decimal, Decimal, Decimal | None]:
    return row.open, row.high, row.low, row.close, row.volume


def _value_failure(row: SourceRow) -> tuple[str, str] | None:
    for field, price in (
        ("open", row.open),
        ("high", row.high),
        ("low", row.low),
        ("close", row.close),
    ):
        if price <= 0:
            return field, "NONPOSITIVE_PRICE"
    if row.volume is not None and row.volume < 0:
        return "volume", "NEGATIVE_VOLUME"
    for failed, field, rule in (
        (row.high < row.open, "high", "HIGH_BELOW_OPEN"),
        (row.high < row.close, "high", "HIGH_BELOW_CLOSE"),
        (row.high < row.low, "high", "HIGH_BELOW_LOW"),
        (row.low > row.open, "low", "LOW_ABOVE_OPEN"),
        (row.low > row.close, "low", "LOW_ABOVE_CLOSE"),
    ):
        if failed:
            return field, rule
    return None


def validate_rows(rows: Sequence[SourceRow], *, allow_zero_range: bool) -> RowValidation:
    """Partition parsed rows by conflict, value validity and source line priority."""
    groups: dict[date, list[SourceRow]] = {}
    for row in rows:
        groups.setdefault(row.session_date, []).append(row)

    accepted: list[SourceRow] = []
    duplicates: list[int] = []
    rejected: list[int] = []
    issues: list[RowIssue] = []
    for _, group in sorted(groups.items()):
        values = _values(group[0])
        conflicting = any(_values(row) != values for row in group)
        flat = values[0] == values[1] == values[2] == values[3]
        valid: list[SourceRow] = []
        for row in group:
            failure = ("ROW", "CONFLICTING_KEY") if conflicting else _value_failure(row)
            disposition = Disposition.REJECT
            if failure is None and flat and not allow_zero_range:
                failure = "ROW", "ZERO_RANGE"
                disposition = Disposition.QUARANTINE
            if failure is None:
                valid.append(row)
            else:
                field, rule = failure
                rejected.append(row.line)
                issues.append(
                    RowIssue(
                        str(row.line), field, rule, Severity.ERROR, disposition, _DETAILS[rule]
                    )
                )
        if valid:
            kept, *redundant = sorted(valid, key=lambda row: row.line)
            accepted.append(kept)
            duplicates.extend(row.line for row in redundant)
            if flat:
                issues.append(
                    RowIssue(
                        str(kept.line),
                        "ROW",
                        "ZERO_RANGE",
                        Severity.WARNING,
                        Disposition.ACCEPT,
                        _DETAILS["ZERO_RANGE"],
                    )
                )

    return RowValidation(
        tuple(accepted),
        tuple(sorted(duplicates)),
        tuple(sorted(rejected)),
        tuple(sorted(issues, key=lambda issue: (int(issue.location), issue.rule))),
    )
