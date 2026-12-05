"""TC-006b market input constraints, typed bounds and append-only DDL."""

import json
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.exc import IntegrityError

from tests.integration.conftest import insert_registry, next_market_revision, row_count
from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.types import StorageDomainError

receipts, issues = schema.data_imports, schema.data_quality_issues
bars, revisions = schema.market_data, schema.market_data_revisions

type Row = dict[str, object]
type MarketRows = dict[sa.Table, Row]

END = datetime(2000, 1, 2, tzinfo=UTC)
LATER = END + timedelta(days=1)
OHLC = ("open", "high", "low", "close")
OHLCV = (*OHLC, "volume")
COUNTS = ("original", "valid", "rejected", "duplicates", "inserted", "updated", "unchanged")
ENDS: Row = {"first_end": END, "last_end": END}
EMPTY: Row = dict.fromkeys(COUNTS, 0) | dict.fromkeys(ENDS)


@pytest.fixture
def engine(migrated_url: str, registry_rows: MarketRows) -> Iterator[sa.Engine]:
    engine = create_engine_for_url(migrated_url)
    try:
        insert_registry(engine, registry_rows)
        yield engine
    finally:
        engine.dispose()


def _insert(engine: sa.Engine, table: sa.Table, row: Row) -> None:
    with engine.begin() as conn:
        conn.execute(table.insert().values(row))


def _before(engine: sa.Engine, rows: MarketRows, table: sa.Table) -> None:
    with engine.begin() as conn:
        for parent, row in rows.items():
            if parent is table:
                break
            conn.execute(parent.insert(), row)


def _read(engine: sa.Engine, table: sa.Table) -> list[Row]:
    with engine.connect() as conn:
        return [dict(row) for row in conn.execute(sa.select(table).order_by(table.c.id)).mappings()]


def _reject(
    engine: sa.Engine, statement: sa.Executable, match: str | None = None, params: Row | None = None
) -> IntegrityError:
    with pytest.raises(IntegrityError, match=match) as rejected, engine.begin() as conn:
        conn.execute(statement, params)
    return rejected.value


@pytest.mark.parametrize(
    ("table", "key"),
    [
        *((receipts, key) for key in ("id", "request_digest", "generation")),
        *((issues, key) for key in ("id", "rule")),
        *((bars, key) for key in ("id", "timestamp", "session_date")),
        *((revisions, key) for key in ("id", "revision_no", "import_id")),
    ],
)
def test_tc_006b_market_keys(
    engine: sa.Engine, market_rows: MarketRows, table: sa.Table, key: str
) -> None:
    _before(engine, market_rows, table)
    original = market_rows[table]
    _insert(engine, table, original)
    changes: dict[sa.Table, Row] = {
        receipts: dict(generation=2, request_digest="d" * 64),
        issues: dict(rule="SYNTH-OTHER"),
        bars: dict(timestamp=LATER, session_date=LATER.date()),
    }
    if table is revisions:
        distinct = next_market_revision(engine, market_rows)
        if key == "revision_no":
            _insert(engine, revisions, distinct)
            original = distinct
            distinct = next_market_revision(engine, market_rows, number=3) | {
                "previous_id": original["id"]
            }
    else:
        distinct = original | {"id": uuid4()} | changes[table]
    count = row_count(engine, table)
    _reject(engine, table.insert().values(distinct | {key: original[key]}))
    assert row_count(engine, table) == count
    _insert(engine, table, distinct)
    assert row_count(engine, table) == count + 1


@pytest.mark.parametrize(
    ("table", "column"),
    [
        (receipts, "series_id"),
        (issues, "import_id"),
        (bars, "series_id"),
        (revisions, "bar_id"),
        (revisions, "previous_id"),
        (revisions, "import_id"),
    ],
)
def test_tc_006b_market_foreign_keys(
    engine: sa.Engine, market_rows: MarketRows, table: sa.Table, column: str
) -> None:
    _before(engine, market_rows, table)
    row = market_rows[table] | ({"revision_no": 2} if column == "previous_id" else {})
    _reject(engine, table.insert().values(row | {column: uuid4()}), "FOREIGN KEY|foreign key")
    assert row_count(engine, table) == 0


