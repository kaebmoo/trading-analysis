"""Parse bounded, date-only daily OHLC exports with explicit profiles."""

import csv
import hashlib
import io
import os
import re
import stat
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from types import MappingProxyType
from typing import ClassVar

from trading_analysis.core.canonical import CanonicalValueError, canonical_decimal
from trading_analysis.core.errors import InvalidInputError
from trading_analysis.domain.bars import Disposition, RowIssue, Severity, SourceRow

_PRICES = ("open", "high", "low", "close")
_REQUIRED = ("date", *_PRICES)
_FIELDS = (*_REQUIRED, "volume", "change_percent")
# The strict reader still permits literal quotes inside unquoted fields.
_CSV_FIELD = r'(?:"(?:[^"\r\n]++|"")*+"|[^",\r\n]*+)'
_QUOTED_RECORD = re.compile(rf"{_CSV_FIELD}(?:,{_CSV_FIELD})*+")
_NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)")
_EXPONENT = re.compile(r"[+-]?[0-9.,]+[eE][+-]?[0-9]+")
_NONFINITE = re.compile(r"[+-]?(?:s?nan|inf(?:inity)?)", re.IGNORECASE)
_VOLUME_SUFFIX = re.compile(r"(?<=[0-9])[A-Za-z]+$")
_VOLUME_POWERS = {"K": 3, "M": 6}


class CsvFileError(InvalidInputError):
    """Reject a whole file with a fixed diagnostic and stable rule."""

    rule: ClassVar[str]
    message: ClassVar[str]

    def __init__(self) -> None:
        super().__init__(self.message)


class FileTooLargeError(CsvFileError):
    rule, message = "FILE_TOO_LARGE", "The input exceeds the byte limit."


class TooManyRowsError(CsvFileError):
    rule, message = "TOO_MANY_ROWS", "The input exceeds the record limit."


class InvalidEncodingError(CsvFileError):
    rule, message = "INVALID_ENCODING", "The input must use UTF-8 encoding."


class MalformedCsvError(CsvFileError):
    rule, message = "MALFORMED_CSV", "The CSV structure is malformed."


class NoRecordsError(CsvFileError):
    rule, message = "NO_RECORDS", "The input contains no data records."


class MissingColumnError(CsvFileError):
    rule, message = "MISSING_COLUMN", "The header lacks a required column."


class AmbiguousHeaderError(CsvFileError):
    rule, message = "AMBIGUOUS_HEADER", "The header has duplicate columns or aliases."


class UnknownColumnError(CsvFileError):
    rule, message = "UNKNOWN_COLUMN", "The header contains an unrecognized column."


class DisallowedPathError(CsvFileError):
    rule, message = "DISALLOWED_PATH", "The path must identify a readable regular file."


class UnsupportedFileError(CsvFileError):
    rule, message = "UNSUPPORTED_FILE", "Archive and binary inputs are unsupported."


@dataclass(frozen=True)
class CsvProfile:
    """Versioned header spellings and date and number formats."""

    name: str
    version: int
    date_format: str
    decimal_separator: str
    thousands_separator: str | None
    aliases: Mapping[str, tuple[str, ...]]
    keep_change_percent: bool

    def __post_init__(self) -> None:
        if not self.name or not re.fullmatch(r"[^\x00\ud800-\udfff]{1,255}", self.parser_version):
            raise InvalidInputError("The CSV profile has an invalid name.")
        if not self.date_format or self.decimal_separator not in (".", ","):
            raise InvalidInputError("The CSV profile has invalid date or decimal settings.")
        if self.thousands_separator in ("", self.decimal_separator):
            raise InvalidInputError("The CSV profile has an invalid thousands separator.")
        if any(not self.aliases.get(field) for field in _REQUIRED) or self.aliases.keys() - _FIELDS:
            raise InvalidInputError("The CSV profile has invalid canonical fields.")
        spellings: dict[str, str] = {}
        for field, aliases in self.aliases.items():
            for alias in aliases:
                if spellings.setdefault(alias, field) != field:
                    raise InvalidInputError("The CSV profile has competing header aliases.")
        object.__setattr__(self, "aliases", MappingProxyType(dict(self.aliases)))

    @property
    def parser_version(self) -> str:
        return f"csv-v1:{self.name}@{self.version}"


