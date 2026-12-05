"""TC-006a dictionary, metadata and migration agreement."""

import pytest
import sqlalchemy as sa

from tests.integration import expected_schema as c3
from tests.integration.conftest import checked_postgres_url, insert_registry
from trading_analysis.core.errors import ConfigurationError
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.migrations import current_revision, downgrade, upgrade
from trading_analysis.database.schema import metadata

_COLUMNS = c3.COLUMNS | c3.MARKET_COLUMNS


def _columns(db: sa.Inspector, table: sa.Table) -> None:
    expected = dict(pair.partition(":")[::2] for pair in _COLUMNS[table.name].split())
    actual = db.get_columns(table.name)
    assert list(expected) == list(table.c.keys()) == [col["name"] for col in actual]
    dialect = db.bind.dialect
    for col, reflected in zip(table.c, actual, strict=True):
        logical = type(col.type).__name__.removesuffix("Type")
        assert expected[col.name] == logical + ("?" if col.nullable else "")
        assert col.nullable == reflected["nullable"]
        assert col.default is None and col.server_default is None and reflected["default"] is None
        physical = c3.PHYSICAL_TYPES[logical][dialect.name == "postgresql"]
        assert col.type.compile(dialect=dialect) == physical
        assert reflected["type"].compile(dialect=dialect) == physical


def _keys(db: sa.Inspector, table: sa.Table) -> None:
    name = table.name
    pk = db.get_pk_constraint(name)
    assert pk["name"] == table.primary_key.name == f"pk_{name}"
    assert pk["constrained_columns"] == list(table.primary_key.columns.keys()) == c3.PRIMARY_KEY
    groups = [c3.UNIQUES[name]] if name in c3.UNIQUES else c3.MARKET_UNIQUES[name]
    expected_uniques = {f"uq_{name}_{'_'.join(group)}": group for group in groups}
    actual = db.get_unique_constraints(name)
    assert {u["name"]: u["column_names"] for u in actual} == expected_uniques
    uniques = [u for u in table.constraints if isinstance(u, sa.UniqueConstraint)]
    assert {u.name: u.columns.keys() for u in uniques} == expected_uniques
    fks = c3.FOREIGN_KEYS if name == "series" else c3.MARKET_FOREIGN_KEYS.get(name, {})
    expected = {f"fk_{name}_{col}_{parent}": (col, parent) for col, parent in fks.items()}
    reflected = db.get_foreign_keys(name)
    assert {fk.name for fk in table.foreign_key_constraints} == expected.keys()
    assert {fk["name"] for fk in reflected} == expected.keys()
    for constraint in table.foreign_key_constraints:
        col, parent = expected[str(constraint.name)]
        [element] = constraint.elements
        assert (element.parent.name, element.target_fullname) == (col, f"{parent}.id")
        assert constraint.onupdate == constraint.ondelete == "RESTRICT"
    for fk in reflected:
        col, parent = expected[str(fk["name"])]
        assert fk["constrained_columns"] == [col]
        assert fk["referred_columns"] == ["id"] and fk["referred_table"] == parent
        assert fk["referred_schema"] is None
        assert fk["options"]["onupdate"] == fk["options"]["ondelete"] == "RESTRICT"
    indexes = c3.INDEXES if name == "series" else c3.MARKET_INDEXES.get(name, {})
    assert all(not idx.unique for idx in table.indexes)
    assert {idx.name: list(idx.columns.keys()) for idx in table.indexes} == indexes
    backing = expected_uniques if db.bind.dialect.name == "postgresql" else {}
    assert {idx["name"]: idx["column_names"] for idx in db.get_indexes(name)} == indexes | backing
    assert {idx["name"] for idx in db.get_indexes(name) if idx["unique"]} == backing.keys()


def _checks(db: sa.Inspector, name: str) -> None:
    dialect_checks = (
        c3.POSTGRES_CHECKS if db.bind.dialect.name == "postgresql" else c3.SQLITE_CHECKS
    )
    suffixes = c3.CHECKS[name].split() + dialect_checks.get(name, "").split()
    reflected = db.get_check_constraints(name)
    assert sorted(str(ck["name"]) for ck in reflected) == sorted(f"ck_{name}_{s}" for s in suffixes)


def _market_schema(db: sa.Inspector) -> None:
    names = set(db.get_table_names())
    assert "aggregate_inputs" not in names
    assert names == {*_COLUMNS, "alembic_version"}
    assert len(names - {"alembic_version"}) == 7
    for name in _COLUMNS:
        _columns(db, metadata.tables[name])
        _keys(db, metadata.tables[name])
        _checks(db, name)


def _registry_contents(engine: sa.Engine) -> dict[str, list[dict[str, object]]]:
    with engine.connect() as conn:
        return {
            name: [
                dict(row)
                for row in conn.execute(
                    sa.select(metadata.tables[name]).order_by(metadata.tables[name].c.id)
                ).mappings()
            ]
            for name in c3.COLUMNS
        }


