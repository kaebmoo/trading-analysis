"""TC-004f through the installed command's main entry point on isolated databases."""

import json
from collections.abc import Iterator
from dataclasses import replace
from decimal import Decimal
from io import StringIO
from pathlib import Path
from uuid import UUID

import pytest
import sqlalchemy as sa

from trading_analysis.cli.main import main
from trading_analysis.core.clock import system_clock
from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.migrations import upgrade
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService

from .conftest import row_count
from .test_cli_data_import import CAPTURE, DB, FIXTURE, GRANTS, LOG, SYMBOL, _grant
from .test_import_receipt import RULES
from .test_registry_resolver import FEED, SPOT

PROFILE = (
    "profile-add",
    "--name",
    "synthetic",
    "--version",
    "1",
    "--timezone",
    "UTC",
    "--verification",
    "VERIFIED",
    "--grace-seconds",
    "3600",
    "--rules-file",
    "rules.json",
)
INSTRUMENT = (
    "instrument-add",
    "--key",
    "SYNTH",
    "--symbol",
    SYMBOL,
    "--asset-class",
    "spot",
    "--venue",
    "synthetic",
    "--base",
    "SYNTH",
    "--quote",
    "USD",
    "--price-unit",
    "USD/ozt",
    "--display-scale",
    "2",
)
SERIES = (
    "series-add",
    "--instrument",
    "SYNTH",
    "--profile-name",
    "synthetic",
    "--profile-version",
    "1",
    "--rights-profile",
    "synthetic",
    "--provider",
    "synthetic-a",
    "--provider-symbol",
    "GOLD",
    "--quote-basis",
    "midpoint",
    "--adjustment",
    "raw",
    "--price-unit",
    "USD/ozt",
    "--capabilities-file",
    "capabilities.json",
)
ENABLE = ("instrument-enable", "--key", "SYNTH")
DISABLE = ("instrument-disable", "--key", "SYNTH")
REGISTRY_TABLES = (schema.session_profiles, schema.instruments, schema.series)
MARKET_TABLES = (
    schema.market_data,
    schema.market_data_revisions,
    schema.data_imports,
    schema.data_quality_issues,
)
JSON_ERROR = (
    "error: INVALID_INPUT: Expected a regular UTF-8 JSON object file of at most 65536 bytes\n"
)


def _run(*args: str) -> tuple[int, str, str]:
    out, err = StringIO(), StringIO()
    code = main(("--env-file", "registry.env", *args), environ={}, stdout=out, stderr=err)
    return code, out.getvalue(), err.getvalue()