@pytest.mark.parametrize("table", [receipts, bars], ids=["receipt", "bar"])
def test_tc_006b_market_series_protection(
    engine: sa.Engine, market_rows: MarketRows, table: sa.Table
) -> None:
    _insert(engine, table, market_rows[table])
    before = _read(engine, schema.series)
    _reject(engine, schema.series.delete(), "FOREIGN KEY|foreign key")
    _reject(engine, schema.series.update().values(id=uuid4()), "FOREIGN KEY|foreign key")
    assert _read(engine, schema.series) == before


def _check_pair(
    engine: sa.Engine,
    table: sa.Table,
    row: Row,
    bad: Row,
    match: str = "check constraint|CHECK constraint",
) -> None:
    # Explicit SQL values bypass the Core domain bind processors for bad inputs.
    rejected = table.insert().values(
        row
        | {key: val if isinstance(val, datetime) else sa.literal(val) for key, val in bad.items()}
    )
    _reject(engine, rejected, match)
    assert row_count(engine, table) == 0
    _insert(engine, table, row)
    assert row_count(engine, table) == 1


@pytest.mark.parametrize(
    ("table", "good", "bad"),
    [
        pytest.param(receipts, {}, {"generation": 0}, id="generation-min"),
        pytest.param(receipts, {}, {"status": "UNKNOWN"}, id="status-enum"),
        pytest.param(receipts, {}, {"original": 2}, id="original-balance"),
        pytest.param(receipts, {}, {"inserted": 0}, id="valid-balance"),
        pytest.param(receipts, {}, {"last_end": None}, id="end-presence"),
        pytest.param(receipts, EMPTY, {"first_end": END, "last_end": END}, id="empty-with-ends"),
        pytest.param(receipts, {}, {"first_end": None, "last_end": None}, id="valid-without-ends"),
        pytest.param(receipts, {}, {"first_end": LATER}, id="end-order"),
        pytest.param(
            receipts,
            EMPTY | {"status": "REJECTED"},
            ENDS | dict(original=1, valid=1, inserted=1),
            id="rejected-with-valid",
        ),
        pytest.param(receipts, EMPTY, dict(original=-1, rejected=-1), id="original-min"),
        pytest.param(
            receipts, EMPTY, ENDS | dict(valid=-1, inserted=-1, rejected=1), id="valid-min"
        ),
        pytest.param(receipts, EMPTY, {"rejected": -1, "duplicates": 1}, id="rejected-min"),
        pytest.param(receipts, EMPTY, {"duplicates": -1, "rejected": 1}, id="duplicates-min"),
        pytest.param(receipts, EMPTY, {"inserted": -1, "updated": 1}, id="inserted-min"),
        pytest.param(receipts, EMPTY, {"updated": -1, "unchanged": 1}, id="updated-min"),
        pytest.param(receipts, EMPTY, {"unchanged": -1, "inserted": 1}, id="unchanged-min"),
        pytest.param(issues, {}, {"severity": "UNKNOWN"}, id="severity-enum"),
        pytest.param(issues, {}, {"disposition": "UNKNOWN"}, id="disposition-enum"),
        pytest.param(bars, {}, {"timeframe": "1W"}, id="timeframe-enum"),
        pytest.param(
            bars,
            {"session_start": END - timedelta(microseconds=1)},
            {"session_start": END},
            id="session-order",
        ),
        pytest.param(revisions, {}, {"revision_no": 2}, id="missing-predecessor"),
        pytest.param(revisions, {}, {"row_number": 0}, id="row-number-min"),
        pytest.param(
            revisions,
            {"is_final": True, "evidence_kind": "LATER_ROW"},
            {"row_number": None},
            id="later-row-source",
        ),
    ],
)
def test_tc_006b_market_checks(
    engine: sa.Engine, market_rows: MarketRows, table: sa.Table, good: Row, bad: Row
) -> None:
    _before(engine, market_rows, table)
    _check_pair(engine, table, market_rows[table] | good, bad)


@pytest.mark.parametrize(
    ("revision_no", "check"), [(0, "revision_no_min"), (1, "predecessor_presence")]
)
def test_tc_006b_market_predecessor_checks(
    engine: sa.Engine, market_rows: MarketRows, revision_no: int, check: str
) -> None:
    _before(engine, market_rows, revisions)
    row = market_rows[revisions]
    # A self-reference can satisfy the FK, so the predecessor CHECK must reject it.
    statement = revisions.insert().values(
        row | dict(previous_id=row["id"], revision_no=revision_no)
    )
    _reject(engine, statement, f"ck_market_data_revisions_{check}")
    _insert(engine, revisions, row)


