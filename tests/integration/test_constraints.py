"""TC-006b registry constraints and typed round trips on the migrated schema."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

import pytest
import sqlalchemy as sa
from sqlalchemy.exc import IntegrityError

from tests.integration.conftest import insert_registry, row_count
from tests.integration.expected_schema import COLUMNS, FOREIGN_KEYS
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.schema import instruments, metadata, series, session_profiles
from trading_analysis.database.types import StorageDomainError, canonical_decimal


@pytest.fixture
def migrated_engine(migrated_url: str) -> Iterator[sa.Engine]:
    engine = create_engine_for_url(migrated_url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def seeded_engine(
    migrated_engine: sa.Engine, registry_rows: dict[sa.Table, dict[str, object]]
) -> sa.Engine:
    insert_registry(migrated_engine, registry_rows)
    return migrated_engine


def _reject(
    engine: sa.Engine,
    table: sa.Table,
    statement: sa.Executable,
    params: dict[str, object] | None = None,
    *,
    error: type[IntegrityError] | type[StorageDomainError] = IntegrityError,
) -> None:
    # Roll back before counting. PostgreSQL aborts the current transaction on a failed statement.
    with pytest.raises(error), engine.begin() as conn:
        conn.execute(statement, params)
    assert row_count(engine, table) == 1


@pytest.mark.parametrize(
    ("table", "distinct_key"),
    [
        (instruments, {"public_key": "SYNTH-B"}),
        (session_profiles, {"version": "2"}),
        (series, {"definition_hash": "b" * 64}),
    ],
    ids=["instruments", "session_profiles", "series"],
)
def test_tc_006b_duplicate_keys(
    seeded_engine: sa.Engine,
    registry_rows: dict[sa.Table, dict[str, object]],
    table: sa.Table,
    distinct_key: dict[str, object],
) -> None:
    original = registry_rows[table]
    _reject(seeded_engine, table, table.insert(), original | distinct_key)
    _reject(seeded_engine, table, table.insert(), original | {"id": uuid4()})


def test_tc_006b_series_accepts_different_definition(
    seeded_engine: sa.Engine, registry_rows: dict[sa.Table, dict[str, object]]
) -> None:
    with seeded_engine.begin() as conn:
        conn.execute(
            series.insert(), registry_rows[series] | {"id": uuid4(), "definition_hash": "b" * 64}
        )
    assert row_count(seeded_engine, series) == 2


@pytest.mark.parametrize("column", FOREIGN_KEYS)
def test_tc_006b_broken_links(
    seeded_engine: sa.Engine, registry_rows: dict[sa.Table, dict[str, object]], column: str
) -> None:
    row = registry_rows[series] | {"id": uuid4(), "definition_hash": "b" * 64, column: uuid4()}
    _reject(seeded_engine, series, series.insert(), row)


@pytest.mark.parametrize("parent_name", FOREIGN_KEYS.values())
def test_tc_006b_parent_protection(
    seeded_engine: sa.Engine,
    registry_rows: dict[sa.Table, dict[str, object]],
    parent_name: str,
) -> None:
    parent = metadata.tables[parent_name]
    target = parent.c.id == registry_rows[parent]["id"]
    delete = parent.delete().where(target)
    _reject(seeded_engine, parent, delete)
    _reject(seeded_engine, parent, parent.update().where(target).values(id=uuid4()))
    assert row_count(seeded_engine, series) == 1
    with seeded_engine.begin() as conn:
        conn.execute(series.delete())
        conn.execute(delete)
    assert row_count(seeded_engine, series) == row_count(seeded_engine, parent) == 0


def _raw_update(table: sa.Table, column: str) -> sa.TextClause:
    # Identifiers come from the C3 test cases. Values always use bound parameters.
    return sa.text(f'UPDATE "{table.name}" SET "{column}" = :value')


@pytest.mark.parametrize(
    ("table_name", "column"),
    [
        (table_name, entry.split(":")[0])
        for table_name, columns in COLUMNS.items()
        for entry in columns.split()
        if not entry.endswith("?")
    ],
)
def test_tc_006b_not_null(seeded_engine: sa.Engine, table_name: str, column: str) -> None:
    table = metadata.tables[table_name]
    _reject(seeded_engine, table, _raw_update(table, column), {"value": None})


def test_tc_006b_nullable_columns(seeded_engine: sa.Engine) -> None:
    with seeded_engine.connect() as conn:
        assert conn.execute(sa.select(instruments.c.tick_size)).scalar_one() is None
        assert conn.execute(sa.select(series.c.volume_unit)).scalar_one() is None


@pytest.mark.parametrize(
    ("table_name", "column", "value"),
    [
        pytest.param("instruments", "symbol", "", id="empty-label"),
        pytest.param("instruments", "symbol", "x" * 256, id="long-label"),
        pytest.param("instruments", "public_key", "synth-a", id="lowercase-key"),
        pytest.param("instruments", "display_scale", -1, id="negative-scale"),
        pytest.param("instruments", "display_scale", 13, id="excess-scale"),
        pytest.param("session_profiles", "verification", "UNKNOWN", id="verification"),
        pytest.param("session_profiles", "grace_seconds", -1, id="negative-grace"),
        pytest.param("series", "generation", -1, id="negative-generation"),
        *[
            pytest.param(table, column, value, id=f"{column}-{case}")
            for table, column in (
                ("session_profiles", "profile_hash"),
                ("series", "definition_hash"),
            )
            for case, value in (
                ("uppercase", "A" * 64),
                ("short", "a" * 63),
                ("nonhex", "a" * 63 + "g"),
            )
        ],
    ],
)
def test_tc_006b_check_constraints(
    seeded_engine: sa.Engine, table_name: str, column: str, value: object
) -> None:
    table = metadata.tables[table_name]
    _reject(seeded_engine, table, _raw_update(table, column), {"value": value})


def test_tc_006b_backend_constraints(seeded_engine: sa.Engine) -> None:
    probes: tuple[tuple[sa.Table, str, object], ...]
    if seeded_engine.dialect.name == "sqlite":
        with seeded_engine.connect() as conn:
            assert conn.exec_driver_sql("PRAGMA foreign_keys").scalar_one() == 1
        probes = ((instruments, "enabled", 2), (session_profiles, "available_at", "not an instant"))
    else:
        probes = ((instruments, "tick_size", 0), (instruments, "tick_size", -1))
    for table, column, value in probes:
        _reject(seeded_engine, table, _raw_update(table, column), {"value": value})


@pytest.mark.parametrize(
    ("tick_text", "canonical", "available_at", "expected_utc", "scale", "enabled"),
    [
        (
            "999999999999999999.999999999999",
            "999999999999999999.999999999999",
            datetime(1, 1, 1, tzinfo=UTC),
            datetime(1, 1, 1, tzinfo=UTC),
            0,
            True,
        ),
        (
            "0.000000000001",
            "0.000000000001",
            datetime(9999, 12, 31, 23, 59, 59, 999999, UTC),
            datetime(9999, 12, 31, 23, 59, 59, 999999, UTC),
            12,
            False,
        ),
        (
            "10.50",
            "10.5",
            datetime(2000, 1, 2, 3, tzinfo=timezone(timedelta(hours=7))),
            datetime(2000, 1, 1, 20, tzinfo=UTC),
            0,
            True,
        ),
    ],
    ids=[
        "maximum-decimal-minimum-instant",
        "minimum-tick-maximum-instant",
        "offset-and-trailing-zero",
    ],
)
def test_tc_006b_registry_round_trip(
    migrated_engine: sa.Engine,
    registry_rows: dict[sa.Table, dict[str, object]],
    tick_text: str,
    canonical: str,
    available_at: datetime,
    expected_utc: datetime,
    scale: int,
    enabled: bool,
) -> None:
    tick = Decimal(tick_text)
    rules = {"version": 1, "sessions": {"zone": "UTC", "name": "ทดสอบ"}}
    registry_rows[instruments].update(tick_size=tick, display_scale=scale, enabled=enabled)
    registry_rows[session_profiles].update(available_at=available_at, rules=rules)
    insert_registry(migrated_engine, registry_rows)
    with migrated_engine.connect() as conn:
        instrument = conn.execute(sa.select(instruments)).one()
        profile = conn.execute(sa.select(session_profiles)).one()
    assert type(instrument.tick_size) is Decimal
    assert instrument.tick_size == tick
    assert canonical_decimal(instrument.tick_size) == canonical_decimal(tick) == canonical
    assert instrument.display_scale == scale
    assert instrument.enabled is enabled
    assert profile.available_at == available_at == expected_utc
    assert profile.available_at.tzinfo is UTC
    assert profile.rules == rules


@pytest.mark.parametrize(
    ("table_name", "column", "value"),
    [
        ("instruments", "tick_size", Decimal("0.0000000000001")),
        ("instruments", "tick_size", Decimal("1000000000000000000")),
        ("instruments", "tick_size", Decimal("NaN")),
        ("session_profiles", "available_at", datetime(2000, 1, 1)),
        ("session_profiles", "profile_hash", "a" * 65),
    ],
    ids=["excess-fraction", "excess-magnitude", "nan", "naive-instant", "long-digest"],
)
def test_tc_006b_invalid_bind_leaves_no_row(
    seeded_engine: sa.Engine,
    registry_rows: dict[sa.Table, dict[str, object]],
    table_name: str,
    column: str,
    value: object,
) -> None:
    table = metadata.tables[table_name]
    row = registry_rows[table] | {"id": uuid4(), column: value}
    if table is instruments:
        row["public_key"] = "SYNTH-B"
    else:
        row["version"] = "2"
    _reject(seeded_engine, table, table.insert(), row, error=StorageDomainError)
