"""Registry values, validation and immutable series identity."""

import re
from dataclasses import dataclass, fields
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from trading_analysis.core.canonical import canonical_hash
from trading_analysis.core.errors import TradingAnalysisError

type VolumeKind = Literal["none", "unreliable", "reliable"]

UNKNOWN_SYMBOL_HINT = (
    'register the instrument and a series with "trading-analysis registry", then retry'
)
INACTIVE_INSTRUMENT_HINT = (
    'enable the instrument with "trading-analysis registry instrument-enable", then retry'
)


class RegistryError(TradingAnalysisError):
    """Invalid input, unknown or ambiguous identity, or conflicting registry state."""

    exit_code = 2


class UnknownSymbolError(RegistryError):
    code = "UNKNOWN_SYMBOL"
    hint = UNKNOWN_SYMBOL_HINT


class AmbiguousSeriesError(RegistryError):
    code = "AMBIGUOUS_SERIES"


class SeriesNotFoundError(RegistryError):
    code = "SERIES_NOT_FOUND"


class InactiveInstrumentError(RegistryError):
    code = "INACTIVE_INSTRUMENT"
    hint = INACTIVE_INSTRUMENT_HINT


class UnitMismatchError(RegistryError):
    code = "UNIT_MISMATCH"


class DuplicateRegistrationError(RegistryError):
    code = "DUPLICATE_REGISTRATION"


class InvalidRegistryValueError(RegistryError):
    code = "INVALID_REGISTRY_VALUE"


@dataclass(frozen=True)
class Instrument:
    id: UUID
    public_key: str
    symbol: str
    asset_class: str
    venue: str
    base: str
    quote: str
    price_unit: str
    tick_size: Decimal | None
    display_scale: int
    enabled: bool


@dataclass(frozen=True)
class SeriesDefinition:
    provider: str
    provider_symbol: str
    quote_basis: str
    adjustment: str
    price_unit: str
    volume_unit: str | None
    capabilities: dict[str, object]


@dataclass(frozen=True)
class Series(SeriesDefinition):
    id: UUID
    instrument_id: UUID
    profile_id: UUID
    rights_profile: str
    definition_hash: str
    generation: int


@dataclass(frozen=True)
class ProfileIdentity:
    id: UUID
    name: str
    version: str
    verification: str
    profile_hash: str


@dataclass(frozen=True)
class SeriesMetadata:
    instrument_id: UUID
    public_key: str
    symbol: str
    asset_class: str
    venue: str
    base: str
    quote: str
    price_unit: str
    series_id: UUID
    source: str
    provider_symbol: str
    quote_basis: str
    adjustment: str
    volume_unit: str | None
    capabilities: dict[str, object]
    volume_kind: VolumeKind
    rights_profile: str
    generation: int
    profile_id: UUID
    profile_name: str
    profile_version: str
    profile_verification: str
    profile_hash: str


def series_definition_hash(
    instrument_public_key: str, profile_hash: str, definition: SeriesDefinition
) -> str:
    """Hash the versioned economic definition, independent of row identity and grants."""
    return canonical_hash(
        dict(
            kind="series-definition",
            version=1,
            instrument_public_key=instrument_public_key,
            profile_hash=profile_hash,
            **definition_fields(definition),
        )
    )


def definition_fields(definition: SeriesDefinition) -> dict[str, Any]:
    """Select the semantic definition fields even when given a persisted Series."""
    return {field.name: getattr(definition, field.name) for field in fields(SeriesDefinition)}


def validate_labels(*labels: str) -> None:
    if any(not isinstance(label, str) or not label for label in labels):
        raise InvalidRegistryValueError("Expected nonempty registry labels")


def validate_instrument(instrument: Instrument) -> None:
    validate_labels(instrument.public_key)
    if re.fullmatch("[A-Z0-9][A-Z0-9-]*", instrument.public_key) is None:
        raise InvalidRegistryValueError("Expected an uppercase URL-safe public key")
    if type(instrument.display_scale) is not int or not 0 <= instrument.display_scale <= 12:
        raise InvalidRegistryValueError("Display scale must be an integer from 0 to 12")
    tick = instrument.tick_size
    if tick is not None and (not isinstance(tick, Decimal) or not tick.is_finite() or tick <= 0):
        raise InvalidRegistryValueError("Expected a positive finite Decimal tick size")


def volume_kind(capabilities: dict[str, object]) -> VolumeKind:
    volume = capabilities.get("volume")
    if volume not in ("none", "unreliable", "reliable"):
        raise InvalidRegistryValueError("Unknown volume kind")
    return volume


def validate_definition(definition: SeriesDefinition) -> None:
    validate_labels(definition.price_unit)
    capabilities = definition.capabilities
    version = capabilities.get("version") if isinstance(capabilities, dict) else None
    if type(version) is not int or version < 1:
        raise InvalidRegistryValueError("Expected a capabilities object with a positive version")
    intervals = capabilities.get("intervals")
    if not isinstance(intervals, list) or not intervals or any(item != "1D" for item in intervals):
        raise InvalidRegistryValueError("Capabilities must declare only the daily interval")
    volume_kind(capabilities)
