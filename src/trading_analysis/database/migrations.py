"""Programmatic Alembic entry points for the source checkout."""

from pathlib import Path

from alembic.config import Config
from alembic.migration import MigrationContext

from alembic import command
from trading_analysis.database.engine import create_engine_for_url


def _config(url: str, *, script_location: Path | None = None) -> Config:
    config = Config()
    # ponytail: Migrations are located from the source checkout. Wheel packaging is Phase 9 work.
    directory = script_location or Path(__file__).resolve().parents[3] / "alembic"
    config.set_main_option("script_location", str(directory).replace("%", "%%"))
    config.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    return config


def upgrade(url: str, revision: str = "head", *, script_location: Path | None = None) -> None:
    """Apply revisions up to the requested revision."""
    command.upgrade(_config(url, script_location=script_location), revision)


def downgrade(url: str, revision: str, *, script_location: Path | None = None) -> None:
    """Revert revisions down to the requested revision."""
    command.downgrade(_config(url, script_location=script_location), revision)


def current_revision(url: str) -> str | None:
    """Read the current revision without creating the version table."""
    engine = create_engine_for_url(url)
    try:
        with engine.connect() as connection:
            return MigrationContext.configure(connection).get_current_revision()
    finally:
        engine.dispose()