SYNTHETIC_DAILY_PROFILE = CsvProfile(
    name="synthetic-daily",
    version=1,
    date_format="%m/%d/%Y",
    decimal_separator=".",
    thousands_separator=",",
    aliases={
        "date": ("Date",),
        "open": ("Open",),
        "high": ("High",),
        "low": ("Low",),
        "close": ("Price", "Close"),
        "volume": ("Vol.", "Volume"),
        "change_percent": ("Change %",),
    },
    keep_change_percent=True,
)


@dataclass(frozen=True)
class ParsedCsv:
    checksum: str
    original: int
    rows: tuple[SourceRow, ...]
    issues: tuple[RowIssue, ...]


_ISSUE_DETAILS = {
    "INVALID_DATE": "The date does not match the profile format.",
    "MISSING_VALUE": "The required value is blank.",
    "INVALID_GROUPING": "The thousands grouping does not match the profile.",
    "NOT_NUMERIC": "The value must be a plain decimal number.",
    "NOT_FINITE": "The value must be finite.",
    "OUT_OF_BOUNDS": "The value exceeds storage precision.",
    "INVALID_VOLUME_SUFFIX": "The volume multiplier must be K or M.",
    "INVALID_PERCENT": "The change must be a decimal number with an optional percent sign.",
}


class _InvalidValue(Exception):
    pass


def _physical_lines(contents: str) -> Iterator[str]:
    for line in io.StringIO(contents, newline=""):
        if '"' in line and not _QUOTED_RECORD.fullmatch(line.rstrip("\r\n")):
            raise MalformedCsvError
        yield line


def _column_positions(header: list[str], profile: CsvProfile) -> dict[str, int]:
    aliases = {name: field for field, names in profile.aliases.items() for name in names}
    positions: dict[str, int] = {}
    for index, name in enumerate(header):
        field = aliases.get(name.strip())
        if field is None:
            raise UnknownColumnError
        if field in positions:
            raise AmbiguousHeaderError
        positions[field] = index
    if any(field not in positions for field in _REQUIRED):
        raise MissingColumnError
    return positions


def _date(value: str, date_format: str) -> date:
    if not value:
        raise _InvalidValue("MISSING_VALUE")
    try:
        parsed = datetime.strptime(value, date_format)
    except ValueError:
        raise _InvalidValue("INVALID_DATE") from None
    # strptime requires four digits for %Y even where strftime omits leading zeros.
    year = f"{parsed.year:04d}"
    padded_format = re.sub(r"%%|%Y", lambda token: year if token[0] == "%Y" else "%%", date_format)
    if parsed.strftime(padded_format) != value:
        raise _InvalidValue("INVALID_DATE")
    return parsed.date()


def _number(value: str, profile: CsvProfile, *, power: int = 0, percent: bool = False) -> Decimal:
    if not value:
        raise _InvalidValue("INVALID_PERCENT" if percent else "MISSING_VALUE")
    if _NONFINITE.fullmatch(value):
        raise _InvalidValue("NOT_FINITE")
    if _EXPONENT.fullmatch(value):
        raise _InvalidValue("NOT_NUMERIC")
    separator = profile.thousands_separator
    decimal = profile.decimal_separator
    if separator is not None and separator in value:
        whole, _, fraction = value.partition(decimal)
        unsigned = whole[1:] if whole.startswith(("+", "-")) else whole
        grouping = rf"[0-9]{{1,3}}(?:{re.escape(separator)}[0-9]{{3}})+"
        if separator in fraction or not re.fullmatch(grouping, unsigned):
            raise _InvalidValue("INVALID_GROUPING")
        value = value.replace(separator, "")
    elif separator is None and ("," if decimal == "." else ".") in value:
        raise _InvalidValue("INVALID_GROUPING")
    value = value.replace(decimal, ".")
    if not _NUMBER.fullmatch(value):
        raise _InvalidValue("INVALID_PERCENT" if percent else "NOT_NUMERIC")
    # Construct the scaled Decimal directly so caller context cannot round it.
    result = Decimal(f"{value}e{power}")
    try:
        canonical_decimal(result, bounds=(18, 12))
    except CanonicalValueError:
        raise _InvalidValue("OUT_OF_BOUNDS") from None
    return result


