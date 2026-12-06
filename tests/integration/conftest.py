"""Isolated database fixtures for migration and storage tests."""

import os
import sys
from collections import abc
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest
import sqlalchemy as sa
from sqlalchemy import URL, make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.schema import CreateSchema, DropSchema

from trading_analysis.core.errors import ConfigurationError
from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.migrations import upgrade
from trading_analysis.database.schema import instruments, series, session_profiles


def checked_postgres_url(value: str) -> URL:
    """Validate the disposable endpoint before any driver can connect."""
    message = "PostgreSQL test URL requires a loopback host and an explicit port other than 5432"
    try:
        url = make_url(value)
    except (ArgumentError, ValueError):
        raise ConfigurationError(message) from None
    port = url.port or 5432
    if url.drivername != "postgresql+psycopg" or url.host not in {"127.0.0.1", "localhost"}:
        raise ConfigurationError(message)
    if port == 5432 or not 1 <= port <= 65535:
        raise ConfigurationError(message)
    if {"host", "hostaddr", "port", "service", "dbname"} & url.query.keys():
        raise ConfigurationError("PostgreSQL test URL cannot override the connection target")
    return url.update_query_dict({"hostaddr": "127.0.0.1"})


@pytest.fixture(params=["sqlite", "postgresql"])
def database_url(request: pytest.FixtureRequest, tmp_path: Path) -> Iterator[str]:
    """Yield a SQLite file or a private PostgreSQL schema per test."""
    if request.param == "sqlite":
        yield f"sqlite:///{tmp_path / 'registry.sqlite'}"
        return
    raw_url = os.environ.get("TRADING_ANALYSIS_TEST_POSTGRES_URL")
    if not raw_url:
        pytest.skip("BLOCKED: no disposable PostgreSQL instance")
    try:
        url = checked_postgres_url(raw_url)
    except ConfigurationError as exc:
        pytest.fail(str(exc), pytrace=False)
    schema = f"ta_test_{uuid4().hex}"
    admin = create_engine_for_url(url.render_as_string(hide_password=False))
    try:
        with admin.connect() as conn:
            with conn.begin():
                conn.execute(CreateSchema(schema))
            try:
                isolated_url = url.update_query_dict({"options": f"-csearch_path={schema}"})
                yield isolated_url.render_as_string(hide_password=False)
            finally:
                with conn.begin():
                    conn.execute(DropSchema(schema, cascade=True))
    finally:
        admin.dispose()


@pytest.fixture
def migrated_url(database_url: str) -> str:
    """Apply the current migration to the isolated database."""
    upgrade(database_url)
    return database_url


@pytest.fixture
def registry_rows() -> dict[sa.Table, dict[str, object]]:
    """Provide one synthetic row for each registry table in insertion order."""
    instrument_id, profile_id = uuid4(), uuid4()
    return {
        instruments: {
            "id": instrument_id,
            "public_key": "SYNTH-A",
            "symbol": "SYNTH-A",
            "asset_class": "synthetic",
            "venue": "synthetic",
            "base": "SYNTH",
            "quote": "USD",
            "price_unit": "USD",
            "tick_size": None,
            "display_scale": 2,
            "enabled": True,
        },
        session_profiles: {
            "id": profile_id,
            "name": "SYNTH-calendar",
            "version": "1",
            "zone": "UTC",
            "tzdata_version": "synthetic",
            "rules": {"version": 1},
            "grace_seconds": 0,
            "verification": "SYNTHETIC",
            "available_at": datetime(2000, 1, 1, tzinfo=UTC),
            "profile_hash": "a" * 64,
        },
        series: {
            "id": uuid4(),
            "instrument_id": instrument_id,
            "profile_id": profile_id,
            "provider": "synthetic",
            "provider_symbol": "SYNTH-A",
            "quote_basis": "midpoint",
            "adjustment": "raw",
            "price_unit": "USD",
            "volume_unit": None,
            "capabilities": {"version": 1},
            "rights_profile": "synthetic",
            "definition_hash": "a" * 64,
            "generation": 0,
        },
    }


def insert_registry(engine: sa.Engine, rows: dict[sa.Table, dict[str, object]]) -> None:
    """Commit the synthetic registry in foreign-key order."""
    with engine.begin() as conn:
        for table, row in rows.items():
            conn.execute(table.insert(), row)


def row_count(engine: sa.Engine, table: sa.Table) -> int:
    """Read a committed row count in a fresh transaction."""
    with engine.connect() as conn:
        return int(conn.execute(sa.select(sa.func.count()).select_from(table)).scalar_one())