@pytest.mark.parametrize(
    ("table", "column", "good", "bad"),
    [
        *[
            pytest.param(table, column, "a" * 64, value, id=f"{column}-{label}")
            for table, column in (
                (receipts, "request_digest"),
                (receipts, "checksum"),
                (revisions, "content_hash"),
            )
            for label, value in (
                ("short", "a" * 63),
                ("long", "a" * 65),
                ("nonhex", "g" * 64),
                ("uppercase", "A" * 64),
            )
        ],
        *[
            pytest.param(table, column, "x" * size, bad, id=f"{column}-{edge}")
            for table, columns, limit in (
                (receipts, "parser_version", 255),
                (receipts, "source_name", 2048),
                (issues, "location field rule", 255),
                (issues, "detail", 2048),
                (revisions, "vintage", 255),
            )
            for column in columns.split()
            for edge, size, bad in (("min", 1, ""), ("max", limit, "x" * (limit + 1)))
        ],
        *[
            pytest.param(table, column, good, "", id=f"{column}-length")
            for table, column, good in (
                (receipts, "status", "ACCEPTED"),
                (issues, "severity", "INFO"),
                (issues, "disposition", "ACCEPT"),
                (bars, "timeframe", "1D"),
                (revisions, "validation", "ACCEPTED"),
                (revisions, "evidence_kind", "PARTIAL"),
            )
        ],
    ],
)
def test_tc_006b_market_text_checks(
    engine: sa.Engine,
    market_rows: MarketRows,
    table: sa.Table,
    column: str,
    good: str,
    bad: str,
) -> None:
    _before(engine, market_rows, table)
    _check_pair(engine, table, market_rows[table] | {column: good}, {column: bad})


@pytest.mark.parametrize("column", ["authority", "evidence", "row_map"])
@pytest.mark.parametrize(
    "invalid",
    [[], {}, {"version": 0}, {"version": 1.5}, {"version": True}],
    ids=["array", "missing", "zero", "fraction", "boolean"],
)
def test_tc_006b_market_versioned_objects(
    engine: sa.Engine, market_rows: MarketRows, column: str, invalid: object
) -> None:
    value = (
        sa.literal(json.dumps(invalid))
        if engine.dialect.name == "sqlite"
        else sa.literal(invalid, type_=JSONB())
    )
    row = market_rows[receipts]
    statement = receipts.insert().values(row | {column: value})
    _reject(engine, statement, f"ck_data_imports_{column}_object")
    assert row_count(engine, receipts) == 0
    _insert(engine, receipts, row)


@pytest.mark.parametrize(
    ("table", "column"),
    [
        *(
            (receipts, col)
            for col in (*COUNTS, *"imported_at available_at first_end last_end generation".split())
        ),
        (bars, "timestamp"),
        (bars, "session_start"),
        *(
            (revisions, col)
            for col in ("revision_no", "row_number", "published_at", "is_final", "withdrawn")
        ),
    ],
)
def test_tc_006b_market_physical_checks(
    engine: sa.Engine, market_rows: MarketRows, table: sa.Table, column: str
) -> None:
    _before(engine, market_rows, table)
    row = market_rows[table]
    if engine.dialect.name == "sqlite":
        suffix, bad = ("flag", 2) if column in {"is_final", "withdrawn"} else ("integer", 1.5)
        _check_pair(engine, table, row, {column: bad}, f"ck_{table.name}_{column}_{suffix}")
    else:
        # Native PostgreSQL types cover the storage-class checks specific to SQLite.
        _insert(engine, table, row)
        assert _read(engine, table) == [row]


WITHDRAWAL: Row = dict.fromkeys(OHLCV) | {
    "withdrawn": True,
    "is_final": False,
    "validation": "WITHDRAWN",
    "evidence_kind": "WITHDRAWAL",
}


ACCEPTED_STATES = [
    pytest.param(False, False, {"is_final": False, "evidence_kind": "PARTIAL"}, id="partial"),
    pytest.param(False, False, {"is_final": True, "evidence_kind": "EXPORT"}, id="export"),
    pytest.param(False, False, {"is_final": True, "evidence_kind": "LATER_ROW"}, id="later-row"),
    pytest.param(False, False, {"is_final": True, "evidence_kind": "PROVIDER"}, id="provider"),
    pytest.param(False, True, WITHDRAWAL, id="withdrawal"),
]


