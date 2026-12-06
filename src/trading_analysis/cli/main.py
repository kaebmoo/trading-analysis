"""Run application services from the command line."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Never, TextIO

from trading_analysis.cli import data
from trading_analysis.core.errors import TradingAnalysisError
from trading_analysis.core.settings import load_settings
from trading_analysis.services.migrations import migrate_database

if TYPE_CHECKING:
    from _typeshed import SupportsWrite


def _parse_args(argv: Sequence[str], stdout: TextIO, stderr: TextIO) -> argparse.Namespace:
    class Parser(argparse.ArgumentParser):
        def print_help(self, file: SupportsWrite[str] | None = None) -> None:
            super().print_help(stdout if file is None else file)

        def error(self, message: str) -> Never:
            # Argparse's default diagnostic can repeat arbitrary input values.
            self.print_usage(stderr)
            self.exit(2, None)

    parser = Parser(prog="trading-analysis", allow_abbrev=False)
    parser.add_argument("--env-file", type=Path, metavar="PATH", help="load settings from PATH")
    groups = parser.add_subparsers(required=True)
    db = groups.add_parser("db", help="manage the database")
    commands = db.add_subparsers(required=True)
    commands.add_parser("migrate", help="upgrade the database to the latest revision")
    data_group = groups.add_parser("data", help="manage local market data")
    data_commands = data_group.add_subparsers(required=True)
    import_command = data_commands.add_parser(
        "import", help="import or preview a local CSV", allow_abbrev=False
    )
    data.add_import_arguments(import_command)
    import_command.set_defaults(data_import=True)
    return parser.parse_args(argv)


def main(
    argv: Sequence[str] | None = None,
    *,
    environ: Mapping[str, str] | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Run the command and return its process exit code."""
    stdout = sys.stdout if stdout is None else stdout
    stderr = sys.stderr if stderr is None else stderr
    try:
        try:
            args = _parse_args(sys.argv[1:] if argv is None else argv, stdout, stderr)
        except SystemExit as error:
            if error.code == 0:
                return 0
            print("error: invalid arguments", file=stderr)
            return 2
        settings = load_settings(os.environ if environ is None else environ, args.env_file)
        if getattr(args, "data_import", False):
            data.run_import(settings, args, stdout)
            return 0
        outcome = migrate_database(settings)
        suffix = "" if outcome.changed else " (no change)"
        print(
            f"db migrate: {outcome.previous_revision or 'empty'} -> {outcome.current_revision}"
            f"{suffix}",
            file=stdout,
        )
    except TradingAnalysisError as error:
        print(f"error: {error.code}: {error}", file=stderr)
        return error.exit_code
    except Exception:
        print("error: INTERNAL_ERROR: unexpected failure", file=stderr)
        return 1
    return 0
