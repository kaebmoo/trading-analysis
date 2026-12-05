"""Upgrade the configured database and report the revision change."""

from dataclasses import dataclass

from sqlalchemy.exc import InterfaceError, OperationalError

from trading_analysis.core.errors import UnavailableError
from trading_analysis.core.settings import Settings
from trading_analysis.database import migrations
from trading_analysis.database.engine import create_engine_for_url


@dataclass(frozen=True)
class MigrationOutcome:
    """Database revisions before and after migration."""

    previous_revision: str | None
    current_revision: str
    changed: bool


def migrate_database(settings: Settings) -> MigrationOutcome:
    """Upgrade to head using the configured database."""
    url = settings.database_url
    try:
        previous = migrations.current_revision(url)
        migrations.upgrade(url)
        current = migrations.current_revision(url)
    except (OperationalError, InterfaceError) as error:
        if error.statement is not None:
            raise
        # Transaction failures can also lack a SQL statement. Check connectivity directly.
        engine = create_engine_for_url(url)
        try:
            connection = engine.connect()
        except (OperationalError, InterfaceError):
            raise UnavailableError("Could not connect to the configured database") from None
        else:
            connection.close()
        finally:
            engine.dispose()
        raise
    if current is None:
        raise RuntimeError("Migration completed without a database revision")
    return MigrationOutcome(previous, current, previous != current)