REJECTED_STATES = [
    pytest.param(True, False, {"is_final": True}, id="final-partial"),
    pytest.param(True, False, {"evidence_kind": "EXPORT"}, id="nonfinal-export"),
    pytest.param(
        True, True, WITHDRAWAL | dict.fromkeys(OHLC, Decimal("1")), id="withdrawal-priced"
    ),
    pytest.param(True, True, WITHDRAWAL | {"is_final": True}, id="final-withdrawal"),
    pytest.param(True, True, WITHDRAWAL | {"validation": "ACCEPTED"}, id="withdrawal-accepted"),
    pytest.param(True, False, {"validation": "WITHDRAWN"}, id="accepted-withdrawn-validation"),
    pytest.param(True, False, {"evidence_kind": "WITHDRAWAL"}, id="accepted-withdrawal-evidence"),
    pytest.param(True, False, {"open": None}, id="missing-open"),
    pytest.param(True, False, {"high": None}, id="missing-high"),
    pytest.param(True, False, {"low": None}, id="missing-low"),
    pytest.param(True, False, {"close": None}, id="missing-close"),
    pytest.param(True, True, WITHDRAWAL | {"volume": Decimal("1")}, id="withdrawal-with-volume"),
    pytest.param(True, False, WITHDRAWAL, id="withdrawal-as-first"),
    pytest.param(True, False, {"evidence_kind": "UNKNOWN"}, id="unknown-evidence"),
    pytest.param(True, False, {"validation": "UNKNOWN"}, id="unknown-validation"),
]


@pytest.mark.parametrize(("reject", "with_predecessor", "shape"), ACCEPTED_STATES + REJECTED_STATES)
def test_tc_006b_market_states(
    engine: sa.Engine, market_rows: MarketRows, reject: bool, with_predecessor: bool, shape: Row
) -> None:
    _before(engine, market_rows, revisions)
    row = market_rows[revisions]
    if with_predecessor:
        _insert(engine, revisions, row)
        row = next_market_revision(engine, market_rows)
    before = _read(engine, revisions)
    if reject:
        _reject(engine, revisions.insert().values(row | shape), "ck_market_data_revisions_state")
        assert _read(engine, revisions) == before
    else:
        _insert(engine, revisions, row | shape)
        assert row | shape in _read(engine, revisions)


@pytest.mark.parametrize(
    ("decimal", "instant", "day"),
    [
        ("999999999999999999.999999999999", datetime.min.replace(tzinfo=UTC), date.min),
        ("0.000000000001", datetime.max.replace(tzinfo=UTC), date.max),
        (None, END, END.date()),
    ],
    ids=["max-decimal-min-instant-and-date", "min-decimal-max-instant-and-date", "null-volume"],
)
def test_tc_006b_market_bounds(
    engine: sa.Engine,
    market_rows: MarketRows,
    decimal: str | None,
    instant: datetime,
    day: date,
) -> None:
    start: object = END - timedelta(days=1)
    if instant.year == 1:
        # The minimum timestamp needs a physical start one microsecond before Python's range.
        start = (
            sa.literal(-62135596800000001)
            if engine.dialect.name == "sqlite"
            else sa.literal_column(
                "TIMESTAMPTZ '0001-01-01 00:00:00+00' - INTERVAL '1 microsecond'"
            )
        )
    _insert(engine, receipts, market_rows[receipts] | {"imported_at": instant})
    bar_values = dict(timestamp=instant, session_date=day, session_start=start)
    _insert(engine, bars, market_rows[bars] | bar_values)
    prices: Row = dict.fromkeys(OHLCV, Decimal(decimal or "1"))
    if decimal is None:
        prices["volume"] = None
    _insert(engine, revisions, market_rows[revisions] | prices | {"published_at": instant})
    with engine.connect() as conn:
        bar = conn.execute(sa.select(bars.c.timestamp, bars.c.session_date)).one()
        assert bar == (instant, day)
        receipt_time = conn.execute(sa.select(receipts.c.imported_at)).scalar_one()
    revision = _read(engine, revisions)[0]
    for stored in (bar.timestamp, receipt_time, revision["published_at"]):
        assert isinstance(stored, datetime) and stored.tzinfo is UTC and stored == instant
    for col in OHLCV:
        assert type(revision[col]) is type(prices[col]) and revision[col] == prices[col]