@pytest.fixture
def market_rows(
    registry_rows: dict[sa.Table, dict[str, object]],
) -> dict[sa.Table, dict[str, object]]:
    """Build an unpublished synthetic receipt, issue, bar and first revision."""
    from decimal import Decimal

    receipt_id, bar_id = uuid4(), uuid4()
    end = datetime(2000, 1, 2, tzinfo=UTC)
    return {
        schema.data_imports: {
            "id": receipt_id,
            "series_id": registry_rows[series]["id"],
            "generation": 1,
            "request_digest": "a" * 64,
            "checksum": "b" * 64,
            "source_name": "synthetic",
            "parser_version": "1",
            "authority": {"version": 1, "kind": "synthetic"},
            "evidence": {"version": 1},
            "imported_at": end,
            "available_at": None,
            "original": 1,
            "valid": 1,
            "inserted": 1,
            **dict.fromkeys(("rejected", "duplicates", "updated", "unchanged"), 0),
            "first_end": end,
            "last_end": end,
            "row_map": {"version": 1},
            "status": "ACCEPTED",
        },
        schema.data_quality_issues: {
            "id": uuid4(),
            "import_id": receipt_id,
            "location": "2",
            "field": "ROW",
            "rule": "SYNTH-INFO",
            "severity": "INFO",
            "disposition": "ACCEPT",
            "detail": "Synthetic issue",
        },
        schema.market_data: {
            "id": bar_id,
            "series_id": registry_rows[series]["id"],
            "timeframe": "1D",
            "timestamp": end,
            "session_date": end.date(),
            "session_start": datetime(2000, 1, 1, tzinfo=UTC),
        },
        schema.market_data_revisions: {
            "id": uuid4(),
            "bar_id": bar_id,
            "revision_no": 1,
            "previous_id": None,
            "import_id": receipt_id,
            "row_number": 1,
            **dict.fromkeys(("open", "high", "low", "close"), Decimal("1")),
            "volume": Decimal("2"),
            "is_final": False,
            "withdrawn": False,
            "validation": "ACCEPTED",
            "evidence_kind": "PARTIAL",
            "vintage": None,
            "published_at": None,
            "content_hash": "c" * 64,
        },
    }


def next_market_revision(
    engine: sa.Engine, rows: dict[sa.Table, dict[str, object]], number: int = 2
) -> dict[str, object]:
    """Insert the next synthetic receipt and return the corresponding revision values."""
    receipt = rows[schema.data_imports] | dict(
        id=uuid4(), generation=number, request_digest=str(number) * 64, inserted=0, updated=1
    )
    with engine.begin() as conn:
        conn.execute(schema.data_imports.insert(), receipt)
    first = rows[schema.market_data_revisions]
    return first | dict(
        id=uuid4(), revision_no=number, previous_id=first["id"], import_id=receipt["id"]
    )


@pytest.fixture
def prefix_url(
    migrated_url: str, tmp_path: Path
) -> abc.Callable[[int], AbstractContextManager[str]]:
    """Create a separately migrated database on the test's existing backend."""

    @contextmanager
    def open_prefix(index: int) -> Iterator[str]:
        url = make_url(migrated_url)
        if url.get_backend_name() == "sqlite":
            isolated = f"sqlite:///{tmp_path / f'prefix-{index}.sqlite'}"
            upgrade(isolated)
            yield isolated
            return

        name = f"ta_test_{uuid4().hex}"
        admin = create_engine_for_url(migrated_url)
        try:
            with admin.begin() as conn:
                conn.execute(CreateSchema(name))
            try:
                isolated_url = url.update_query_dict({"options": f"-csearch_path={name}"})
                isolated = isolated_url.render_as_string(hide_password=False)
                upgrade(isolated)
                yield isolated
            finally:
                with admin.begin() as conn:
                    conn.execute(DropSchema(name, cascade=True))
        finally:
            admin.dispose()

    return open_prefix


@pytest.fixture
def isolated_providers() -> Iterator[None]:
    """Keep lazy sync imports from masking the import-only CLI contract."""
    prefixes = ("trading_analysis.data.providers", "trading_analysis.services.syncing")
    previous = set(sys.modules)
    yield
    for name in sorted(sys.modules.keys() - previous, reverse=True):
        if any(name == prefix or name.startswith(f"{prefix}.") for prefix in prefixes):
            module = sys.modules.pop(name)
            parent, _, child = name.rpartition(".")
            if getattr(sys.modules.get(parent), child, None) is module:
                delattr(sys.modules[parent], child)
