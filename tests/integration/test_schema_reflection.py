"""TC-006a dictionary, metadata and migration agreement."""

import pytest
import sqlalchemy as sa

from tests.integration import expected_schema as c3
from tests.integration.conftest import checked_postgres_url
from trading_analysis.core.errors import ConfigurationError
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.migrations import current_revision, downgrade, upgrade
from trading_analysis.database.schema import metadata


def _columns(db: sa.Inspector, table: sa.Table) -> None:
    expected = dict(pair.partition(":")[::2] for pair in c3.COLUMNS[table.name].split())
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
    unique = c3.UNIQUES[name]
    uq_name = f"uq_{name}_{'_'.join(unique)}"
    actual = db.get_unique_constraints(name)
    assert {u["name"]: u["column_names"] for u in actual} == {uq_name: unique}
    uniques = [u for u in table.constraints if isinstance(u, sa.UniqueConstraint)]
    assert {u.name: u.columns.keys() for u in uniques} == {uq_name: unique}
    fks = c3.FOREIGN_KEYS if name == "series" else {}
    expected = {f"fk_series_{col}_{parent}": (col, parent) for col, parent in fks.items()}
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
        assert fk["options"]["onupdate"] == fk["options"]["ondelete"] == "RESTRICT"
    indexes = c3.INDEXES if name == "series" else {}
    assert all(not idx.unique for idx in table.indexes)
    assert {idx.name: list(idx.columns.keys()) for idx in table.indexes} == indexes
    backing = {uq_name: unique} if db.bind.dialect.name == "postgresql" else {}
    assert {idx["name"]: idx["column_names"] for idx in db.get_indexes(name)} == indexes | backing
    assert {idx["name"] for idx in db.get_indexes(name) if idx["unique"]} == backing.keys()


def _checks(db: sa.Inspector, name: str) -> None:
    postgres = db.bind.dialect.name == "postgresql"
    instrument_check = "tick_size_positive" if postgres else "enabled_flag"
    suffixes = {
        "instruments": ["public_key_upper", "display_scale_range", instrument_check],
        "session_profiles": ["grace_seconds_min", "verification_enum"],
        "series": ["generation_min"],
    }[name]
    if name == "session_profiles" and not postgres:
        suffixes.append("available_at_integer")
    for pair in c3.COLUMNS[name].split():
        col, _, logical = pair.partition(":")
        if logical.rstrip("?") in {"Label", "Text"}:
            suffixes.append(f"{col}_length")
        if logical == "Digest":
            suffixes.append(f"{col}_digest")
    reflected = db.get_check_constraints(name)
    assert sorted(str(ck["name"]) for ck in reflected) == sorted(f"ck_{name}_{s}" for s in suffixes)


def test_tc_006a_registry_migration(database_url: str) -> None:
    """Check the initial schema, downgrade to base and repeat."""
    engine = create_engine_for_url(database_url)
    try:
        for _ in range(2):
            assert current_revision(database_url) is None
            upgrade(database_url)
            assert current_revision(database_url) == "0001"
            db = sa.inspect(engine)
            assert set(db.get_table_names()) == {*c3.COLUMNS, "alembic_version"}
            assert set(metadata.tables) == c3.COLUMNS.keys()
            for table in metadata.tables.values():
                _columns(db, table)
                _keys(db, table)
                _checks(db, table.name)
            downgrade(database_url, "base")
            assert set(sa.inspect(engine).get_table_names()) <= {"alembic_version"}
    finally:
        engine.dispose()


@pytest.mark.parametrize("endpoint", ["127.0.0.1:5432", "example.invalid:54329", "localhost"])
def test_tc_006a_postgres_url_guard(endpoint: str) -> None:
    """Reject prohibited targets without constructing a database engine."""
    with pytest.raises(ConfigurationError, match="PostgreSQL test URL"):
        checked_postgres_url(f"postgresql+psycopg://{endpoint}/postgres")
