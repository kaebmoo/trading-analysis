import hashlib
import inspect
import os
from dataclasses import replace
from datetime import date
from decimal import Decimal, localcontext
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

from trading_analysis.core.errors import InvalidInputError
from trading_analysis.core.settings import Settings
from trading_analysis.data.importers import csv_parser as csv
from trading_analysis.domain.bars import Disposition, Severity, SourceRow

PROFILE = csv.SYNTHETIC_DAILY_PROFILE
FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "csv"
HEADER = b"Date,Price,Open,High,Low\n"
ROW = b"09/14/2048,11,10,12,9\n"
SIMPLE = SourceRow(
    2, date(2048, 9, 14), Decimal(10), Decimal(12), Decimal(9), Decimal(11), None, None
)


def parse(data: bytes, profile: csv.CsvProfile = PROFILE) -> csv.ParsedCsv:
    return csv.parse_csv(data, profile, max_bytes=4096, max_rows=10)


def check_error(
    caught: pytest.ExceptionInfo[csv.CsvFileError],
    error: type[csv.CsvFileError],
    rule: str,
    *private: str,
) -> None:
    assert type(caught.value) is error
    assert isinstance(caught.value, InvalidInputError)
    assert caught.value.code == "INVALID_INPUT"
    assert (caught.value.rule, caught.value.exit_code) == (rule, 2)
    assert str(caught.value) == error.message
    assert all(value not in str(caught.value) for value in private)


@pytest.mark.parametrize("filename", ["descending.csv", "descending_bom.csv"], ids=["utf8", "bom"])
def test_tc_007a_descending_export(filename: str) -> None:
    data = (FIXTURES / filename).read_bytes()
    expected = []
    for line, day, prices, volume, percent in [
        (6, 12, "9 11 8 10", None, Decimal(0)),
        (5, 14, "10 12 9 11", Decimal(25), None),
        (4, 16, "11 13 10 12", Decimal(2000000), Decimal("-3.5")),
        (3, 17, "13 15 12 14", Decimal(1200), Decimal(2)),
        (2, 19, "1230 1240 1220 1234.50", None, Decimal("-1.25")),
    ]:
        open_, high, low, close = map(Decimal, prices.split())
        expected.append(
            SourceRow(line, date(2048, 9, day), open_, high, low, close, volume, percent)
        )
    assert parse(data) == csv.ParsedCsv(hashlib.sha256(data).hexdigest(), 5, tuple(expected), ())
    if filename == "descending_bom.csv":
        original = (FIXTURES / "descending.csv").read_bytes()
        assert data == b"\xef\xbb\xbf" + original
        assert parse(data).checksum != parse(original).checksum


@pytest.mark.parametrize(
    ("header", "row"),
    [
        pytest.param(b"Date,Close,Open,High,Low", ROW, id="close-alias"),
        pytest.param(b"Low,High,Open,Price,Date", b"9,12,10,11,09/14/2048", id="reordered"),
        pytest.param(b" Date , Price ,Open , High, Low ", ROW, id="header-whitespace"),
    ],
)
def test_tc_007a_header_variants(header: bytes, row: bytes) -> None:
    result = parse(header + b"\n" + row)
    assert (result.rows, result.issues) == ((SIMPLE,), ())


@pytest.mark.parametrize(
    ("column", "cell", "volume", "change", "keep"),
    [
        pytest.param(b"Volume", b"4", Decimal(4), None, True, id="volume-alias"),
        pytest.param(b"Vol.", b"4", Decimal(4), None, True, id="no-change"),
        pytest.param(b"Change %", b"-2%", None, Decimal(-2), True, id="no-volume"),
        pytest.param(b"Change %", b"ignored-canary", None, None, False, id="ignore-change"),
    ],
)
def test_tc_007a_optional_columns(
    column: bytes, cell: bytes, volume: Decimal | None, change: Decimal | None, keep: bool
) -> None:
    data = HEADER.rstrip() + b"," + column + b"\n" + ROW.rstrip() + b"," + cell
    result = parse(data, replace(PROFILE, keep_change_percent=keep))
    assert result.rows == (replace(SIMPLE, volume=volume, change_percent=change),)
    assert result.issues == ()