def _volume(value: str, profile: CsvProfile) -> Decimal | None:
    if value in ("", "-"):
        return None
    suffix = _VOLUME_SUFFIX.search(value)
    if suffix is None:
        return _number(value, profile)
    power = _VOLUME_POWERS.get(suffix[0])
    if power is None:
        raise _InvalidValue("INVALID_VOLUME_SUFFIX")
    return _number(value[: suffix.start()], profile, power=power)


def _parse_row(
    line: int, fields: list[str], positions: dict[str, int], profile: CsvProfile
) -> SourceRow | RowIssue:
    def cell(field: str) -> str:
        return fields[positions[field]].strip() if field in positions else ""

    field = "date"
    try:
        session = _date(cell(field), profile.date_format)
        prices = []
        for field in _PRICES:
            prices.append(_number(cell(field), profile))
        field = "volume"
        volume = _volume(cell(field), profile)
        field = "change_percent"
        change = cell(field) if profile.keep_change_percent else ""
        percent = _number(change.removesuffix("%"), profile, percent=True) if change else None
    except _InvalidValue as exc:
        rule = str(exc)
        return RowIssue(
            str(line), field, rule, Severity.ERROR, Disposition.REJECT, _ISSUE_DETAILS[rule]
        )
    open_, high, low, close = prices
    return SourceRow(line, session, open_, high, low, close, volume, percent)


def parse_csv(data: bytes, profile: CsvProfile, *, max_bytes: int, max_rows: int) -> ParsedCsv:
    """Return sorted source rows and rejections, or raise a whole-file error."""
    if len(data) > max_bytes:
        raise FileTooLargeError
    utf16_bom = data.startswith((b"\xff\xfe", b"\xfe\xff"))
    if data.startswith((b"PK\x03\x04", b"\x1f\x8b")) or (b"\x00" in data and not utf16_bom):
        raise UnsupportedFileError
    checksum = hashlib.sha256(data).hexdigest()
    try:
        contents = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise InvalidEncodingError from None

    reader = csv.reader(_physical_lines(contents), strict=True)
    records: list[list[str]] = []
    try:
        header = next(reader, None)
        if header is None:
            raise NoRecordsError
        if not header:
            raise MalformedCsvError
        for record in reader:
            if len(record) != len(header):
                raise MalformedCsvError
            records.append(record)
            if len(records) > max_rows:
                break
    except csv.Error:
        raise MalformedCsvError from None

    positions = _column_positions(header, profile)
    if not records:
        raise NoRecordsError
    if len(records) > max_rows:
        raise TooManyRowsError
    rows, issues = [], []
    for line, record in enumerate(records, start=2):
        result = _parse_row(line, record, positions, profile)
        if isinstance(result, RowIssue):
            issues.append(result)
        else:
            rows.append(result)
    rows.sort(key=lambda row: (row.session_date, row.line))
    return ParsedCsv(checksum, len(records), tuple(rows), tuple(issues))


def read_bounded_file(path: Path, *, max_bytes: int) -> tuple[bytes, str]:
    """Read a regular file via one descriptor and return a safe basename."""
    if ".." in path.parts:
        raise DisallowedPathError
    data = bytearray()
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode):
                raise DisallowedPathError
            if info.st_size > max_bytes:
                raise FileTooLargeError
            while len(data) <= max_bytes:
                chunk = os.read(fd, min(65536, max_bytes + 1 - len(data)))
                if not chunk:
                    break
                data.extend(chunk)
        finally:
            os.close(fd)
    except (OSError, ValueError):
        raise DisallowedPathError from None
    if len(data) > max_bytes:
        raise FileTooLargeError
    name = re.sub(r"[^A-Za-z0-9._ -]", "_", path.name)[:255]
    return bytes(data), name or "upload"
