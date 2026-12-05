"""Engine construction for the supported storage backends."""

from typing import Any

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.exc import ArgumentError

from trading_analysis.core.errors import ConfigurationError


def create_engine_for_url(url: str) -> Engine:
    """Create a SQLite or psycopg engine with SQLite foreign keys enforced."""
    if not url.startswith(("sqlite:///", "postgresql+psycopg://")):
        raise ConfigurationError("Unsupported database URL scheme")
    sqlite = url.startswith("sqlite:///")
    try:
        # Modern sqlite3 transaction control also covers DDL.
        engine = create_engine(url, connect_args={"autocommit": False} if sqlite else {})
    except (ArgumentError, ValueError):
        raise ConfigurationError("Invalid database URL") from None

    @event.listens_for(engine, "connect")
    def _configure_connection(connection: Any, _record: object) -> None:
        # SQLite ignores the PRAGMA in a transaction. PostgreSQL decodes timestamps in session time.
        autocommit = connection.autocommit
        connection.autocommit = True
        try:
            statement = "PRAGMA foreign_keys=ON" if sqlite else "SET TIME ZONE 'UTC'"
            connection.execute(statement).close()
        finally:
            connection.autocommit = autocommit

    return engine
