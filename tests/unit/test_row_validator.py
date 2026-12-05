"""TC-007c and TC-007d checks using synthetic exports and typed rows."""

from collections import Counter
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from trading_analysis.data.importers.csv_parser import SYNTHETIC_DAILY_PROFILE, parse_csv
from trading_analysis.data.validators.rows import RowValidation, validate_rows
from trading_analysis.domain.bars import Disposition, Severity, SourceRow

BASE = SourceRow(2, date(2024, 3, 8), Decimal(10), Decimal(12), Decimal(9), Decimal(11), None, None)
FLAT = replace(BASE, high=Decimal(10), low=Decimal(10), close=Decimal(10))
CHANGED = replace(BASE, line=10, close=Decimal(12))
BAD_HIGH = replace(BASE, high=Decimal(8))
EXPORT = (
    "03/08/2024,10,12,9,11,4",
    "03/07/2024,20,22,19,21,4",
    "03/06/2024,30,32,29,31,4",
    "03/05/2024,40,42,39,41,4",
    "03/04/2024,50,52,49,51,4",
)


def _export_row(line: int, day: int, prices: str) -> SourceRow:
    open_, high, low, close = map(Decimal, prices.split())
    return SourceRow(line, date(2024, 3, day), open_, high, low, close, Decimal(4), None)


def _partition(
    original_lines: tuple[int, ...], result: RowValidation, parse_rejected: tuple[int, ...] = ()
) -> None:
    accepted = tuple(row.line for row in result.accepted)
    rejected = result.rejected_lines + parse_rejected
    duplicates = result.duplicate_lines
    assert len(original_lines) == len(accepted) + len(duplicates) + len(rejected)
    assert Counter(original_lines) == Counter(accepted + duplicates + rejected)
    assert set(accepted).isdisjoint(duplicates + rejected)
    assert set(duplicates).isdisjoint(rejected)


@pytest.mark.parametrize(
    ("field", "cell", "rule"),
    [
        pytest.param("date", "03/32/2024", "INVALID_DATE", id="date"),
        pytest.param("open", '"4,12"', "INVALID_GROUPING", id="grouping"),
        pytest.param("open", "text", "NOT_NUMERIC", id="nonnumeric"),
        pytest.param("open", "NaN", "NOT_FINITE", id="nonfinite"),
        pytest.param("open", "", "MISSING_VALUE", id="blank-open"),
        pytest.param("high", "", "MISSING_VALUE", id="blank-high"),
        pytest.param("low", "", "MISSING_VALUE", id="blank-low"),
        pytest.param("close", "", "MISSING_VALUE", id="blank-close"),
        pytest.param("open", "0", "NONPOSITIVE_PRICE", id="zero-open"),
        pytest.param("open", "-1", "NONPOSITIVE_PRICE", id="negative-open"),
        pytest.param("high", "0", "NONPOSITIVE_PRICE", id="zero-high"),
        pytest.param("high", "-1", "NONPOSITIVE_PRICE", id="negative-high"),
        pytest.param("low", "0", "NONPOSITIVE_PRICE", id="zero-low"),
        pytest.param("low", "-1", "NONPOSITIVE_PRICE", id="negative-low"),
        pytest.param("close", "0", "NONPOSITIVE_PRICE", id="zero-close"),
        pytest.param("close", "-1", "NONPOSITIVE_PRICE", id="negative-close"),
        pytest.param("volume", "-1", "NEGATIVE_VOLUME", id="negative-volume"),
        pytest.param("high", "29", "HIGH_BELOW_OPEN", id="high-below-open"),
        pytest.param("high", "30", "HIGH_BELOW_CLOSE", id="high-below-close"),
        pytest.param("low", "33", "HIGH_BELOW_LOW", id="high-below-low"),
        pytest.param("low", "31", "LOW_ABOVE_OPEN", id="low-above-open"),
        pytest.param("close", "28", "LOW_ABOVE_CLOSE", id="low-above-close"),
    ],
)
def test_tc_007c_single_cell_mutation(field: str, cell: str, rule: str) -> None:
    columns = ("date", "open", "high", "low", "close", "volume")
    record = EXPORT[2].split(",")
    record[columns.index(field)] = cell
    csv = "\n".join(("Date,Open,High,Low,Close,Volume", *EXPORT[:2], ",".join(record), *EXPORT[3:]))
    parsed = parse_csv(csv.encode(), SYNTHETIC_DAILY_PROFILE, max_bytes=4096, max_rows=5)
    result = validate_rows(parsed.rows, allow_zero_range=False)
    assert parsed.original == 5
    assert result.accepted == (
        _export_row(6, 4, "50 52 49 51"),
        _export_row(5, 5, "40 42 39 41"),
        _export_row(3, 7, "20 22 19 21"),
        _export_row(2, 8, "10 12 9 11"),
    )
    (issue,) = parsed.issues + result.issues
    issue_field = {"HIGH_BELOW_LOW": "high", "LOW_ABOVE_CLOSE": "low"}.get(rule, field)
    assert (issue.location, issue.field, issue.rule) == ("4", issue_field, rule)
    assert (issue.severity, issue.disposition) == (Severity.ERROR, Disposition.REJECT)
    parsed_lines = tuple(int(issue.location) for issue in parsed.issues)
    assert result.rejected_lines + parsed_lines == (4,)
    _partition((2, 3, 4, 5, 6), result, parsed_lines)
    _partition(tuple(row.line for row in parsed.rows), result)


