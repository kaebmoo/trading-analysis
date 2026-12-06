"""Register, verify and resolve stored session profiles."""

import json
from collections.abc import Callable
from dataclasses import replace
from datetime import date
from uuid import UUID, uuid4

from sqlalchemy import Engine

from trading_analysis.core.canonical import CanonicalValueError, canonical_json
from trading_analysis.core.clock import Clock
from trading_analysis.data.repositories import profiles
from trading_analysis.database.types import StorageDomainError
from trading_analysis.domain import sessions as domain


def _verified(profile: domain.SessionProfile | None) -> domain.SessionProfile | None:
    if profile is None:
        return None
    try:
        digest = domain.profile_hash_for(profile)
    except CanonicalValueError:
        raise domain.InvalidProfileError("Stored session profile cannot be hashed") from None
    if digest != profile.profile_hash:
        raise domain.InvalidProfileError(
            "Stored session profile hash does not match its definition"
        )
    return profile


class ProfileService:
    """Persist immutable profiles and verify their identities on every lookup."""

    def __init__(
        self, engine: Engine, *, clock: Clock, id_factory: Callable[[], UUID] = uuid4
    ) -> None:
        self._engine = engine
        self._clock = clock
        self._id_factory = id_factory

    def register_profile(
        self,
        name: str,
        version: str,
        zone: str,
        rules: dict[str, object],
        grace_seconds: int,
        verification: str,
    ) -> domain.SessionProfile:
        """Validate, hash and insert one named profile edition."""
        domain.validate_profile(zone, rules, grace_seconds, verification)
        try:
            profile = domain.SessionProfile(
                self._id_factory(),
                name,
                version,
                zone,
                domain.TZDATA_VERSION,
                json.loads(canonical_json(rules)),
                grace_seconds,
                verification,
                self._clock(),
                "",
            )
            profile = replace(profile, profile_hash=domain.profile_hash_for(profile))
            with self._engine.begin() as conn:
                profiles.insert_profile(conn, profile)
        except (CanonicalValueError, StorageDomainError) as exc:
            raise domain.InvalidProfileError(str(exc)) from None
        return profile

    def _get(self, profile_id: UUID) -> domain.SessionProfile | None:
        with self._engine.connect() as conn:
            return _verified(profiles.fetch_profile(conn, profile_id))

    def get_profile(self, profile_id: UUID) -> domain.SessionProfile:
        """Return a verified stored row or raise UnknownProfileError."""
        profile = self._get(profile_id)
        if profile is None:
            raise domain.UnknownProfileError("No session profile matches the requested ID")
        return profile

    def find_profile(self, name: str, version: str) -> domain.SessionProfile | None:
        """Return the verified named edition if registered."""
        with self._engine.connect() as conn:
            return _verified(profiles.find_profile(conn, name, version))

    def resolve(self, profile_id: UUID, label: date) -> domain.SessionResolution:
        """Resolve a label with the stored edition, including absent profiles."""
        return domain.resolve_session(self._get(profile_id), label)

    def list_profiles(self) -> list[tuple[str, str, str, UUID]]:
        """List the public identity and zone of each named edition."""
        with self._engine.connect() as conn:
            return profiles.list_profiles(conn)
