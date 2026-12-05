"""Canonical JSON and SHA-256 for semantic inputs."""

import hashlib
import json
from datetime import UTC, date, datetime
from decimal import Decimal
from uuid import UUID

from trading_analysis.core.errors import TradingAnalysisError


class CanonicalValueError(TradingAnalysisError):
    """Reject values without a canonical representation using a safe diagnostic."""


def canonical_decimal(value: Decimal, *, bounds: tuple[int, int] | None = None) -> str:
    """Normalize a finite Decimal, optionally bounding integer and fractional places."""
    if not isinstance(value, Decimal) or not value.is_finite():
        raise CanonicalValueError("Expected a finite Decimal")
    if value.is_zero():
        return "0"
    sign, digits, _ = value.as_tuple()
    end = len(digits)
    while digits[end - 1] == 0:
        end -= 1
    integer_places = value.adjusted() + 1
    scale = end - integer_places
    if bounds is not None and (integer_places > bounds[0] or scale > bounds[1]):
        raise CanonicalValueError("Decimal exceeds storage precision")
    return format(Decimal((sign, digits[:end], -scale)), "f")


def _json_value(value: object) -> object:
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise CanonicalValueError("Expected string JSON object keys")
        return {key: _json_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(item) for item in value]
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, Decimal):
        return canonical_decimal(value)
    if isinstance(value, datetime):
        if value.utcoffset() is None:
            raise CanonicalValueError("Expected an aware datetime")
        utc = value.astimezone(UTC).replace(tzinfo=None)
        return utc.isoformat(timespec="microseconds") + "Z"
    if isinstance(value, (date, UUID)):
        return str(value)
    raise CanonicalValueError("Unsupported canonical JSON value type")


def canonical_json(value: object) -> str:
    """Return compact, sorted, UTF-8-encodable JSON or raise CanonicalValueError."""
    try:
        encoded = json.dumps(
            _json_value(value), sort_keys=True, ensure_ascii=False, separators=(",", ":")
        )
        encoded.encode("utf-8")
    except (ValueError, TypeError, OverflowError, RecursionError):
        raise CanonicalValueError("Value cannot be encoded as canonical JSON") from None
    return encoded


def canonical_hash(value: object) -> str:
    """Return the lowercase SHA-256 of the canonical UTF-8 JSON."""
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()
