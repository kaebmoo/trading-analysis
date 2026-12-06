"""Connection-scoped queries for the registry tables."""

from dataclasses import asdict
from sqlite3 import SQLITE_CONSTRAINT_PRIMARYKEY, SQLITE_CONSTRAINT_UNIQUE
from uuid import UUID

from sqlalchemy import Connection, Table, false, or_, select
from sqlalchemy.exc import IntegrityError

from trading_analysis.database.schema import instruments, series, session_profiles
from trading_analysis.domain.registry import (
    DuplicateRegistrationError,
    Instrument,
    ProfileIdentity,
    Series,
)


def _insert(conn: Connection, table: Table, row: Instrument | Series) -> None:
    try:
        conn.execute(table.insert(), asdict(row))
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23505" or getattr(
            exc.orig, "sqlite_errorcode", None
        ) in (SQLITE_CONSTRAINT_PRIMARYKEY, SQLITE_CONSTRAINT_UNIQUE):
            raise DuplicateRegistrationError("Registry identity is already registered") from None
        raise


def insert_instrument(conn: Connection, instrument: Instrument) -> None:
    _insert(conn, instruments, instrument)


def insert_series(conn: Connection, value: Series) -> None:
    _insert(conn, series, value)


def set_instrument_enabled(conn: Connection, public_key: str, enabled: bool) -> bool:
    result = conn.execute(
        instruments.update().where(instruments.c.public_key == public_key).values(enabled=enabled)
    )
    return result.rowcount == 1


def find_instruments(
    conn: Connection, *, public_key: str | None = None, symbol: str | None = None
) -> list[Instrument]:
    matches = or_(
        instruments.c.public_key == public_key if public_key is not None else false(),
        instruments.c.symbol == symbol if symbol is not None else false(),
    )
    return [
        Instrument(**row) for row in conn.execute(select(instruments).where(matches)).mappings()
    ]


def fetch_series(conn: Connection, series_id: UUID) -> Series | None:
    row = conn.execute(select(series).where(series.c.id == series_id)).mappings().one_or_none()
    return Series(**row) if row is not None else None


def list_series(
    conn: Connection,
    instrument_id: UUID,
    *,
    provider: str | None = None,
    quote_basis: str | None = None,
    series_id: UUID | None = None,
) -> list[Series]:
    query = select(series).where(series.c.instrument_id == instrument_id)
    for field, value in (("provider", provider), ("quote_basis", quote_basis), ("id", series_id)):
        if value is not None:
            query = query.where(series.c[field] == value)
    return [Series(**row) for row in conn.execute(query).mappings()]


def fetch_profile(conn: Connection, profile_id: UUID) -> ProfileIdentity | None:
    cols = session_profiles.c
    query = select(cols.id, cols.name, cols.version, cols.verification, cols.profile_hash)
    row = conn.execute(query.where(cols.id == profile_id)).mappings().one_or_none()
    return ProfileIdentity(**row) if row is not None else None


def list_instruments(conn: Connection) -> list[tuple[str, str, bool, UUID]]:
    """List instrument keys, symbols, enabled flags and IDs in key order."""
    i = instruments.c
    query = select(i.public_key, i.symbol, i.enabled, i.id).order_by(i.public_key)
    return [tuple(row) for row in conn.execute(query)]


type SeriesListing = tuple[UUID, str, str, str, str, str, str, int]


def list_registered_series(conn: Connection) -> list[SeriesListing]:
    """List series metadata with the public instrument and profile identities."""
    s, i, p = series.c, instruments.c, session_profiles.c
    query = (
        select(
            s.id,
            i.public_key,
            s.provider,
            s.quote_basis,
            p.name,
            p.version,
            s.rights_profile,
            s.generation,
        )
        .select_from(series.join(instruments).join(session_profiles))
        .order_by(i.public_key, s.provider, s.quote_basis, p.name, p.version, s.id)
    )
    return [tuple(row) for row in conn.execute(query)]
