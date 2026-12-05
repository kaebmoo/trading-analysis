"""TC-006b rollback rehearsal using a temporary Alembic revision."""

import hashlib
import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from shutil import copy2
from uuid import UUID

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext

from tests.integration.conftest import insert_registry, row_count
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.migrations import current_revision, downgrade, upgrade
from trading_analysis.database.schema import instruments, metadata

ABORT_REVISION = """
from uuid import UUID

import sqlalchemy as sa
from alembic import op
from trading_analysis.database.schema import instruments

revision = "0002_abort"
down_revision = "0001"


def upgrade() -> None:
    probe = op.create_table("partial_probe", sa.Column("id", sa.Integer, primary_key=True))
    conn = op.get_bind()
    conn.execute(probe.insert().values(id=1))
    conn.execute(instruments.insert().values(
        id=UUID(int=0), public_key="SYNTH-ABORT", symbol="SYNTH-ABORT", asset_class="synthetic",
        venue="synthetic", base="SYNTH", quote="USD", price_unit="USD", tick_size=None,
        display_scale=2, enabled=True,
    ))
    raise RuntimeError("injected migration failure")
"""


def _storage_text(value: object) -> str:
    if isinstance(value, datetime):
        return value.isoformat(timespec="microseconds").replace("+00:00", "Z")
    if isinstance(value, Decimal | UUID):
        return str(value)
    raise TypeError("Unexpected value in the registry dump")


def _content_digest(engine: sa.Engine) -> str:
    with engine.connect() as conn:
        names = sorted(sa.inspect(conn).get_table_names())
        rows = {}
        for name in names:
            if name == "alembic_version":
                continue
            table = metadata.tables[name]
            statement = sa.select(table).order_by(*table.primary_key.columns)
            rows[name] = [dict(row) for row in conn.execute(statement).mappings()]
        revision = MigrationContext.configure(conn).get_current_revision()
    dump = json.dumps(
        {"tables": names, "rows": rows, "revision": revision},
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        default=_storage_text,
    )
    return hashlib.sha256(dump.encode("utf-8")).hexdigest()


def test_tc_006b_aborted_migration_rolls_back(
    database_url: str, tmp_path: Path, registry_rows: dict[sa.Table, dict[str, object]]
) -> None:
    source = Path(__file__).resolve().parents[2] / "alembic"
    scripts = tmp_path / "alembic"
    (scripts / "versions").mkdir(parents=True)
    for path in ("env.py", "script.py.mako", "versions/0001_registry.py"):
        copy2(source / path, scripts / path)
    (scripts / "versions/0002_abort.py").write_text(ABORT_REVISION, encoding="utf-8")

    upgrade(database_url, "0001", script_location=scripts)
    assert current_revision(database_url) == "0001"
    engine = create_engine_for_url(database_url)
    try:
        registry_rows[instruments]["tick_size"] = Decimal("0.01")
        insert_registry(engine, registry_rows)
        original_digest = _content_digest(engine)
        original_instruments = row_count(engine, instruments)
        assert original_instruments == 1

        # Alembic uses transactional DDL and one transaction per migration on both engines.
        # SQLite keeps DDL in that transaction through sqlite3's autocommit=False setting.
        with pytest.raises(RuntimeError, match="^injected migration failure$"):
            upgrade(database_url, "head", script_location=scripts)

        assert current_revision(database_url) == "0001"
        assert not sa.inspect(engine).has_table("partial_probe")
        assert row_count(engine, instruments) == original_instruments
        assert _content_digest(engine) == original_digest

        downgrade(database_url, "base", script_location=scripts)
        assert current_revision(database_url) is None
        assert set(sa.inspect(engine).get_table_names()) <= {"alembic_version"}
        upgrade(database_url, "0001")
        assert current_revision(database_url) == "0001"
        assert set(sa.inspect(engine).get_table_names()) == {*metadata.tables, "alembic_version"}
    finally:
        engine.dispose()
