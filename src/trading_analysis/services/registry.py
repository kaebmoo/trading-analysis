"""Register instruments and resolve exact series identities."""

import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import Connection, Engine

from trading_analysis.core.canonical import CanonicalValueError, canonical_json
from trading_analysis.data.repositories import registry
from trading_analysis.database.types import StorageDomainError
from trading_analysis.domain import registry as domain


def _instrument(conn: Connection, key: str, *, match_symbol: bool = False) -> domain.Instrument:
    try:
        matches = registry.find_instruments(
            conn, public_key=key, symbol=key if match_symbol else None
        )
    except StorageDomainError:
        matches = []
    if not matches:
        raise domain.UnknownSymbolError("No instrument matches the requested identifier")
    if len(matches) > 1:
        raise domain.AmbiguousSeriesError("Identifier matches multiple instruments")
    return matches[0]


def _profile(conn: Connection, profile_id: UUID) -> domain.ProfileIdentity:
    profile = registry.fetch_profile(conn, profile_id)
    if profile is None:
        raise domain.InvalidRegistryValueError("Session profile does not exist")
    return profile


class RegistryService:
    """Perform each registry operation within a transaction on the injected engine."""

    def __init__(self, engine: Engine, *, id_factory: Callable[[], UUID] = uuid4) -> None:
        self._engine = engine
        self._id_factory = id_factory

    @contextmanager
    def _transaction(self) -> Iterator[Connection]:
        try:
            with self._engine.begin() as conn:
                yield conn
        except (CanonicalValueError, StorageDomainError) as exc:
            raise domain.InvalidRegistryValueError(str(exc)) from None

    def register_instrument(
        self,
        *,
        public_key: str,
        symbol: str,
        asset_class: str,
        venue: str,
        base: str,
        quote: str,
        price_unit: str,
        display_scale: int,
        tick_size: Decimal | None = None,
    ) -> domain.Instrument:
        labels = (public_key, symbol, asset_class, venue, base, quote, price_unit)
        with self._transaction() as conn:
            new_id = self._id_factory()
            instrument = domain.Instrument(new_id, *labels, tick_size, display_scale, False)
            domain.validate_instrument(instrument)
            registry.insert_instrument(conn, instrument)
        return instrument

    def set_instrument_enabled(self, public_key: str, enabled: bool) -> None:
        with self._transaction() as conn:
            if not registry.set_instrument_enabled(conn, public_key, enabled):
                raise domain.UnknownSymbolError("No instrument matches the requested public key")

    def register_series(
        self,
        instrument_public_key: str,
        profile_id: UUID,
        definition: domain.SeriesDefinition,
        rights_profile: str,
    ) -> domain.Series:
        with self._transaction() as conn:
            instrument = _instrument(conn, instrument_public_key)
            domain.validate_definition(definition)
            domain.validate_labels(rights_profile)
            if definition.price_unit != instrument.price_unit:
                raise domain.UnitMismatchError(
                    "Series price unit differs from instrument price unit"
                )
            profile = _profile(conn, profile_id)
            values = domain.definition_fields(definition)
            values["capabilities"] = json.loads(canonical_json(definition.capabilities))
            digest = domain.series_definition_hash(
                instrument.public_key, profile.profile_hash, domain.SeriesDefinition(**values)
            )
            value = domain.Series(
                **values,
                id=self._id_factory(),
                instrument_id=instrument.id,
                profile_id=profile.id,
                rights_profile=rights_profile,
                definition_hash=digest,
                generation=0,
            )
            registry.insert_series(conn, value)
        return value

    def resolve_series(
        self,
        symbol: str,
        *,
        provider: str | None = None,
        quote_basis: str | None = None,
        series_id: UUID | None = None,
        expected_price_unit: str | None = None,
    ) -> domain.SeriesMetadata:
        with self._transaction() as conn:
            instrument = _instrument(conn, symbol, match_symbol=True)
            if not instrument.enabled:
                raise domain.InactiveInstrumentError("The requested instrument is disabled")
            try:
                candidates = registry.list_series(
                    conn,
                    instrument.id,
                    provider=provider,
                    quote_basis=quote_basis,
                    series_id=series_id,
                )
            except StorageDomainError:
                candidates = []
            if not candidates:
                raise domain.SeriesNotFoundError(
                    "No series matches the requested instrument and filters"
                )
            if len(candidates) > 1:
                raise domain.AmbiguousSeriesError(
                    "Multiple series match the instrument and filters"
                )
            value = candidates[0]
            if expected_price_unit is not None and expected_price_unit != value.price_unit:
                raise domain.UnitMismatchError("Series price unit differs from expected price unit")
            profile = _profile(conn, value.profile_id)
            feed = domain.definition_fields(value)
            feed["source"] = feed.pop("provider")
            labels = ("public_key", "symbol", "asset_class", "venue", "base", "quote")
            # Rights enforcement for market data starts in P01-T02.1.
            return domain.SeriesMetadata(
                **feed,
                **{label: getattr(instrument, label) for label in labels},
                instrument_id=instrument.id,
                series_id=value.id,
                volume_kind=domain.volume_kind(value.capabilities),
                rights_profile=value.rights_profile,
                generation=value.generation,
                profile_id=profile.id,
                profile_name=profile.name,
                profile_version=profile.version,
                profile_verification=profile.verification,
                profile_hash=profile.profile_hash,
            )

    def list_instruments(self) -> list[tuple[str, str, bool, UUID]]:
        """List registered instruments, including disabled ones."""
        with self._engine.connect() as conn:
            return registry.list_instruments(conn)

    def list_series(self) -> list[registry.SeriesListing]:
        """List registered series with their instrument keys and named editions."""
        with self._engine.connect() as conn:
            return registry.list_registered_series(conn)
