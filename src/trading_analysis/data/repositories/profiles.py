"""Connection-scoped persistence for immutable session profiles."""

from dataclasses import asdict
from sqlite3 import SQLITE_CONSTRAINT_PRIMARYKEY, SQLITE_CONSTRAINT_UNIQUE
from uuid import UUID

from sqlalchemy import Connection, select
from sqlalchemy.exc import IntegrityError

from trading_analysis.database.schema import session_profiles
from trading_analysis.domain.sessions import DuplicateProfileError, SessionProfile


def insert_profile(conn: Connection, profile: SessionProfile) -> None:
    """Insert one full profile within the caller's transaction."""
    try:
        conn.execute(session_profiles.insert(), asdict(profile))
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23505" or getattr(
            exc.orig, "sqlite_errorcode", None
        ) in (SQLITE_CONSTRAINT_PRIMARYKEY, SQLITE_CONSTRAINT_UNIQUE):
            raise DuplicateProfileError("Session profile is already registered") from None
        raise


def fetch_profile(conn: Connection, profile_id: UUID) -> SessionProfile | None:
    """Look up a profile by its opaque ID."""
    query = select(session_profiles).where(session_profiles.c.id == profile_id)
    row = conn.execute(query).mappings().one_or_none()
    return SessionProfile(**row) if row is not None else None


def find_profile(conn: Connection, name: str, version: str) -> SessionProfile | None:
    """Look up an exact named edition."""
    cols = session_profiles.c
    query = select(session_profiles).where(cols.name == name, cols.version == version)
    row = conn.execute(query).mappings().one_or_none()
    return SessionProfile(**row) if row is not None else None


def list_profiles(conn: Connection) -> list[tuple[str, str, str, UUID]]:
    """List profile names, editions, zones and IDs in edition order."""
    p = session_profiles.c
    query = select(p.name, p.version, p.zone, p.id).order_by(p.name, p.version)
    return [tuple(row) for row in conn.execute(query)]