def test_tc_006a_registry_migration(database_url: str) -> None:
    """Check the initial schema, downgrade to base and repeat."""
    engine = create_engine_for_url(database_url)
    try:
        for _ in range(2):
            assert current_revision(database_url) is None
            upgrade(database_url, "0001")
            assert current_revision(database_url) == "0001"
            db = sa.inspect(engine)
            assert set(db.get_table_names()) == {*c3.COLUMNS, "alembic_version"}
            registry_tables = set(metadata.tables) - c3.MARKET_COLUMNS.keys()
            assert registry_tables == c3.COLUMNS.keys()
            for name in registry_tables:
                table = metadata.tables[name]
                _columns(db, table)
                _keys(db, table)
                _checks(db, table.name)
            downgrade(database_url, "base")
            assert set(sa.inspect(engine).get_table_names()) <= {"alembic_version"}
    finally:
        engine.dispose()


def test_tc_006a_market_input_fresh(database_url: str) -> None:
    """Reflect all seven tables after a fresh migration to head."""
    assert current_revision(database_url) is None
    upgrade(database_url)
    assert current_revision(database_url) == "0002"
    engine = create_engine_for_url(database_url)
    try:
        _market_schema(sa.inspect(engine))
    finally:
        engine.dispose()


def test_tc_006a_market_input_upgrade(
    database_url: str, registry_rows: dict[sa.Table, dict[str, object]]
) -> None:
    """Upgrade a populated registry and compare the schema and original rows."""
    upgrade(database_url, "0001")
    assert current_revision(database_url) == "0001"
    engine = create_engine_for_url(database_url)
    try:
        insert_registry(engine, registry_rows)
        before = _registry_contents(engine)
        assert before == {table.name: [row] for table, row in registry_rows.items()}
        upgrade(database_url)
        assert current_revision(database_url) == "0002"
        _market_schema(sa.inspect(engine))
        assert _registry_contents(engine) == before
    finally:
        engine.dispose()


def test_tc_006a_market_input_metadata(migrated_url: str) -> None:
    """Compare every migrated table to its Core definition and the C3 contract."""
    engine = create_engine_for_url(migrated_url)
    try:
        db = sa.inspect(engine)
        assert set(db.get_table_names()) - {"alembic_version"} == set(metadata.tables)
        assert set(metadata.tables) == _COLUMNS.keys()
        for table in metadata.tables.values():
            _columns(db, table)
            _keys(db, table)
    finally:
        engine.dispose()


def test_tc_006a_market_input_downgrade(
    migrated_url: str, registry_rows: dict[sa.Table, dict[str, object]]
) -> None:
    """Remove only market input tables and indexes and allow re-upgrade."""
    engine = create_engine_for_url(migrated_url)
    try:
        insert_registry(engine, registry_rows)
        before = _registry_contents(engine)
        original_indexes = sa.inspect(engine).get_multi_indexes()
        downgrade(migrated_url, "0001")
        assert current_revision(migrated_url) == "0001"
        db = sa.inspect(engine)
        assert set(db.get_table_names()) == {*c3.COLUMNS, "alembic_version"}
        assert db.get_multi_indexes() == {
            key: indexes
            for key, indexes in original_indexes.items()
            if key[1] not in c3.MARKET_COLUMNS
        }
        assert _registry_contents(engine) == before
        upgrade(migrated_url)
        assert current_revision(migrated_url) == "0002"
        _market_schema(sa.inspect(engine))
        assert _registry_contents(engine) == before
    finally:
        engine.dispose()


@pytest.mark.parametrize("endpoint", ["127.0.0.1:5432", "example.invalid:54329", "localhost"])
def test_tc_006a_postgres_url_guard(endpoint: str) -> None:
    """Reject prohibited targets without constructing a database engine."""
    with pytest.raises(ConfigurationError, match="PostgreSQL test URL"):
        checked_postgres_url(f"postgresql+psycopg://{endpoint}/postgres")


def test_tc_006a_market_seal_downgrade(
    migrated_url: str,
    registry_rows: dict[sa.Table, dict[str, object]],
    market_rows: dict[sa.Table, dict[str, object]],
) -> None:
    from tests.integration.conftest import next_market_revision
    from tests.integration.test_migration_rollback import seal_objects
    from trading_analysis.database.schema import market_data_revisions

    engine = create_engine_for_url(migrated_url)
    try:
        insert_registry(engine, registry_rows | market_rows)
        revision = next_market_revision(engine, market_rows)
        with engine.begin() as conn:
            conn.execute(market_data_revisions.insert(), revision)
        downgrade(migrated_url, "0001")
        assert current_revision(migrated_url) == "0001"
        assert seal_objects(engine) == (set(), set())
    finally:
        engine.dispose()
