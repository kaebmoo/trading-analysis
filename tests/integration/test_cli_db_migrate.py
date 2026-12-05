"""TC-004e local migration, repeatability and safe CLI exit codes."""

import json
import subprocess
import sys
from collections.abc import Iterator, Mapping, Sequence
from hashlib import sha256
from io import StringIO
from pathlib import Path
from typing import Never

import pytest
import sqlalchemy as sa
from alembic.migration import MigrationContext
from sqlalchemy.exc import OperationalError

from trading_analysis.cli import main as cli
from trading_analysis.core.settings import Settings
from trading_analysis.database import migrations
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.schema import instruments

DATABASE_URL = "TRADING_ANALYSIS_DATABASE_URL"
PROVIDER_KEY = "TRADING_ANALYSIS_PROVIDER_API_KEY"
PROVIDER_CANARY = "provider-canary-do-not-print"
MIGRATE = ("db", "migrate")
INITIAL = "db migrate: empty -> 0002\n"
UNCHANGED = "db migrate: 0002 -> 0002 (no change)\n"
INTERNAL_ERROR = "error: INTERNAL_ERROR: unexpected failure\n"


@pytest.fixture(scope="module", autouse=True)
def no_database_in_repository_root() -> Iterator[None]:
    yield
    assert not list(Path(__file__).resolve().parents[2].glob("*.db"))


def _run(
    argv: Sequence[str], url: str, *, overrides: Mapping[str, str] | None = None
) -> tuple[int, str, str]:
    environ = {DATABASE_URL: url, PROVIDER_KEY: PROVIDER_CANARY}
    if overrides is not None:
        environ.update(overrides)
    stdout, stderr = StringIO(), StringIO()
    status = cli.main(argv, environ=environ, stdout=stdout, stderr=stderr)
    out, err = stdout.getvalue(), stderr.getvalue()
    assert url not in out and url not in err
    assert PROVIDER_CANARY not in out and PROVIDER_CANARY not in err
    return status, out, err


def _digest(engine: sa.Engine) -> str:
    with engine.connect() as conn:
        inspector = sa.inspect(conn)
        metadata = sa.MetaData()
        tables = {}
        for name in sorted(inspector.get_table_names()):
            table = sa.Table(name, metadata, autoload_with=conn)
            tables[name] = {
                "columns": inspector.get_columns(name),
                "primary_key": inspector.get_pk_constraint(name),
                "checks": sorted(
                    str(check["name"]) for check in inspector.get_check_constraints(name)
                ),
                "unique_keys": sorted(
                    str(key["name"]) for key in inspector.get_unique_constraints(name)
                ),
                "foreign_keys": sorted(
                    str(key["name"]) for key in inspector.get_foreign_keys(name)
                ),
                "indexes": sorted(str(index["name"]) for index in inspector.get_indexes(name)),
                "rows": [
                    tuple(row)
                    for row in conn.execute(sa.select(table).order_by(*table.primary_key.columns))
                ],
            }
        revision = MigrationContext.configure(conn).get_current_revision()
    payload = json.dumps({"revision": revision, "tables": tables}, sort_keys=True, default=str)
    return sha256(payload.encode()).hexdigest()


def test_tc_004e_repeat_migration(
    database_url: str, tmp_path: Path, registry_rows: dict[sa.Table, dict[str, object]]
) -> None:
    engine = create_engine_for_url(database_url)
    instrument = registry_rows[instruments]
    try:
        assert sa.inspect(engine).get_table_names() == []
        assert _run(MIGRATE, database_url) == (0, INITIAL, "")
        with engine.begin() as conn:
            conn.execute(instruments.insert(), instrument)
        before = _digest(engine)
        assert _run(MIGRATE, database_url) == (0, UNCHANGED, "")
        assert _digest(engine) == before
        with engine.connect() as conn:
            assert conn.execute(sa.select(instruments)).mappings().one() == instrument
    finally:
        engine.dispose()

    url = sa.make_url(database_url)
    if url.get_backend_name() == "sqlite":
        result = subprocess.run(
            [sys.executable, "-m", "trading_analysis", *MIGRATE],
            env={DATABASE_URL: database_url},
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
        )
        assert (result.returncode, result.stdout, result.stderr) == (0, UNCHANGED, "")
        assert list(tmp_path.iterdir()) == [Path(str(url.database))]