@pytest.mark.parametrize(
    ("allow", "lines", "accepted", "duplicate", "rejected"),
    [
        pytest.param(True, (2,), (2,), (), (), id="allowed"),
        pytest.param(False, (2,), (), (), (2,), id="denied"),
        pytest.param(True, (10, 2), (2,), (10,), (), id="copied"),
        pytest.param(False, (10, 2), (), (), (2, 10), id="denied-copies"),
    ],
)
def test_tc_007c_zero_range(
    allow: bool,
    lines: tuple[int, ...],
    accepted: tuple[int, ...],
    duplicate: tuple[int, ...],
    rejected: tuple[int, ...],
) -> None:
    rows = tuple(replace(FLAT, line=line) for line in lines)
    result = validate_rows(rows, allow_zero_range=allow)
    assert tuple(row.line for row in result.accepted) == accepted
    assert result.duplicate_lines == duplicate
    assert result.rejected_lines == rejected
    severity, disposition = (
        (Severity.WARNING, Disposition.ACCEPT)
        if allow
        else (Severity.ERROR, Disposition.QUARANTINE)
    )
    assert [(i.location, i.field, i.rule, i.severity, i.disposition) for i in result.issues] == [
        (str(line), "ROW", "ZERO_RANGE", severity, disposition) for line in accepted or rejected
    ]
    _partition(lines, result)


@pytest.mark.parametrize(
    "row",
    [
        pytest.param(replace(BASE, volume=Decimal(0)), id="zero-volume"),
        pytest.param(replace(BASE, high=Decimal(10), close=Decimal(9)), id="equal-at-bounds"),
    ],
)
def test_tc_007c_valid_boundaries(row: SourceRow) -> None:
    result = validate_rows((row,), allow_zero_range=False)
    assert result == RowValidation((row,), (), (), ())
    _partition((2,), result)


@pytest.mark.parametrize(
    ("row", "field", "rule"),
    [
        (replace(FLAT, open=Decimal(11)), "high", "HIGH_BELOW_OPEN"),
        (
            replace(BASE, open=Decimal(-1), high=Decimal(0), volume=Decimal(-1)),
            "open",
            "NONPOSITIVE_PRICE",
        ),
        (replace(BAD_HIGH, volume=Decimal(-1)), "volume", "NEGATIVE_VOLUME"),
    ],
    ids=["open-outside-flat", "first-nonpositive", "volume-before-shape"],
)
def test_tc_007c_first_failure(row: SourceRow, field: str, rule: str) -> None:
    result = validate_rows((row,), allow_zero_range=True)
    (issue,) = result.issues
    assert (issue.location, issue.field, issue.rule) == ("2", field, rule)
    assert (issue.severity, issue.disposition) == (Severity.ERROR, Disposition.REJECT)
    assert result.rejected_lines == (2,)
    _partition((2,), result)


