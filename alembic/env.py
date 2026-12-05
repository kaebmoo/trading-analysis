"""Run explicit Alembic revisions using the configured connection URL."""

from alembic import context
from trading_analysis.core.errors import ConfigurationError
from trading_analysis.database.engine import create_engine_for_url

target_metadata = None

url = context.config.get_main_option("sqlalchemy.url")
if context.is_offline_mode() or url is None:
    raise ConfigurationError("Migrations require an online database URL")

engine = create_engine_for_url(url)
try:
    with engine.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            transactional_ddl=True,
            transaction_per_migration=True,
            render_as_batch=False,
        )
        context.run_migrations()
finally:
    engine.dispose()