def test_tc_007a_decimal_comma_profile() -> None:
    profile = replace(
        PROFILE, date_format="%Y-%m-%d", decimal_separator=",", thousands_separator="."
    )
    assert parse(HEADER + b'2048-09-14,"1.234,50",10,12,9', profile).rows == (
        replace(SIMPLE, close=Decimal("1234.50")),
    )


def test_tc_007a_profile_version_and_four_digit_year() -> None:
    assert PROFILE.parser_version == "csv-v1:synthetic-daily@1"
    assert parse(HEADER + ROW.replace(b"2048", b"0048")).rows == (
        replace(SIMPLE, session_date=date(48, 9, 14)),
    )


@pytest.mark.parametrize(
    "changes",
    [
        pytest.param({"aliases": {"date": ("Date",)}}, id="missing-required-aliases"),
        pytest.param({"aliases": dict(PROFILE.aliases) | {"low": ("Open",)}}, id="shared-alias"),
        pytest.param({"thousands_separator": "."}, id="same-separators"),
    ],
)
def test_tc_007a_invalid_profile(changes: dict[str, Any]) -> None:
    with pytest.raises(InvalidInputError):
        replace(PROFILE, **changes)


@pytest.mark.parametrize(
    ("field", "value", "rule"),
    [
        pytest.param("date", "9/14/2048", "INVALID_DATE", id="unpadded-date"),
        pytest.param("date", "09/31/2048", "INVALID_DATE", id="impossible-date"),
        pytest.param("date", "", "MISSING_VALUE", id="missing-date"),
        pytest.param("low", "  ", "MISSING_VALUE", id="missing-price"),
        pytest.param("close", "12,34", "INVALID_GROUPING", id="bad-thousands"),
        pytest.param("open", "text-canary", "NOT_NUMERIC", id="nonnumeric"),
        pytest.param("open", "1e2", "NOT_NUMERIC", id="exponent"),
        pytest.param("change_percent", "1e2%", "NOT_NUMERIC", id="percent-exponent"),
        pytest.param("high", "+nAn", "NOT_FINITE", id="nan"),
        pytest.param("high", "-INFINITY", "NOT_FINITE", id="infinity"),
        pytest.param("low", "1000000000000000000", "OUT_OF_BOUNDS", id="integer-bound"),
        pytest.param("low", "0.0000000000001", "OUT_OF_BOUNDS", id="fraction-bound"),
        pytest.param("volume", "1000000000000M", "OUT_OF_BOUNDS", id="scaled-volume-bound"),
        pytest.param("volume", "3B", "INVALID_VOLUME_SUFFIX", id="volume-suffix"),
        pytest.param("change_percent", "11%%", "INVALID_PERCENT", id="bad-percent"),
    ],
)
def test_tc_007a_row_issue(field: str, value: str, rule: str) -> None:
    fields = dict(date="09/14/2048", close="11", open="10", high="12", low="9")
    fields.update(volume="", change_percent="")
    fields[field] = value
    bad = ",".join(f'"{cell}"' for cell in fields.values()).encode() + b"\n"
    header = HEADER.rstrip() + b",Vol.,Change %\n"
    good = ROW.rstrip() + b",,\n"
    result = parse(header + good + bad + good)
    assert result.original == 3
    assert result.rows == (SIMPLE, replace(SIMPLE, line=4))
    (issue,) = result.issues
    assert (issue.location, issue.field, issue.rule) == ("3", field, rule)
    assert issue.severity is Severity.ERROR
    assert issue.disposition is Disposition.REJECT
    assert issue.detail and (not value or value not in issue.detail)