@pytest.mark.parametrize(
    "copies",
    [
        pytest.param((BASE, BASE), id="identical"),
        pytest.param(
            (replace(BASE, open=Decimal("10.0")), replace(BASE, open=Decimal("10.00"))), id="scale"
        ),
        pytest.param((replace(BASE, change_percent=Decimal(2)),), id="change-only"),
    ],
)
def test_tc_007d_duplicates(copies: tuple[SourceRow, ...]) -> None:
    rows: tuple[SourceRow, ...] = (replace(copies[0], line=12), BASE)
    if len(copies) == 2:
        rows = (*rows, replace(copies[1], line=3))
    result = validate_rows(rows, allow_zero_range=False)
    assert result == RowValidation((BASE,), (3, 12) if len(copies) == 2 else (12,), (), ())
    assert result.accepted[0] is BASE
    _partition(tuple(row.line for row in rows), result)


@pytest.mark.parametrize(
    ("rows", "lines", "field", "rule"),
    [
        ((BASE, CHANGED), (2, 10), "ROW", "CONFLICTING_KEY"),
        ((replace(BASE, line=11), CHANGED, BASE), (2, 10, 11), "ROW", "CONFLICTING_KEY"),
        ((BASE, replace(BASE, line=10, volume=Decimal(0))), (2, 10), "ROW", "CONFLICTING_KEY"),
        ((BASE, replace(BASE, line=10, open=Decimal(0))), (2, 10), "ROW", "CONFLICTING_KEY"),
        ((replace(BAD_HIGH, line=10), BAD_HIGH), (2, 10), "high", "HIGH_BELOW_OPEN"),
    ],
    ids=[
        "conflict",
        "conflict-with-copy",
        "null-vs-zero",
        "conflict-before-value",
        "identical-invalid",
    ],
)
def test_tc_007d_rejected_groups(
    rows: tuple[SourceRow, ...], lines: tuple[int, ...], field: str, rule: str
) -> None:
    result = validate_rows(rows, allow_zero_range=False)
    assert result.rejected_lines == lines
    assert [(i.location, i.field, i.rule, i.severity, i.disposition) for i in result.issues] == [
        (str(line), field, rule, Severity.ERROR, Disposition.REJECT) for line in lines
    ]
    _partition(tuple(row.line for row in rows), result)


def test_tc_007d_receipt_fixture_partition() -> None:
    rows = (
        replace(BASE, line=2, session_date=date(2024, 3, 8), high=Decimal(8)),
        replace(BASE, line=3, session_date=date(2024, 3, 7), close=Decimal(12)),
        replace(BASE, line=4, session_date=date(2024, 3, 7)),
        replace(FLAT, line=5, session_date=date(2024, 3, 6)),
        replace(BASE, line=6, session_date=date(2024, 3, 5)),
        replace(BASE, line=7, session_date=date(2024, 3, 5)),
        replace(BASE, line=8, session_date=date(2024, 3, 4), close=Decimal(12)),
        replace(BASE, line=9, session_date=date(2024, 3, 1)),
    )
    result = validate_rows(rows, allow_zero_range=True)
    assert tuple(row.line for row in result.accepted) == (9, 8, 6, 5)
    assert result.rejected_lines == (2, 3, 4)
    assert result.duplicate_lines == (7,)
    assert [(i.location, i.rule) for i in result.issues] == [
        ("2", "HIGH_BELOW_OPEN"),
        ("3", "CONFLICTING_KEY"),
        ("4", "CONFLICTING_KEY"),
        ("5", "ZERO_RANGE"),
    ]
    _partition((2, 3, 4, 5, 6, 7, 8, 9), result)
