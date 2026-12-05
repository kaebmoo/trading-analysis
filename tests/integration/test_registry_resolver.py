"""TC-005a registry acceptance against the migrated schema on both engines."""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from decimal import Decimal
from typing import Any
from uuid import UUID

import pytest
from sqlalchemy import Engine, Table

from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.schema import instruments, series, session_profiles
from trading_analysis.domain import registry as domain
from trading_analysis.services.registry import RegistryService

from .conftest import insert_registry, row_count

type Registry = tuple[RegistryService, Engine, UUID]

SPOT: dict[str, Any] = {
    "public_key": "XAU-USD",
    "symbol": "XAU/USD",
    "asset_class": "spot",
    "venue": "OTC",
    "base": "XAU",
    "quote": "USD",
    "price_unit": "USD/ozt",
    "tick_size": Decimal("0.01"),
    "display_scale": 2,
}
CAPABILITIES: dict[str, object] = {"version": 1, "intervals": ["1D"], "volume": "none"}
FEED = domain.SeriesDefinition(
    "synthetic-a", "GOLD", "midpoint", "raw", "USD/ozt", None, CAPABILITIES
)


@pytest.fixture
def registry(
    migrated_url: str, registry_rows: dict[Table, dict[str, object]]
) -> Iterator[Registry]:
    engine = create_engine_for_url(migrated_url)
    try:
        profile = registry_rows[session_profiles]
        insert_registry(engine, {session_profiles: profile})
        profile_id = profile["id"]
        assert isinstance(profile_id, UUID)
        yield RegistryService(engine), engine, profile_id
    finally:
        engine.dispose()


@contextmanager
def _raises(error: type[domain.RegistryError], code: str) -> Iterator[None]:
    with pytest.raises(error) as exc:
        yield
    assert exc.value.exit_code == 2 and exc.value.code == code


def _future(service: RegistryService, profile_id: UUID) -> domain.Series:
    future = SPOT | {"public_key": "GC-F", "symbol": "GC=F", "asset_class": "future"}
    service.register_instrument(**future)
    service.set_instrument_enabled("GC-F", True)
    feed = replace(FEED, provider="synthetic-fut", provider_symbol="GOLD-FUT")
    return service.register_series("GC-F", profile_id, feed, "synthetic")


def test_tc_005a_resolves_two_spot_feeds_and_preserves_identity(registry: Registry) -> None:
    service, _, profile_id = registry
    fut = _future(service, profile_id)
    with _raises(domain.UnknownSymbolError, "UNKNOWN_SYMBOL"):
        service.resolve_series("XAU/USD")
    instrument = service.register_instrument(**SPOT)
    spot_a = service.register_series("XAU-USD", profile_id, FEED, "synthetic")
    feed_b = replace(FEED, provider="synthetic-b", quote_basis="bid")
    spot_b = service.register_series("XAU-USD", profile_id, feed_b, "synthetic")
    assert spot_a.id != spot_b.id and spot_a.definition_hash != spot_b.definition_hash
    assert instrument.enabled is False
    with _raises(domain.InactiveInstrumentError, "INACTIVE_INSTRUMENT"):
        service.resolve_series("XAU/USD")
    service.set_instrument_enabled("XAU-USD", True)
    for symbol in ("XAU/USD", "XAU-USD"):
        with _raises(domain.AmbiguousSeriesError, "AMBIGUOUS_SERIES"):
            service.resolve_series(symbol)
    metadata = service.resolve_series("XAU/USD", provider="synthetic-a")
    assert (metadata.instrument_id, metadata.series_id) == (instrument.id, spot_a.id)
    assert (metadata.symbol, metadata.source, metadata.volume_kind) == (
        "XAU/USD",
        "synthetic-a",
        "none",
    )
    assert metadata.capabilities == {"version": 1, "intervals": ["1D"], "volume": "none"}
    assert (metadata.profile_id, metadata.profile_name, metadata.profile_version) == (
        profile_id,
        "SYNTH-calendar",
        "1",
    )
    assert (metadata.profile_verification, metadata.profile_hash) == ("SYNTHETIC", "a" * 64)
    assert service.resolve_series("XAU/USD", quote_basis="bid").series_id == spot_b.id
    assert service.resolve_series("XAU-USD", series_id=spot_b.id).series_id == spot_b.id
    for filters in (
        {"provider": "synthetic-fut"},
        {"series_id": fut.id},
        {"provider": "synthetic-a", "series_id": spot_b.id},
    ):
        with _raises(domain.SeriesNotFoundError, "SERIES_NOT_FOUND"):
            service.resolve_series("XAU/USD", **filters)
    with _raises(domain.UnitMismatchError, "UNIT_MISMATCH"):
        service.resolve_series("XAU/USD", provider="synthetic-a", expected_price_unit="USD/g")
    service.set_instrument_enabled("XAU-USD", False)
    with _raises(domain.InactiveInstrumentError, "INACTIVE_INSTRUMENT"):
        service.resolve_series("XAU/USD")
    assert service.resolve_series("GC=F").series_id == fut.id


@pytest.mark.parametrize("symbol", ["UNKNOWN", "xau/usd", " XAU/USD "])
def test_tc_005a_unknown_exact_symbol(registry: Registry, symbol: str) -> None:
    service, _, _ = registry
    service.register_instrument(**SPOT)
    with _raises(domain.UnknownSymbolError, "UNKNOWN_SYMBOL"):
        service.resolve_series(symbol)


def test_tc_005a_duplicate_registration_writes_nothing(registry: Registry) -> None:
    service, engine, profile_id = registry
    service.register_instrument(**SPOT)
    service.register_series("XAU-USD", profile_id, FEED, "synthetic")
    with _raises(domain.DuplicateRegistrationError, "DUPLICATE_REGISTRATION"):
        service.register_series("XAU-USD", profile_id, FEED, "different-grant")
    assert row_count(engine, series) == 1
    with _raises(domain.UnitMismatchError, "UNIT_MISMATCH"):
        wrong_unit = replace(FEED, price_unit="USD/g")
        service.register_series("XAU-USD", profile_id, wrong_unit, "synthetic")
    assert row_count(engine, series) == 1


@pytest.mark.parametrize(
    "overrides",
    [
        {"public_key": "xau-usd"},
        {"display_scale": 13},
        {"tick_size": Decimal(0)},
        {"symbol": ""},
    ],
)
def test_tc_005a_invalid_instrument(registry: Registry, overrides: dict[str, Any]) -> None:
    service, engine, _ = registry
    with _raises(domain.InvalidRegistryValueError, "INVALID_REGISTRY_VALUE"):
        service.register_instrument(**(SPOT | overrides))
    assert row_count(engine, instruments) == 0


@pytest.mark.parametrize(
    "overrides",
    [
        {"intervals": []},
        {"intervals": ["1D", "4H"]},
        {"volume": "unknown"},
        {"version": True},
    ],
)
def test_tc_005a_invalid_capabilities(registry: Registry, overrides: dict[str, object]) -> None:
    service, engine, profile_id = registry
    service.register_instrument(**SPOT)
    feed = replace(FEED, capabilities=FEED.capabilities | overrides)
    with _raises(domain.InvalidRegistryValueError, "INVALID_REGISTRY_VALUE"):
        service.register_series("XAU-USD", profile_id, feed, "synthetic")
    assert row_count(engine, series) == 0