def test_tc_004e_console_script(tmp_path: Path) -> None:
    script = Path(sys.executable).with_name("trading-analysis")
    if not script.is_file():
        pytest.skip("Console script absent. Re-sync the environment after adding the entry point.")

    database = tmp_path / "smoke.db"
    for args, expected in ((MIGRATE, INITIAL), (MIGRATE, UNCHANGED), (("nope",), "")):
        result = subprocess.run(
            [str(script), *args],
            env={DATABASE_URL: f"sqlite:///{database}"},
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.stdout == expected
        if args == MIGRATE:
            assert result.returncode == 0 and result.stderr == ""
        else:
            assert result.returncode == 2 and "error:" in result.stderr
    assert list(tmp_path.iterdir()) == [database]


@pytest.mark.parametrize(
    "argv, overrides",
    [
        pytest.param([], {}, id="no-arguments"),
        pytest.param(["nope"], {}, id="unknown-command"),
        pytest.param(["db"], {}, id="missing-subcommand"),
        pytest.param([*MIGRATE, "--unknown"], {}, id="unknown-option"),
        pytest.param([*MIGRATE, PROVIDER_CANARY], {}, id="unrecognized-secret"),
        pytest.param(MIGRATE, {DATABASE_URL: "mysql://x"}, id="invalid-url"),
        pytest.param(MIGRATE, {"TRADING_ANALYSIS_UNKNOWN": PROVIDER_CANARY}, id="unknown-setting"),
    ],
)
def test_tc_004e_invalid_input(
    argv: Sequence[str], overrides: Mapping[str, str], tmp_path: Path
) -> None:
    url = overrides.get(DATABASE_URL, f"sqlite:///{tmp_path / 'unused.db'}")
    status, out, err = _run(argv, url, overrides=overrides)
    assert status == 2 and out == "" and "error:" in err
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("argv", [(), ("db",), MIGRATE])
def test_tc_004e_help(argv: tuple[str, ...], tmp_path: Path) -> None:
    status, out, err = _run([*argv, "--help"], f"sqlite:///{tmp_path / 'unused.db'}")
    assert status == 0 and out.startswith("usage: trading-analysis") and err == ""
    assert list(tmp_path.iterdir()) == []


def test_tc_004e_unavailable(tmp_path: Path) -> None:
    missing = tmp_path / "missing" / "dir" / "x.db"
    status, out, err = _run(MIGRATE, f"sqlite:///{missing}")
    assert (status, out, err) == (
        4,
        "",
        "error: UNAVAILABLE: Could not connect to the configured database\n",
    )
    assert str(missing) not in err and list(tmp_path.iterdir()) == []


def test_tc_004e_unexpected_failure(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def fail(settings: Settings) -> Never:
        raise RuntimeError(f"boom {PROVIDER_CANARY} {settings.database_url}")

    monkeypatch.setattr(cli, "migrate_database", fail)
    url = f"sqlite:///{tmp_path / 'unused.db'}"
    assert _run(MIGRATE, url) == (1, "", INTERNAL_ERROR)


@pytest.mark.parametrize("statement", ["synthetic statement", None], ids=["statement", "commit"])
def test_tc_004e_migration_failure(
    statement: str | None, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def fail(url: str) -> Never:
        raise OperationalError(statement, None, RuntimeError(f"{PROVIDER_CANARY} {url}"))

    monkeypatch.setattr(migrations, "upgrade", fail)
    assert _run(MIGRATE, f"sqlite:///{tmp_path / 'registry.db'}") == (1, "", INTERNAL_ERROR)


def test_tc_004e_env_file(
    database_url: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    env_file = tmp_path / ".env"
    env_file.write_text(f"{DATABASE_URL}={database_url}\n", encoding="utf-8")
    stdout, stderr = StringIO(), StringIO()
    status = cli.main(
        ["--env-file", str(env_file), *MIGRATE],
        environ={PROVIDER_KEY: PROVIDER_CANARY},
        stdout=stdout,
        stderr=stderr,
    )
    assert (status, stdout.getvalue(), stderr.getvalue()) == (0, INITIAL, "")

    env_file.write_text(f"TRADING_ANALYSIS_UNKNOWN={PROVIDER_CANARY}\n", encoding="utf-8")
    assert _run(MIGRATE, database_url) == (0, UNCHANGED, "")


def test_tc_004e_missing_env_file(tmp_path: Path) -> None:
    missing = tmp_path / "missing.env"
    status, out, err = _run(
        ["--env-file", str(missing), *MIGRATE], f"sqlite:///{tmp_path / 'unused.db'}"
    )
    assert (status, out, err) == (2, "", "error: INVALID_CONFIGURATION: env_file (read_error)\n")
    assert list(tmp_path.iterdir()) == []