@pytest.mark.parametrize("column", OHLCV)
@pytest.mark.parametrize("decimal", ["0.0000000000001", "1000000000000000000"])
def test_tc_006b_market_invalid_decimal(
    engine: sa.Engine, market_rows: MarketRows, decimal: str, column: str
) -> None:
    _before(engine, market_rows, revisions)
    with pytest.raises(StorageDomainError), engine.begin() as conn:
        conn.execute(revisions.insert(), market_rows[revisions] | {column: Decimal(decimal)})
    assert row_count(engine, revisions) == 0


@pytest.mark.parametrize(
    ("table", "sql"),
    [
        (issues, "UPDATE data_quality_issues SET detail = 'changed'"),
        (issues, "DELETE FROM data_quality_issues"),
        (bars, "UPDATE market_data SET session_date = session_date"),
        (bars, "DELETE FROM market_data"),
        (revisions, "UPDATE market_data_revisions SET vintage = 'changed'"),
        (revisions, "DELETE FROM market_data_revisions"),
        (receipts, "DELETE FROM data_imports"),
        (receipts, "UPDATE data_imports SET status = 'WITH_ISSUES'"),
        (receipts, "UPDATE data_imports SET original = original + 1"),
        (receipts, "UPDATE data_imports SET available_at = :marker, status = 'WITH_ISSUES'"),
        (receipts, "UPDATE data_imports SET available_at = :marker, first_end = NULL"),
        (receipts, "UPDATE data_imports SET available_at = :marker, evidence = authority"),
    ],
)
def test_tc_006b_market_sealed_rows(
    engine: sa.Engine, market_rows: MarketRows, table: sa.Table, sql: str
) -> None:
    insert_registry(engine, market_rows)
    before = _read(engine, table)
    statement = sa.text(sql)
    if ":marker" in sql:
        statement = statement.bindparams(
            sa.bindparam("marker", LATER, receipts.c.available_at.type)
        )
    _reject(engine, statement, "sealed row")
    assert _read(engine, table) == before


@pytest.mark.parametrize("empty", [False, True], ids=["with-ends", "null-ends"])
def test_tc_006b_market_marker_once(
    engine: sa.Engine, market_rows: MarketRows, empty: bool
) -> None:
    row = market_rows[receipts] | (EMPTY if empty else {})
    _insert(engine, receipts, row)
    marker = sa.text("UPDATE data_imports SET available_at = :marker").bindparams(
        sa.bindparam("marker", type_=receipts.c.available_at.type)
    )
    with engine.begin() as conn:
        conn.execute(marker, {"marker": END})
    expected = [row | {"available_at": END}]
    assert _read(engine, receipts) == expected
    for invalid in (LATER, None):
        _reject(engine, marker, "sealed row", {"marker": invalid})
        assert _read(engine, receipts) == expected


def test_tc_006b_market_trigger_catalog_and_truncate(
    engine: sa.Engine, market_rows: MarketRows
) -> None:
    from tests.integration.test_migration_rollback import seal_objects

    expected = {
        "tr_data_imports_no_update",
        "tr_data_imports_no_delete",
        "tr_data_quality_issues_no_update",
        "tr_data_quality_issues_no_delete",
        "tr_market_data_no_update",
        "tr_market_data_no_delete",
        "tr_market_data_revisions_no_update",
        "tr_market_data_revisions_no_delete",
    }
    functions = set()
    if engine.dialect.name == "postgresql":
        expected |= {
            "tr_data_imports_no_truncate",
            "tr_data_quality_issues_no_truncate",
            "tr_market_data_no_truncate",
            "tr_market_data_revisions_no_truncate",
        }
        functions = {"fn_reject_sealed_change", "fn_data_imports_marker_only"}
    assert seal_objects(engine) == (expected, functions)

    if engine.dialect.name == "postgresql":
        insert_registry(engine, market_rows)
        for table in market_rows:
            # PostgreSQL requires referenced tables' dependents in a non-CASCADE truncate.
            dependents = {receipts: (issues, revisions), bars: (revisions,)}
            targets = ", ".join(t.name for t in (table, *dependents.get(table, ())))
            for sql in (f"TRUNCATE {targets}", f"TRUNCATE {table.name} CASCADE"):
                error = _reject(engine, sa.text(sql), "sealed row")
                assert getattr(error.orig, "sqlstate", None) == "23001"
                for stored, row in market_rows.items():
                    assert _read(engine, stored) == [row]