def test_tc_007a_first_issue_in_field_order_and_line_order() -> None:
    result = parse(HEADER + b"date-canary,bad,bad,bad,bad\n09/14/2048,bad,bad,bad,bad\n" + ROW)
    assert [i.location for i in result.issues] == ["2", "3"]
    assert [i.field for i in result.issues] == ["date", "open"]


def test_tc_007a_decimal_bounds_and_deferred_sign_checks() -> None:
    data = (
        HEADER.rstrip() + b",Vol.\n09/14/2048,+999999999999999999.123456789012,-1,0,2,"
        b"123456789012345.67890123456789K"
    )
    with localcontext() as context:
        context.prec = 2
        result = parse(data)
    (row,) = result.rows
    assert (row.open, row.high, row.low) == (Decimal(-1), Decimal(0), Decimal(2))
    assert row.close == Decimal("999999999999999999.123456789012")
    assert row.volume == Decimal("123456789012345678.90123456789")


def test_tc_007a_grouping_disabled() -> None:
    result = parse(
        HEADER + b'09/14/2048,"1,234",10,12,9', replace(PROFILE, thousands_separator=None)
    )
    assert [issue.rule for issue in result.issues] == ["INVALID_GROUPING"]
    assert result.rows == ()


FILE_CASES = {
    (csv.AmbiguousHeaderError, "AMBIGUOUS_HEADER"): {
        "price-close": HEADER.rstrip() + b",Close\n",
        "volume-aliases": HEADER.rstrip() + b",Vol.,Volume\n",
        "repeat-open": HEADER.rstrip() + b", Open \n",
    },
    (csv.UnknownColumnError, "UNKNOWN_COLUMN"): {
        "case-sensitive": HEADER.replace(b"Open", b"open"),
        "unknown-column": HEADER.rstrip() + b",header-canary\n",
    },
    (csv.MissingColumnError, "MISSING_COLUMN"): {
        f"missing-{name}": HEADER.replace(column, b"")
        for name, column in dict(
            date=b"Date,", close=b"Price,", open=b"Open,", high=b"High,", low=b",Low"
        ).items()
    },
    (csv.MalformedCsvError, "MALFORMED_CSV"): {
        "unbalanced-quote": HEADER + b'"quote-canary,11,10,12,9',
        "unquoted-quote": HEADER + b'09/14/2048,11,10,1"2,9',
        "too-few-fields": HEADER + b"09/14/2048,11,10,12\n",
        "too-many-fields": HEADER + ROW.rstrip() + b",extra-canary",
        "empty-line": HEADER + ROW + b"\n" + ROW,
        "embedded-newline": HEADER + b'09/14/2048,"1\n1",10,12,9',
    },
    (csv.InvalidEncodingError, "INVALID_ENCODING"): {
        "invalid-utf8": HEADER + b"\xff",
        "utf16-bom": (HEADER + ROW).decode().encode("utf-16"),
    },
    (csv.UnsupportedFileError, "UNSUPPORTED_FILE"): {
        "nul": HEADER + ROW + b"\x00",
        "zip": b"PK\x03\x04zip-canary",
        "gzip": b"\x1f\x8bgzip-canary",
    },
    (csv.NoRecordsError, "NO_RECORDS"): {"header-only": HEADER, "empty": b""},
}


@pytest.mark.parametrize(
    ("data", "error", "rule"),
    [
        pytest.param(data, error, rule, id=name)
        for (error, rule), cases in FILE_CASES.items()
        for name, data in cases.items()
    ],
)
def test_tc_007b_file_errors(data: bytes, error: type[csv.CsvFileError], rule: str) -> None:
    with pytest.raises(error) as caught:
        parse(data)
    check_error(caught, error, rule, "Date", "09/14/2048", "canary", "Open", "Volume")
    assert not data or data.decode("utf-8", errors="replace") not in str(caught.value)


