"""Isolated database fixtures for migration and storage tests."""

import os
from collections.abc import Iterator
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import URL, make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.schema import CreateSchema, DropSchema

from trading_analysis.core.errors import ConfigurationError
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.migrations import upgrade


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