@pytest.fixture
def database(
    database_url: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[sa.Engine]:
    monkeypatch.chdir(tmp_path)
    Path("registry.env").write_text(
        f"{DB}={database_url}\nTRADING_ANALYSIS_RIGHTS_GRANTS_FILE={GRANTS}\n"
        f"TRADING_ANALYSIS_RIGHTS_AUDIT_LOG={LOG}\n",
        encoding="utf-8",
    )
    Path("rules.json").write_text(json.dumps(RULES), encoding="utf-8")
    Path("capabilities.json").write_text(json.dumps(FEED.capabilities), encoding="utf-8")
    engine = create_engine_for_url(database_url)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def ready(database: sa.Engine) -> sa.Engine:
    assert _run("db", "migrate") == (0, "db migrate: empty -> 0002\n", "")
    return database


def _counts(engine: sa.Engine) -> tuple[int, ...]:
    return tuple(row_count(engine, table) for table in (*REGISTRY_TABLES, *MARKET_TABLES))


def _registered(command: tuple[str, ...], label: str) -> UUID:
    code, out, err = _run("registry", *command)
    assert (code, err) == (0, "")
    identifier = UUID(out.split()[-1])
    assert out == f"registry {command[0]}: registered {label}id {identifier}\n"
    return identifier


def _register_all() -> None:
    _registered(PROFILE, "synthetic 1 ")
    _registered(INSTRUMENT, "SYNTH ")
    _registered(SERIES, "")


def _rows(engine: sa.Engine) -> list[dict[str, object]]:
    with engine.connect() as conn:
        return [dict(conn.execute(sa.select(table)).mappings().one()) for table in REGISTRY_TABLES]


@pytest.mark.parametrize("optional", [False, True], ids=["defaults", "explicit"])
def test_tc_004f_service_equivalence_and_lifecycle(
    ready: sa.Engine, tmp_path: Path, optional: bool
) -> None:
    assert _run("registry", "list") == (0, "profiles:\ninstruments:\nseries:\n", "")
    profile_id = _registered(PROFILE, "synthetic 1 ")
    instrument_id = _registered(
        INSTRUMENT + (("--tick-size", "0.01") if optional else ()), "SYNTH "
    )
    series_id = _registered(SERIES + (("--volume-unit", "ticks") if optional else ()), "")
    listing = (
        f"profiles:\nsynthetic 1 UTC {profile_id}\ninstruments:\n"
        f"SYNTH {SYMBOL} disabled {instrument_id}\nseries:\n"
        f"{series_id} SYNTH synthetic-a midpoint synthetic 1 synthetic 0\n"
    )
    assert _run("registry", "list") == (0, listing, "")

    reference_url = f"sqlite:///{tmp_path / 'service-reference.db'}"
    upgrade(reference_url)
    reference = create_engine_for_url(reference_url)
    try:
        profile = ProfileService(reference, clock=system_clock).register_profile(
            "synthetic", "1", "UTC", RULES, 3600, "VERIFIED"
        )
        registry = RegistryService(reference)
        instrument = registry.register_instrument(
            **(
                SPOT
                | dict(
                    public_key="SYNTH",
                    symbol=SYMBOL,
                    base="SYNTH",
                    venue="synthetic",
                    tick_size=Decimal("0.01") if optional else None,
                )
            )
        )
        series = registry.register_series(
            "SYNTH",
            profile.id,
            replace(FEED, volume_unit="ticks" if optional else None),
            "synthetic",
        )
        actual, expected = _rows(ready), _rows(reference)
        for rows, ids in (
            (actual, (profile_id, instrument_id, series_id)),
            (expected, (profile.id, instrument.id, series.id)),
        ):
            assert tuple(row.pop("id") for row in rows) == ids
            rows[0].pop("available_at")
            assert rows[2].pop("instrument_id") == ids[1]
            assert rows[2].pop("profile_id") == ids[0]
        assert actual == expected
    finally:
        reference.dispose()

    assert _run("registry", *ENABLE) == (0, "registry instrument-enable: enabled SYNTH\n", "")
    assert _run("registry", "list") == (0, listing.replace(" disabled ", " enabled "), "")
    assert _run("registry", *DISABLE) == (0, "registry instrument-disable: disabled SYNTH\n", "")
    assert _run("registry", "list") == (0, listing, "")
    assert _counts(ready) == (1, 1, 1, 0, 0, 0, 0)
    assert not LOG.exists()


def test_tc_004f_list_order(ready: sa.Engine) -> None:
    # Register in reverse lexical order so insertion order cannot satisfy the check.
    entries = []
    for key in ("SYNTH-Z", "SYNTH-A"):
        profile = _registered((*PROFILE, "--name", key), f"{key} 1 ")
        instrument = _registered((*INSTRUMENT, "--key", key), f"{key} ")
        series = _registered((*SERIES, "--instrument", key, "--profile-name", key), "")
        entries.append(
            (
                f"{key} 1 UTC {profile}",
                f"{key} {SYMBOL} disabled {instrument}",
                f"{series} {key} synthetic-a midpoint {key} 1 synthetic 0",
            )
        )
    z, a = entries
    expected = "\n".join(
        ["profiles:", a[0], z[0], "instruments:", a[1], z[1], "series:", a[2], z[2], ""]
    )
    assert _run("registry", "list") == (0, expected, "")


def test_tc_004f_import_after_enable(ready: sa.Engine) -> None:
    _register_all()
    _grant()
    command = (
        "data",
        "import",
        "--symbol",
        SYMBOL,
        "--file",
        str(FIXTURE),
        *CAPTURE,
        "--allow-zero-range",
    )
    assert _run(*command) == (
        2,
        "",
        "error: INACTIVE_INSTRUMENT: The requested instrument is disabled\n"
        'hint: enable the instrument with "trading-analysis registry instrument-enable", '
        "then retry\n",
    )
    assert _counts(ready) == (1, 1, 1, 0, 0, 0, 0)
    assert _run("registry", *ENABLE)[0] == 0
    code, out, err = _run(*command)
    assert (code, err) == (0, "")
    assert "inserted=4 " in out
    assert row_count(ready, schema.market_data) == 4


@pytest.mark.parametrize(
    ("command", "code"),
    [
        (PROFILE, "DUPLICATE_PROFILE"),
        (INSTRUMENT, "DUPLICATE_REGISTRATION"),
        (SERIES, "DUPLICATE_REGISTRATION"),
    ],
    ids=["profile", "instrument", "series"],
)
def test_tc_004f_duplicate(ready: sa.Engine, command: tuple[str, ...], code: str) -> None:
    _register_all()
    status, out, err = _run("registry", *command)
    assert (status, out) == (2, "")
    assert err.startswith(f"error: {code}: ")
    assert _counts(ready) == (1, 1, 1, 0, 0, 0, 0)


@pytest.mark.parametrize("command", [PROFILE, SERIES], ids=["rules", "capabilities"])
@pytest.mark.parametrize(
    "bad_file",
    ["missing", "directory", "oversized", "malformed", "nonobject", "encoding", "nonfinite"],
)
def test_tc_004f_bad_json(
    ready: sa.Engine, tmp_path: Path, command: tuple[str, ...], bad_file: str
) -> None:
    if command == SERIES:
        _registered(PROFILE, "synthetic 1 ")
        _registered(INSTRUMENT, "SYNTH ")
    before = _counts(ready)
    path = tmp_path / "private-synthetic-file"
    if bad_file == "directory":
        path.mkdir()
    elif bad_file != "missing":
        contents = {
            "oversized": b"{}" + b" " * 65535,
            "malformed": b"private content",
            "nonobject": b'["private content"]',
            "encoding": b'{"x":"\xff"}',
            "nonfinite": b'{"x":NaN}',
        }
        path.write_bytes(contents[bad_file])
    assert _run("registry", *command[:-1], str(path)) == (2, "", JSON_ERROR)
    assert _counts(ready) == before


@pytest.mark.parametrize(
    ("command", "error"),
    [
        ((*PROFILE, "--timezone", "Secret/Nowhere"), "INVALID_PROFILE"),
        ((*PROFILE, "--grace-seconds", "-1"), "INVALID_PROFILE"),
        ((*INSTRUMENT, "--display-scale", "13"), "INVALID_REGISTRY_VALUE"),
        ((*INSTRUMENT, "--tick-size", "not-a-decimal"), "argparse"),
        (PROFILE[:-2], "argparse"),
        ((*PROFILE[:-2], "--rules-f", PROFILE[-1]), "argparse"),
    ],
    ids=["timezone", "grace", "scale", "tick", "missing-flag", "abbreviated-flag"],
)
def test_tc_004f_bad_arguments(ready: sa.Engine, command: tuple[str, ...], error: str) -> None:
    status, out, err = _run("registry", *command)
    assert (status, out) == (2, "")
    if error == "argparse":
        assert err.startswith(f"usage: trading-analysis registry {command[0]} ")
        assert err.endswith("error: invalid arguments\n")
    else:
        assert err.startswith(f"error: {error}: ")
    assert not any(
        text in err for text in ("rules.json", "Secret/Nowhere", "not-a-decimal", "weekdays")
    )
    assert _counts(ready) == (0,) * 7


@pytest.mark.parametrize(
    ("command", "code"),
    [
        ((*SERIES, "--instrument", "MISSING"), "UNKNOWN_SYMBOL"),
        ((*SERIES, "--profile-name", "MISSING"), "UNKNOWN_PROFILE"),
        ((*ENABLE, "--key", "MISSING"), "UNKNOWN_SYMBOL"),
        ((*DISABLE, "--key", "MISSING"), "UNKNOWN_SYMBOL"),
    ],
    ids=["instrument", "profile", "enable", "disable"],
)
def test_tc_004f_unknown_reference(ready: sa.Engine, command: tuple[str, ...], code: str) -> None:
    _registered(PROFILE, "synthetic 1 ")
    _registered(INSTRUMENT, "SYNTH ")
    status, out, err = _run("registry", *command)
    assert (status, out) == (2, "")
    assert err.startswith(f"error: {code}: ") and "MISSING" not in err
    assert _counts(ready) == (1, 1, 0, 0, 0, 0, 0)


@pytest.mark.parametrize(
    "command", [PROFILE, INSTRUMENT, SERIES, ENABLE, DISABLE, ("list",)], ids=lambda c: c[0]
)
def test_tc_004f_schema_not_ready(database: sa.Engine, command: tuple[str, ...]) -> None:
    status, out, err = _run("registry", *command)
    assert (status, out) == (4, "")
    assert err.startswith("error: SCHEMA_NOT_READY: ")
    assert sa.inspect(database).get_table_names() == []
