"""TC-004c acceptance tests for Phase 1 settings."""

import re
from pathlib import Path

import pytest
from pydantic import SecretStr, ValidationError

from trading_analysis.core.errors import ConfigurationError, TradingAnalysisError
from trading_analysis.core.settings import load_settings

EXAMPLE = Path(__file__).resolve().parents[2] / ".env.example"
PREFIX = "TRADING_ANALYSIS_"


@pytest.mark.parametrize("env_file", [None, EXAMPLE], ids=["no-file", "example-file"])
def test_tc_004c_offline_defaults(env_file: Path | None) -> None:
    settings = load_settings({}, env_file)
    assert settings.database_url == "sqlite:///trading_analysis.db"
    assert settings.csv_import_enabled is True
    assert settings.external_providers_enabled is False
    assert settings.provider_api_key is None
    assert settings.external_connections_allowed is False
    assert settings.csv_max_bytes == 10485760
    assert settings.csv_max_rows == 100000
    assert settings.rights_audit_log == Path(".private/audit/rights.jsonl")
    assert settings.rights_grants_file == Path(".private/rights/grants.json")
    assert settings.rights_audit_enabled is True


def _has_example_token(lines: list[str]) -> bool:
    return any(
        re.search(r"[A-Za-z0-9+=_-]{20,}", line.partition("=")[2])
        for line in lines
        if not line.lstrip().startswith("#")
    )


def test_tc_004c_example_contains_only_documented_defaults() -> None:
    contents = EXAMPLE.read_text(encoding="utf-8")
    lines = [line for line in contents.splitlines() if line.strip()]
    comments, assignments = lines[::2], lines[1::2]
    assert len(comments) == len(assignments) == 9
    assert all(line.startswith("# ") for line in comments)
    assert assignments == [
        "TRADING_ANALYSIS_DATABASE_URL=sqlite:///trading_analysis.db",
        "TRADING_ANALYSIS_CSV_IMPORT_ENABLED=true",
        "TRADING_ANALYSIS_EXTERNAL_PROVIDERS_ENABLED=false",
        "TRADING_ANALYSIS_PROVIDER_API_KEY=",
        "TRADING_ANALYSIS_CSV_MAX_BYTES=10485760",
        "TRADING_ANALYSIS_CSV_MAX_ROWS=100000",
        "TRADING_ANALYSIS_RIGHTS_AUDIT_LOG=.private/audit/rights.jsonl",
        "TRADING_ANALYSIS_RIGHTS_GRANTS_FILE=.private/rights/grants.json",
        "TRADING_ANALYSIS_RIGHTS_AUDIT_ENABLED=true",
    ]
    assert not _has_example_token(assignments)


def test_tc_004c_token_scan_detects_planted_secret() -> None:
    planted = "TRADING_ANALYSIS_PROVIDER_API_KEY=" + "a1" * 12
    assert _has_example_token([planted])
    assert not _has_example_token(EXAMPLE.read_text(encoding="utf-8").splitlines())


@pytest.mark.parametrize("in_file", [False, True])
def test_tc_004c_rejects_unknown_prefixed_keys(in_file: bool, tmp_path: Path) -> None:
    key = "TRADING_ANALYSIS_NOPE"
    env_file = None
    environ = {key: "1"}
    if in_file:
        env_file = tmp_path / ".env"
        env_file.write_text(f"{key}=1\n", encoding="utf-8")
        environ = {}
    with pytest.raises(ConfigurationError, match="unknown_setting") as failure:
        load_settings(environ, env_file)
    assert isinstance(failure.value, TradingAnalysisError)
    assert failure.value.code == "INVALID_CONFIGURATION"
    assert failure.value.exit_code == 2


def test_tc_004c_ignores_unrelated_and_reserved_keys(tmp_path: Path) -> None:
    values = {"CSV_MAX_ROWS": "1", "TRADING_ANALYSIS_TEST_POSTGRES_URL": "invalid"}
    env_file = tmp_path / ".env"
    env_file.write_text(
        "".join(f"{key}={value}\n" for key, value in values.items()), encoding="utf-8"
    )
    assert load_settings(values, env_file).csv_max_rows == 100000


