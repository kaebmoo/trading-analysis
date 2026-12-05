"""Validated offline deployment settings for Phase 1."""

import re
from collections.abc import Mapping
from pathlib import Path

from pydantic import BaseModel, Field, SecretStr, ValidationError, ValidationInfo, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from trading_analysis.core.errors import ConfigurationError

_ENV_PREFIX = "TRADING_ANALYSIS_"
_TEST_POSTGRES_URL = "TRADING_ANALYSIS_TEST_POSTGRES_URL"
_AUDIT_ROOT = Path(".private/audit")


class Settings(BaseSettings):
    """Immutable Phase 1 settings with local defaults and opt-in providers."""

    model_config = SettingsConfigDict(
        env_prefix=_ENV_PREFIX, extra="forbid", frozen=True, hide_input_in_errors=True
    )
    database_url: str = Field(
        "sqlite:///trading_analysis.db", description="Local SQLite URL", repr=False
    )
    csv_import_enabled: bool = Field(True, description="Enable local CSV import")
    external_providers_enabled: bool = Field(False, description="Opt in to external providers")
    provider_api_key: SecretStr | None = Field(None, description="Optional external provider key")
    csv_max_bytes: int = Field(
        10485760, ge=1, le=104857600, strict=True, description="CSV byte limit"
    )
    csv_max_rows: int = Field(100000, ge=1, le=1000000, strict=True, description="CSV row limit")
    rights_audit_log: Path = Field(
        _AUDIT_ROOT / "rights.jsonl", description="Project-relative private audit log path"
    )
    rights_grants_file: Path = Field(
        Path(".private/rights/grants.json"), description="Project-relative private grants path"
    )
    rights_audit_enabled: bool = Field(
        True, description="Enable the project-local rights audit log"
    )

    def __init__(self, **values: object) -> None:
        """Validate explicit values without invoking the default settings sources."""
        BaseModel.__init__(self, **values)

    @field_validator("database_url")
    @classmethod
    def _check_database_scheme(cls, value: str) -> str:
        if not value.startswith(("sqlite:///", "postgresql+psycopg://")):
            raise ValueError("unsupported database scheme")
        return value

    @field_validator("provider_api_key")
    @classmethod
    def _check_provider_key(cls, value: SecretStr | None, info: ValidationInfo) -> SecretStr | None:
        if value is not None and not value.get_secret_value().strip():
            value = None
        if value is None and info.data.get("external_providers_enabled"):
            raise ValueError("external providers require a key")
        return value

    @field_validator("csv_max_bytes", "csv_max_rows", mode="before")
    @classmethod
    def _parse_integer(cls, value: object) -> object:
        if isinstance(value, str) and re.fullmatch(r"[+-]?[0-9]+", value.strip()):
            return int(value)
        return value

    @field_validator("rights_audit_log")
    @classmethod
    def _check_audit_path(cls, value: Path) -> Path:
        if value == _AUDIT_ROOT or not value.is_relative_to(_AUDIT_ROOT) or ".." in value.parts:
            raise ValueError("expected a path inside the private audit directory")
        return value

    @field_validator("rights_grants_file")
    @classmethod
    def _check_grants_path(cls, value: Path) -> Path:
        root = Path(".private/rights")
        if value == root or not value.is_relative_to(root) or ".." in value.parts:
            raise ValueError("expected a path inside the private rights directory")
        return value

    @property
    def external_connections_allowed(self) -> bool:
        """Return whether the operator opted in and supplied a provider key."""
        return self.external_providers_enabled and self.provider_api_key is not None


def _read_env_file(path: Path) -> dict[str, str]:
    """Read literal assignments and whole-line comments without interpolation."""
    try:
        contents = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError):
        raise ConfigurationError("env_file (read_error)") from None

    values = {}
    for line in contents.splitlines():
        key, separator, value = line.strip().removeprefix("export ").partition("=")
        key = key.strip()
        if not key.startswith(_ENV_PREFIX) or key == _TEST_POSTGRES_URL:
            continue
        if not separator:
            raise ConfigurationError("env_file (invalid_assignment)")
        value = value.strip()
        if value.startswith(("'", '"')):
            if len(value) < 2 or value[-1] != value[0]:
                raise ConfigurationError("env_file (invalid_assignment)")
            value = value[1:-1]
        values[key] = value
    return values


def load_settings(environ: Mapping[str, str], env_file: Path | None = None) -> Settings:
    """Validate the injected environment over an optional literal assignment file."""
    entries = _read_env_file(env_file) if env_file is not None else {}
    entries.update(environ)
    fields = {f"{_ENV_PREFIX}{name.upper()}": name for name in Settings.model_fields}
    values = {}
    for key, value in entries.items():
        if not key.startswith(_ENV_PREFIX) or key == _TEST_POSTGRES_URL:
            continue
        if key not in fields:
            raise ConfigurationError("settings (unknown_setting)")
        values[fields[key]] = value

    try:
        return Settings(**values)
    except ValidationError as error:
        issues = [
            f"{'.'.join(map(str, issue['loc']))} ({issue['type']})"
            for issue in error.errors(include_input=False, include_context=False, include_url=False)
        ]
    raise ConfigurationError("; ".join(issues))
