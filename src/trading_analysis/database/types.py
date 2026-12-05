"""C3 storage domains and exact SQLite encodings."""

import json
import re
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from typing import Any, cast
from uuid import UUID

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql as pg
from sqlalchemy.engine import Dialect
from sqlalchemy.exc import DontWrapMixin

from trading_analysis.core.errors import TradingAnalysisError

_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
_INVALID_TEXT = re.compile("[\\x00\\ud800-\\udfff]")


class StorageDomainError(TradingAnalysisError, DontWrapMixin):
    """Reject out-of-domain values with a diagnostic that omits the input."""

    code = "INVALID_STORED_VALUE"


def canonical_decimal(value: Decimal) -> str:
    """Return exact fixed-point text for a finite NUMERIC(30,12) value."""
    if not isinstance(value, Decimal) or not value.is_finite():
        raise StorageDomainError("Expected a finite Decimal")
    if value.is_zero():
        return "0"
    sign, digits, _ = value.as_tuple()
    end = len(digits)
    while digits[end - 1] == 0:
        end -= 1
    integer_places = value.adjusted() + 1
    scale = end - integer_places
    if integer_places > 18 or scale > 12:
        raise StorageDomainError("Decimal exceeds storage precision")
    return format(Decimal((sign, digits[:end], -scale)), "f")


def _utc(value: datetime) -> datetime:
    try:
        if isinstance(value, datetime) and value.utcoffset() is not None:
            return value.astimezone(UTC)
    except (OverflowError, ValueError, TypeError):
        pass
    raise StorageDomainError("Expected an aware datetime within the UTC storage range")


