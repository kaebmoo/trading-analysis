"""TC-005b profile persistence and registry compatibility on both engines."""

from collections.abc import Iterator
from dataclasses import asdict
from datetime import date, datetime
from uuid import UUID

import pytest
import sqlalchemy as sa

from tests.unit.test_sessions import DEFINITION, PROFILE_HASH
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.schema import session_profiles
from trading_analysis.domain import sessions as domain
from trading_analysis.domain.registry import series_definition_hash
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService

from .conftest import row_count
from .test_registry_resolver import FEED, SPOT

PROFILE_ID = UUID(int=415)
AVAILABLE_AT = datetime.fromisoformat("2026-12-06T08:00:00.123456Z")
PROFILE_ARGS = (*DEFINITION[:3], *DEFINITION[4:])


@pytest.fixture
def engine(migrated_url: str) -> Iterator[sa.Engine]:
    engine = create_engine_for_url(migrated_url)
    try:
        yield engine
    finally:
        engine.dispose()


def test_tc_005b_registration_and_resolution(engine: sa.Engine) -> None:
    service = ProfileService(engine, clock=lambda: AVAILABLE_AT, id_factory=lambda: PROFILE_ID)
    profile = service.register_profile(*PROFILE_ARGS)
    expected = domain.SessionProfile(PROFILE_ID, *DEFINITION, AVAILABLE_AT, PROFILE_HASH)
    with engine.connect() as conn:
        assert dict(conn.execute(sa.select(session_profiles)).mappings().one()) == asdict(expected)
    assert profile == service.get_profile(PROFILE_ID) == service.find_profile("synthetic", "1")
    assert profile == expected
    for day, start, end in [("2024-03-08", "14:00", "22:00"), ("2024-03-11", "13:00", "17:00")]:
        result = service.resolve(PROFILE_ID, date.fromisoformat(day))
        assert result.start == datetime.fromisoformat(f"{day}T{start}:00Z")
        assert result.end == datetime.fromisoformat(f"{day}T{end}:00Z")
    unknown = UUID(int=416)
    label = date(2024, 3, 8)
    assert service.resolve(unknown, label) == domain.SessionResolution("NO_PROFILE", label)
    assert not service.resolve(unknown, label).certifiable
    assert service.find_profile("synthetic", "missing") is None
    with pytest.raises(domain.UnknownProfileError) as error:
        service.get_profile(unknown)
    assert (error.value.code, error.value.exit_code) == ("UNKNOWN_PROFILE", 2)

    second = ProfileService(engine, clock=lambda: AVAILABLE_AT, id_factory=lambda: unknown)
    with pytest.raises(domain.DuplicateProfileError) as duplicate:
        second.register_profile(*PROFILE_ARGS)
    assert (duplicate.value.code, duplicate.value.exit_code) == ("DUPLICATE_PROFILE", 2)
    with pytest.raises(domain.DuplicateProfileError):
        service.register_profile("synthetic", "2", *PROFILE_ARGS[2:])
    assert row_count(engine, session_profiles) == 1
    assert service.get_profile(PROFILE_ID) == expected

    registry = RegistryService(engine)
    instrument = registry.register_instrument(**SPOT)
    series = registry.register_series(instrument.public_key, PROFILE_ID, FEED, "synthetic")
    assert series.profile_id == PROFILE_ID
    assert series.definition_hash == series_definition_hash(
        instrument.public_key, profile.profile_hash, FEED
    )


def test_tc_005b_tampered_profile_hash(engine: sa.Engine) -> None:
    service = ProfileService(engine, clock=lambda: AVAILABLE_AT)
    profile = service.register_profile(*PROFILE_ARGS)
    with engine.begin() as conn:
        conn.execute(
            sa.text("UPDATE session_profiles SET profile_hash = :digest"), {"digest": "0" * 64}
        )
    with pytest.raises(domain.InvalidProfileError):
        service.get_profile(profile.id)
    with pytest.raises(domain.InvalidProfileError):
        service.find_profile(profile.name, profile.version)
    with pytest.raises(domain.InvalidProfileError):
        service.resolve(profile.id, date(2024, 3, 8))