def test_tc_007b_byte_limit() -> None:
    data = HEADER + ROW.rstrip()
    assert csv.parse_csv(data, PROFILE, max_bytes=len(data), max_rows=1).rows == (SIMPLE,)
    with pytest.raises(csv.FileTooLargeError) as caught:
        csv.parse_csv(data + b" ", PROFILE, max_bytes=len(data), max_rows=1)
    check_error(caught, csv.FileTooLargeError, "FILE_TOO_LARGE", "09/14/2048", "Date")


def test_tc_007b_row_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    data = HEADER + ROW * 3
    assert csv.parse_csv(data, PROFILE, max_bytes=1000, max_rows=3).original == 3

    def unexpected_value_parse(*args: object) -> None:
        pytest.fail("Values parsed before the record limit was checked")

    monkeypatch.setattr(csv, "_parse_row", unexpected_value_parse)
    with pytest.raises(csv.TooManyRowsError) as caught:
        csv.parse_csv(data + ROW, PROFILE, max_bytes=1000, max_rows=3)
    check_error(caught, csv.TooManyRowsError, "TOO_MANY_ROWS", "09/14/2048", "Date")


def test_tc_007b_settings_limits() -> None:
    settings = Settings()
    assert (settings.csv_max_bytes, settings.csv_max_rows) == (10485760, 100000)
    limits = dict(max_bytes=settings.csv_max_bytes, max_rows=settings.csv_max_rows)
    assert csv.parse_csv(HEADER + ROW, PROFILE, **limits).rows == (SIMPLE,)


def test_tc_007b_read_regular_file(tmp_path: Path) -> None:
    path = tmp_path / "synthetic +?名.csv"
    data = HEADER + ROW
    path.write_bytes(data)
    assert csv.read_bounded_file(path, max_bytes=len(data)) == (data, "synthetic ___.csv")


@pytest.mark.parametrize(
    "kind", ["symlink", "directory", "missing", "traversal", "fifo", "unreadable"]
)
def test_tc_007b_read_disallowed_path(
    kind: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "private-canary"
    if kind == "symlink":
        path.symlink_to(tmp_path / "target")
        (tmp_path / "target").write_bytes(ROW)
    elif kind == "directory":
        path.mkdir()
    elif kind == "traversal":
        path.write_bytes(ROW)
        path = tmp_path / ".." / tmp_path.name / path.name
    elif kind == "fifo":
        os.mkfifo(path)
    elif kind == "unreadable":
        path.write_bytes(ROW)
        monkeypatch.setattr(os, "open", Mock(side_effect=PermissionError("private-canary")))
    with pytest.raises(csv.DisallowedPathError) as caught:
        csv.read_bounded_file(path, max_bytes=4096)
    check_error(caught, csv.DisallowedPathError, "DISALLOWED_PATH", str(tmp_path), "private-canary")


@pytest.mark.parametrize("growing", [False, True], ids=["oversize-on-open", "grew-after-stat"])
def test_tc_007b_read_cap(growing: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "private-canary"
    path.write_bytes(b"1234" if growing else b"12345")
    real_read = os.read
    requests: list[int] = []

    def bounded_read(fd: int, size: int) -> bytes:
        requests.append(size)
        if not growing or sum(requests) > 5:
            pytest.fail("The file read exceeded its bound")
        with path.open("ab") as stream:
            stream.write(b"5")
        return real_read(fd, size)

    monkeypatch.setattr(os, "read", bounded_read)
    with pytest.raises(csv.FileTooLargeError) as caught:
        csv.read_bounded_file(path, max_bytes=4)
    check_error(caught, csv.FileTooLargeError, "FILE_TOO_LARGE", str(path), "12345")
    assert requests == ([5] if growing else [])


def test_tc_007b_zero_market_imports() -> None:
    source = inspect.getsource(csv)
    for name in ("sqlalchemy", "trading_analysis.database", "trading_analysis.services"):
        assert name not in source