def instant_to_micros(value: datetime) -> int:
    """Encode an aware datetime as integer microseconds since the Unix epoch."""
    delta = _utc(value) - _EPOCH
    return (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds


def micros_to_instant(value: int) -> datetime:
    """Decode integer epoch microseconds to an aware UTC datetime."""
    if isinstance(value, int) and not isinstance(value, bool):
        try:
            return _EPOCH + timedelta(microseconds=value)
        except OverflowError:
            pass
    raise StorageDomainError("Expected integer microseconds within the UTC storage range")


class _StorageType[T](sa.TypeDecorator[T]):
    impl: sa.types.TypeEngine[Any] = sa.Text()
    _postgresql: sa.types.TypeEngine[Any] = sa.Text()

    def load_dialect_impl(self, dialect: Dialect) -> sa.types.TypeEngine[Any]:
        """Select the physical type."""
        return self._postgresql if dialect.name == "postgresql" else self.impl

    def process_bind_param(self, value: T | None, dialect: Dialect) -> object:
        """Validate and encode a non-null value."""
        return None if value is None else self._bind(value, dialect.name == "sqlite")

    def process_result_value(self, value: Any, dialect: Dialect) -> T | None:
        """Decode a non-null value."""
        return None if value is None else self._read(value, dialect.name == "sqlite")

    def _bind(self, value: T, sqlite: bool) -> object:
        raise NotImplementedError

    def _read(self, value: Any, sqlite: bool) -> T:
        return cast(T, value)


class ID(_StorageType[UUID]):
    """UUID with canonical SQLite text."""

    cache_ok = True
    _postgresql = pg.UUID()

    def _bind(self, value: UUID, sqlite: bool) -> UUID | str:
        if not isinstance(value, UUID):
            raise StorageDomainError("Expected a UUID")
        return str(value) if sqlite else value

    def _read(self, value: Any, sqlite: bool) -> UUID:
        return UUID(value) if sqlite else cast(UUID, value)


class Label(_StorageType[str]):
    """Nonempty UTF-8 text of at most 255 characters."""

    cache_ok = True
    _limit = 255

    def _bind(self, value: str, sqlite: bool) -> str:
        if not isinstance(value, str) or not 1 <= len(value) <= self._limit:
            raise StorageDomainError("Text length is outside its storage bounds")
        if _INVALID_TEXT.search(value):
            raise StorageDomainError("Expected UTF-8 text without NUL")
        return value


class Text(Label):
    """Nonempty UTF-8 text of at most 2048 characters."""

    cache_ok = True
    _limit = 2048


class Digest(_StorageType[str]):
    """Lowercase hexadecimal SHA-256 digest."""

    cache_ok = True

    def _bind(self, value: str, sqlite: bool) -> str:
        if not isinstance(value, str) or re.fullmatch("[0-9a-f]{64}", value) is None:
            raise StorageDomainError("Expected a lowercase SHA-256 digest")
        return value


class Count(_StorageType[int]):
    """Nonnegative signed 64-bit integer."""

    cache_ok = True
    impl = sa.Integer()
    _postgresql = sa.BigInteger()

    def _bind(self, value: int, sqlite: bool) -> int:
        if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value < 2**63:
            raise StorageDomainError("Expected a nonnegative signed 64-bit integer")
        return value


class Flag(_StorageType[bool]):
    """Boolean stored as zero or one on SQLite."""

    cache_ok = True
    impl = sa.Integer()
    _postgresql = sa.Boolean()

    def _bind(self, value: bool, sqlite: bool) -> bool | int:
        if not isinstance(value, bool):
            raise StorageDomainError("Expected a Boolean")
        return int(value) if sqlite else value

    def _read(self, value: Any, sqlite: bool) -> bool:
        return bool(value)


class Instant(_StorageType[datetime]):
    """Aware UTC datetime with microsecond precision."""

    cache_ok = True
    impl = sa.Integer()
    _postgresql = pg.TIMESTAMP(timezone=True, precision=6)

    def _bind(self, value: datetime, sqlite: bool) -> int | datetime:
        return instant_to_micros(value) if sqlite else _utc(value)

    def _read(self, value: Any, sqlite: bool) -> datetime:
        return micros_to_instant(value) if sqlite else _utc(value)


class Date(_StorageType[date]):
    """Calendar date stored as ISO text on SQLite."""

    cache_ok = True
    _postgresql = sa.Date()

    def _bind(self, value: date, sqlite: bool) -> date | str:
        if not isinstance(value, date) or isinstance(value, datetime):
            raise StorageDomainError("Expected a calendar date")
        return value.isoformat() if sqlite else value

    def _read(self, value: Any, sqlite: bool) -> date:
        return date.fromisoformat(value) if sqlite else cast(date, value)


class DecimalType(_StorageType[Decimal]):
    """Exact decimal, optionally restricted to positive values."""

    cache_ok = True
    _postgresql = sa.Numeric(30, 12)

    def __init__(self, *, positive: bool = False) -> None:
        """Enable the positive domain for columns such as tick_size."""
        super().__init__()
        self.positive = positive

    def _bind(self, value: Decimal, sqlite: bool) -> str | Decimal:
        encoded = canonical_decimal(value)
        if self.positive and value <= 0:
            raise StorageDomainError("Expected a positive Decimal")
        return encoded if sqlite else Decimal(encoded)

    def _read(self, value: Any, sqlite: bool) -> Decimal:
        decoded = Decimal(value) if sqlite and isinstance(value, str) else value
        return Decimal(canonical_decimal(decoded))


def _validate_json_strings(value: object) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise StorageDomainError("Expected string JSON object keys")
            _validate_json_strings(key)
            _validate_json_strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _validate_json_strings(item)
    elif isinstance(value, str) and _INVALID_TEXT.search(value):
        raise StorageDomainError("Expected UTF-8 JSON strings without NUL")


class Object(_StorageType[dict[str, Any]]):
    """Versioned, JSON-serializable object with string keys."""

    cache_ok = True
    _postgresql = pg.JSONB()

    def _bind(self, value: dict[str, Any], sqlite: bool) -> str | dict[str, Any]:
        version = value.get("version") if isinstance(value, dict) else None
        if type(version) is not int or version < 1:
            raise StorageDomainError("Expected a JSON object with a positive integer version")
        try:
            _validate_json_strings(value)
            encoded = json.dumps(
                value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
            )
        except (ValueError, TypeError, RecursionError):
            raise StorageDomainError("Expected a JSON-serializable object") from None
        return encoded if sqlite else value

    def _read(self, value: Any, sqlite: bool) -> dict[str, Any]:
        return cast(dict[str, Any], json.loads(value) if sqlite else value)
