"""Display authorized daily or computed period bars as CSV."""

import csv
from argparse import ArgumentParser, Namespace
from datetime import UTC
from io import StringIO
from typing import TextIO
from uuid import UUID

from trading_analysis.cli.data import (
    engine_at_head,
    guarded_market_data,
    output_destination,
    session_date,
    utc_instant,
)
from trading_analysis.core.canonical import canonical_decimal
from trading_analysis.core.settings import Settings
from trading_analysis.services.market_query import DailyBar, DailyQuery
from trading_analysis.services.period_query import PeriodBar, PeriodQuery
from trading_analysis.services.registry import RegistryService

_BAR_FIELDS = ("timestamp", "open", "high", "low", "close", "volume", "is_final")


def add_arguments(parser: ArgumentParser) -> None:
    """Register the bar query and series selection arguments."""
    parser.set_defaults(data_show=True)
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--timeframe", choices=("1D", "1W", "1M"), required=True)
    parser.add_argument(
        "--start", type=session_date, metavar="YYYY-MM-DD", help="first session label"
    )
    parser.add_argument("--end", type=session_date, metavar="YYYY-MM-DD", help="last session label")
    parser.add_argument("--as-of", type=utc_instant, metavar="ISO-8601-UTC")
    parser.add_argument("--watermark", type=int, metavar="N")
    parser.add_argument("--include-partial", action="store_true")
    parser.add_argument("--provider", metavar="NAME")
    parser.add_argument("--series-id", type=UUID, metavar="UUID")
    parser.add_argument("--actor", default="owner", metavar="ALIAS")


def validate_arguments(parser: ArgumentParser, args: Namespace) -> None:
    if args.timeframe != "1D" and (args.start is None or args.end is None):
        parser.error("period queries require both session labels")
    if args.start is not None and args.end is not None and args.start > args.end:
        parser.error("invalid session range")
    if args.watermark is not None and args.watermark < 0:
        parser.error("invalid watermark")


def _bar_fields(bar: DailyBar | PeriodBar) -> tuple[str, ...]:
    return (
        bar.timestamp.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z"),
        canonical_decimal(bar.open),
        canonical_decimal(bar.high),
        canonical_decimal(bar.low),
        canonical_decimal(bar.close),
        "" if bar.volume is None else canonical_decimal(bar.volume),
        str(bar.is_final).lower(),
    )


def run_show(settings: Settings, args: Namespace, stdout: TextIO) -> None:
    """Read one series and publish the CSV after the final rights check."""
    with engine_at_head(settings) as engine:
        series = RegistryService(engine).resolve_series(
            args.symbol, provider=args.provider, series_id=args.series_id
        )
        guarded, rights = guarded_market_data(engine, settings)
        destination = output_destination(stdout)
        buffer = StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        if args.timeframe == "1D":
            daily, authorization = guarded.daily(
                args.actor,
                DailyQuery(
                    series.series_id,
                    args.start,
                    args.end,
                    args.as_of,
                    args.watermark,
                    include_partial=args.include_partial,
                ),
                destination,
            )
            writer.writerow(("session_date", *_BAR_FIELDS, "data_revision", "revision_id"))
            writer.writerows(
                (bar.session_date, *_bar_fields(bar), bar.data_revision, bar.revision_id)
                for bar in daily.bars
            )
        else:
            periods, authorization = guarded.periods(
                args.actor,
                PeriodQuery(
                    series.series_id,
                    args.timeframe,
                    args.start,
                    args.end,
                    args.as_of,
                    args.watermark,
                    include_incomplete=args.include_partial,
                ),
                destination,
            )
            writer.writerow(
                ("period_start", "period_end", *_BAR_FIELDS, "inputs", "missing", "aggregate_ref")
            )
            writer.writerows(
                (
                    bar.period_start,
                    bar.period_end,
                    *_bar_fields(bar),
                    len(bar.aggregate_inputs),
                    len(bar.missing),
                    bar.aggregate_ref,
                )
                for bar in periods.bars
            )
        output = buffer.getvalue()
        rights.recheck(authorization)
        stdout.write(output)
