"""Source bar values and quality issues shared by the import pipeline."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum


class Severity(StrEnum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class Disposition(StrEnum):
    ACCEPT = "ACCEPT"
    SKIP = "SKIP"
    REJECT = "REJECT"
    QUARANTINE = "QUARANTINE"


@dataclass(frozen=True)
class RowIssue:
    location: str
    field: str
    rule: str
    severity: Severity
    disposition: Disposition
    detail: str


@dataclass(frozen=True)
class SourceRow:
    line: int
    session_date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal | None
    change_percent: Decimal | None
