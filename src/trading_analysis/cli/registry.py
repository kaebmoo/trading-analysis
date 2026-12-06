"""Register and list local profile, instrument and series metadata."""

import json
from argparse import ArgumentParser, Namespace
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Never, TextIO

from trading_analysis.cli.data import engine_at_head
from trading_analysis.core.clock import system_clock
from trading_analysis.core.errors import InvalidInputError
from trading_analysis.core.settings import Settings
from trading_analysis.data.importers.csv_parser import CsvFileError, read_bounded_file
from trading_analysis.database.types import StorageDomainError
from trading_analysis.domain.registry import SeriesDefinition
from trading_analysis.domain.sessions import UnknownProfileError
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService


def _decimal(value: str) -> Decimal:
    try:
        return Decimal(value)
    except InvalidOperation:
        raise ValueError("Expected a decimal") from None


def add_commands(group: ArgumentParser) -> None:
    """Define the six registry commands under the top-level parser."""
    commands = group.add_subparsers(dest="registry_command", required=True)
    profile = commands.add_parser(
        "profile-add", allow_abbrev=False, help="register a session profile"
    )
    for flag in ("--name", "--version", "--timezone", "--verification"):
        profile.add_argument(flag, required=True)
    profile.add_argument("--rules-file", type=Path, required=True)
    profile.add_argument("--grace-seconds", type=int, required=True)

    instrument = commands.add_parser(
        "instrument-add", allow_abbrev=False, help="register a disabled instrument"
    )
    for flag in (
        "--key",
        "--symbol",
        "--asset-class",
        "--venue",
        "--base",
        "--quote",
        "--price-unit",
    ):
        instrument.add_argument(flag, required=True)
    instrument.add_argument("--display-scale", type=int, required=True)
    instrument.add_argument("--tick-size", type=_decimal)
    for action in ("enable", "disable"):
        toggle = commands.add_parser(
            f"instrument-{action}", allow_abbrev=False, help=f"{action} an instrument"
        )
        toggle.add_argument("--key", required=True)

    series = commands.add_parser("series-add", allow_abbrev=False, help="register a series")
    for flag in (
        "--instrument",
        "--profile-name",
        "--profile-version",
        "--rights-profile",
        "--provider",
        "--provider-symbol",
        "--quote-basis",
        "--adjustment",
        "--price-unit",
    ):
        series.add_argument(flag, required=True)
    series.add_argument("--volume-unit")
    series.add_argument("--capabilities-file", type=Path, required=True)
    commands.add_parser("list", allow_abbrev=False, help="list profiles, instruments and series")


def _reject_constant(value: str) -> Never:
    raise ValueError("Expected a JSON value")


def _json_object(path: Path) -> dict[str, object]:
    message = "Expected a regular UTF-8 JSON object file of at most 65536 bytes"
    try:
        payload, _ = read_bounded_file(path, max_bytes=65536)
        value = json.loads(payload.decode("utf-8"), parse_constant=_reject_constant)
    except (CsvFileError, ValueError, RecursionError):
        raise InvalidInputError(message) from None
    if not isinstance(value, dict):
        raise InvalidInputError(message)
    return value


def _line(*fields: object) -> str:
    """Keep labels containing line breaks or control characters on one output line."""
    return " ".join(value if value.isprintable() else ascii(value) for value in map(str, fields))


def _listing(profiles: ProfileService, registry: RegistryService) -> str:
    lines = ["profiles:"]
    lines.extend(_line(*row) for row in profiles.list_profiles())
    lines.append("instruments:")
    lines.extend(
        _line(key, symbol, "enabled" if enabled else "disabled", instrument_id)
        for key, symbol, enabled, instrument_id in registry.list_instruments()
    )
    lines.append("series:")
    lines.extend(_line(*row) for row in registry.list_series())
    return "\n".join(lines)


def run_registry(settings: Settings, args: Namespace, stdout: TextIO) -> None:
    """Run one registry operation and print its completed result."""
    with engine_at_head(settings) as engine:
        profiles = ProfileService(engine, clock=system_clock)
        registry = RegistryService(engine)
        command = args.registry_command
        prefix = f"registry {command}:"
        if command == "profile-add":
            profile = profiles.register_profile(
                args.name,
                args.version,
                args.timezone,
                _json_object(args.rules_file),
                args.grace_seconds,
                args.verification,
            )
            result = _line(prefix, "registered", profile.name, profile.version, "id", profile.id)
        elif command == "instrument-add":
            instrument = registry.register_instrument(
                public_key=args.key,
                symbol=args.symbol,
                asset_class=args.asset_class,
                venue=args.venue,
                base=args.base,
                quote=args.quote,
                price_unit=args.price_unit,
                display_scale=args.display_scale,
                tick_size=args.tick_size,
            )
            result = _line(prefix, "registered", instrument.public_key, "id", instrument.id)
        elif command in ("instrument-enable", "instrument-disable"):
            enabled = command == "instrument-enable"
            registry.set_instrument_enabled(args.key, enabled)
            result = _line(prefix, "enabled" if enabled else "disabled", args.key)
        elif command == "series-add":
            try:
                edition = profiles.find_profile(args.profile_name, args.profile_version)
            except StorageDomainError:
                raise InvalidInputError("Invalid session profile identifier") from None
            if edition is None:
                raise UnknownProfileError(
                    "No session profile matches the requested name and version"
                )
            definition = SeriesDefinition(
                provider=args.provider,
                provider_symbol=args.provider_symbol,
                quote_basis=args.quote_basis,
                adjustment=args.adjustment,
                price_unit=args.price_unit,
                volume_unit=args.volume_unit,
                capabilities=_json_object(args.capabilities_file),
            )
            series = registry.register_series(
                args.instrument, edition.id, definition, args.rights_profile
            )
            result = _line(prefix, "registered", "id", series.id)
        else:
            result = _listing(profiles, registry)
    print(result, file=stdout)
