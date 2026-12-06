"""Wire local CSV imports to the guarded market data service."""

from argparse import ArgumentParser, Namespace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import TextIO
from uuid import UUID

from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy.exc import InterfaceError, OperationalError

from trading_analysis.core.clock import system_clock
from trading_analysis.core.errors import (
    ConfigurationError,
    InvalidInputError,
    SchemaNotReadyError,
    UnavailableError,
)
from trading_analysis.core.settings import Settings
from trading_analysis.data.importers.csv_parser import read_bounded_file
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.database.migrations import _config
from trading_analysis.domain.revisions import CorrectionAuthority
from trading_analysis.domain.rights import DestinationClass
from trading_analysis.services.audit_log import JsonlAuditLog
from trading_analysis.services.csv_import import CsvImportRequest, CsvImportService
from trading_analysis.services.guarded import GuardedMarketData
from trading_analysis.services.importing import Preview, Receipt
from trading_analysis.services.market_query import MarketQueryService
from trading_analysis.services.registry import RegistryService
from trading_analysis.services.rights import Authorization, FileGrantSource, RightsService


def _capture(value: str) -> datetime:
    instant = datetime.fromisoformat(value)
    if instant.utcoffset() != timedelta(0):
        raise ValueError("expected a UTC timestamp")
    return instant.astimezone(UTC)


def _correction(value: str) -> tuple[date, CorrectionAuthority]:
    label, reference, reason = value.split(":")
    day = date.fromisoformat(label)
    if day.isoformat() != label:
        raise ValueError("expected YYYY-MM-DD")
    return day, CorrectionAuthority(reference, reason)


def add_import_arguments(parser: ArgumentParser) -> None:
    """Register the local import command's arguments."""
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--provider")
    parser.add_argument("--series-id", type=UUID)
    parser.add_argument("--actor", default="owner")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true")
    mode.add_argument("--expected-generation", type=int, metavar="N")
    parser.add_argument("--allow-zero-range", action="store_true")
    parser.add_argument("--captured-at", type=_capture, metavar="ISO-8601-UTC")
    parser.add_argument("--capture-trusted", action="store_true")
    parser.add_argument("--signer", metavar="REFERENCE")
    parser.add_argument("--vintage", metavar="TEXT")
    parser.add_argument(
        "--correction",
        type=_correction,
        action="append",
        default=[],
        metavar="YYYY-MM-DD:REFERENCE:REASON_CODE",
    )


def _summary(result: Receipt | Preview) -> str:
    counts = result.counts
    if isinstance(result, Receipt):
        replay = " (replay)" if result.replay else ""
        lines = [
            f"data import: {result.status} generation {result.generation}{replay}",
            f"receipt: {result.id}",
        ]
    else:
        replay = " (already imported)" if result.replay else ""
        lines = [f"data import preview: {result.status} at generation {result.generation}{replay}"]
    bounds = "none"
    if counts.first_end is not None and counts.last_end is not None:
        first, last = (
            end.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
            for end in (counts.first_end, counts.last_end)
        )
        bounds = f"{first} .. {last}"
    lines.extend(
        (
            f"source: {result.source_name} sha256 {result.checksum}",
            f"rows: original={counts.original} valid={counts.valid} rejected={counts.rejected} "
            f"duplicates={counts.duplicates} inserted={counts.inserted} updated={counts.updated} "
            f"unchanged={counts.unchanged}",
            f"range: {bounds}",
        )
    )
    lines.extend(
        f"issue: {i.location} {i.rule} {i.severity} {i.disposition}" for i in result.issues
    )
    return "\n".join(lines) + "\n"


def run_import(settings: Settings, args: Namespace, stdout: TextIO) -> None:
    """Run a guarded import and display the authorized receipt summary."""
    if not settings.csv_import_enabled:
        raise ConfigurationError("CSV import is disabled")
    engine = create_engine_for_url(settings.database_url)
    try:
        try:
            connection = engine.connect()
        except (OperationalError, InterfaceError):
            raise UnavailableError("Could not connect to the configured database") from None
        with connection:
            heads = MigrationContext.configure(connection).get_current_heads()
        if set(heads) != set(
            ScriptDirectory.from_config(_config(settings.database_url)).get_heads()
        ):
            raise SchemaNotReadyError()
        series = RegistryService(engine).resolve_series(
            args.symbol, provider=args.provider, series_id=args.series_id
        )
        rights = RightsService(
            FileGrantSource(settings.rights_grants_file),
            JsonlAuditLog(
                Path.cwd(), settings.rights_audit_log, enabled=settings.rights_audit_enabled
            ),
            system_clock,
        )
        imports = CsvImportService(
            engine,
            clock=system_clock,
            max_bytes=settings.csv_max_bytes,
            max_rows=settings.csv_max_rows,
        )
        guarded = GuardedMarketData(engine, rights, imports, MarketQueryService(engine))
        destination = (
            DestinationClass.LOCAL_SESSION if stdout.isatty() else DestinationClass.LOCAL_FILE
        )

        def load() -> CsvImportRequest:
            corrections = dict(args.correction)
            if len(corrections) != len(args.correction):
                raise InvalidInputError("Multiple corrections for the same session")
            payload, name = read_bounded_file(args.file, max_bytes=settings.csv_max_bytes)
            return CsvImportRequest(
                series.series_id,
                payload,
                name,
                args.actor,
                None,
                allow_zero_range=args.allow_zero_range,
                corrections=corrections,
                captured_at=args.captured_at,
                capture_trusted=args.capture_trusted,
                signer_reference=args.signer,
                vintage=args.vintage,
                expected_generation=args.expected_generation,
            )

        result: Receipt | Preview
        authorization: Authorization | None
        if args.preview:
            result, authorization = guarded.preview_import(
                args.actor, series.series_id, destination, load
            )
        else:
            result, authorization = guarded.commit_import(
                args.actor, series.series_id, load, output=destination
            )
        if authorization is None:
            raise RuntimeError("Missing receipt display authorization")
        summary = _summary(result)
        rights.recheck(authorization)
        stdout.write(summary)
        if result.status == "REJECTED":
            raise InvalidInputError(
                next(issue.rule for issue in result.issues if issue.location == "FILE")
            )
    finally:
        engine.dispose()