def test_tc_004c_loads_only_explicit_sources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("TRADING_ANALYSIS_CSV_MAX_ROWS", "7")
    env_file = Path(".env")
    env_file.write_text("TRADING_ANALYSIS_CSV_MAX_ROWS=8\n", encoding="utf-8")
    assert load_settings({}).csv_max_rows == 100000
    assert load_settings({}, env_file).csv_max_rows == 8
    assert load_settings({"TRADING_ANALYSIS_CSV_MAX_ROWS": "9"}, env_file).csv_max_rows == 9


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("CSV_MAX_BYTES", "0"),
        ("CSV_MAX_BYTES", "-1"),
        ("CSV_MAX_BYTES", "104857601"),
        ("CSV_MAX_BYTES", "invalid"),
        ("CSV_MAX_BYTES", "1.0"),
        ("CSV_MAX_ROWS", "0"),
        ("CSV_MAX_ROWS", "-1"),
        ("CSV_MAX_ROWS", "1000001"),
        ("CSV_MAX_ROWS", "invalid"),
        ("CSV_MAX_ROWS", "1.5"),
        ("DATABASE_URL", "mysql://localhost/trading_analysis"),
        ("RIGHTS_AUDIT_LOG", "/tmp/rights.jsonl"),
        ("RIGHTS_AUDIT_LOG", ".private/audit/inside/../rights.jsonl"),
        ("RIGHTS_AUDIT_LOG", ".private/audit-other/rights.jsonl"),
        ("RIGHTS_AUDIT_LOG", ".private/audit"),
        ("RIGHTS_GRANTS_FILE", "/tmp/grants.json"),
        ("RIGHTS_GRANTS_FILE", ".private/rights/nested/../grants.json"),
        ("RIGHTS_GRANTS_FILE", ".private/rights-other/grants.json"),
        ("RIGHTS_GRANTS_FILE", ".private/rights"),
    ],
)
def test_tc_004c_rejects_invalid_values(name: str, value: str) -> None:
    with pytest.raises(ConfigurationError, match=name.lower()):
        load_settings({PREFIX + name: value})


@pytest.mark.parametrize(("byte_limit", "row_limit"), [(1, 1), (104857600, 1000000)])
def test_tc_004c_accepts_inclusive_limits(byte_limit: int, row_limit: int) -> None:
    settings = load_settings(
        {
            "TRADING_ANALYSIS_CSV_MAX_BYTES": str(byte_limit),
            "TRADING_ANALYSIS_CSV_MAX_ROWS": str(row_limit),
        }
    )
    assert settings.csv_max_bytes == byte_limit
    assert settings.csv_max_rows == row_limit


def test_tc_004c_accepts_postgresql_and_normalizes_audit_path() -> None:
    settings = load_settings(
        {
            "TRADING_ANALYSIS_DATABASE_URL": "postgresql+psycopg://localhost/trading_analysis",
            "TRADING_ANALYSIS_RIGHTS_AUDIT_LOG": "./.private/audit//nested/rights.jsonl",
        }
    )
    assert settings.database_url == "postgresql+psycopg://localhost/trading_analysis"
    assert settings.rights_audit_log == Path(".private/audit/nested/rights.jsonl")


def test_tc_004c_normalizes_grants_path() -> None:
    settings = load_settings(
        {PREFIX + "RIGHTS_GRANTS_FILE": "./.private/rights//nested/grants.json"}
    )
    assert settings.rights_grants_file == Path(".private/rights/nested/grants.json")


@pytest.mark.parametrize("key", [None, "", " "])
def test_tc_004c_external_providers_require_nonempty_key(key: str | None) -> None:
    values = {"TRADING_ANALYSIS_EXTERNAL_PROVIDERS_ENABLED": "true"}
    if key is not None:
        values["TRADING_ANALYSIS_PROVIDER_API_KEY"] = key
    with pytest.raises(ConfigurationError, match="provider_api_key"):
        load_settings(values)


def test_tc_004c_external_connections_require_explicit_opt_in() -> None:
    values = {"TRADING_ANALYSIS_PROVIDER_API_KEY": "example"}
    assert load_settings(values).external_connections_allowed is False
    values["TRADING_ANALYSIS_EXTERNAL_PROVIDERS_ENABLED"] = "true"
    assert load_settings(values).external_connections_allowed is True


def test_tc_004c_masks_key_and_sanitizes_validation_errors() -> None:
    sentinel = "sentinel-key-for-test"
    values = {"TRADING_ANALYSIS_PROVIDER_API_KEY": sentinel}
    settings = load_settings(values)
    assert isinstance(settings.provider_api_key, SecretStr)
    assert settings.provider_api_key.get_secret_value() == sentinel
    assert sentinel not in repr(settings)
    assert sentinel not in str(settings)
    with pytest.raises(ConfigurationError) as failure:
        load_settings({**values, "TRADING_ANALYSIS_CSV_MAX_ROWS": sentinel})
    assert str(failure.value) == "csv_max_rows (int_type)"
    assert sentinel not in str(failure.value)


def test_tc_004c_settings_are_frozen() -> None:
    settings = load_settings({})
    with pytest.raises(ValidationError, match="frozen_instance"):
        settings.csv_import_enabled = False


def test_tc_004c_rights_audit_accepts_false() -> None:
    assert load_settings({PREFIX + "RIGHTS_AUDIT_ENABLED": "false"}).rights_audit_enabled is False


def test_tc_004c_rights_audit_rejects_maybe() -> None:
    with pytest.raises(ConfigurationError, match="rights_audit_enabled"):
        load_settings({PREFIX + "RIGHTS_AUDIT_ENABLED": "maybe"})
