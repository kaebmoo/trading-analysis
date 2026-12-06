"""TC-009e guarded CSV display on isolated SQLite and PostgreSQL stores."""

import csv
from collections.abc import Iterator
from dataclasses import replace
from datetime import UTC, date, datetime
from decimal import Decimal
from io import StringIO
from itertools import count
from pathlib import Path
from uuid import UUID

import pytest
import sqlalchemy as sa

from trading_analysis.cli.main import main
from trading_analysis.core.errors import AUDIT_PATH_NOT_PRIVATE_HINT
from trading_analysis.database import schema
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.registry import INACTIVE_INSTRUMENT_HINT, UNKNOWN_SYMBOL_HINT
from trading_analysis.services.importing import RevisionWriter
from trading_analysis.services.market_query import (
    DailyBar,
    DailyQuery,
    DailyResult,
    MarketQueryService,
)
from trading_analysis.services.period_query import PeriodBar, PeriodQuery, PeriodQueryService
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService

from .test_cli_data_import import DB, GRANTS, LOG, SYMBOL, ImportCli, Output, _events, _grant
from .test_import_receipt import RULES
from .test_period_query import A, B, _bar, _closed_except
from .test_registry_resolver import FEED, SPOT
from .test_revision_writer import AUTH, FrozenClock

DAILY = "session_date,timestamp,open,high,low,close,volume,is_final,data_revision,revision_id\n"
PERIOD = (
    "period_start,period_end,timestamp,open,high,low,close,volume,"
    "is_final,inputs,missing,aggregate_ref\n"
)
JAN29, JAN30 = date(2024, 1, 29), date(2024, 1, 30)
FEB5, FEB6 = date(2024, 2, 5), date(2024, 2, 6)
RANGE = ("--start", str(JAN29), "--end", str(FEB6))
BEFORE, AFTER = (datetime(2024, 3, day, tzinfo=UTC) for day in (1, 3))


@pytest.fixture
def bars(migrated_url: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[ImportCli]:
    monkeypatch.chdir(tmp_path)
    environ = {
        DB: migrated_url,
        "TRADING_ANALYSIS_RIGHTS_GRANTS_FILE": str(GRANTS),
        "TRADING_ANALYSIS_RIGHTS_AUDIT_LOG": str(LOG),
    }
    engine = create_engine_for_url(migrated_url)
    try:
        first, last = date(2024, 1, 1), date(2024, 2, 29)
        clock = FrozenClock(BEFORE)
        rules = RULES | {
            "coverage": {"start": str(first), "end": str(last)},
            "exceptions": _closed_except(first, last, JAN29, JAN30, FEB5, FEB6),
        }
        profile = ProfileService(engine, clock=clock).register_profile(
            "show-calendar", "1", "UTC", rules, 0, "VERIFIED"
        )
        ids = count(99)
        registry = RegistryService(engine, id_factory=lambda: UUID(int=next(ids)))
        registry.register_instrument(
            **(SPOT | dict(public_key="SYNTH", symbol=SYMBOL, base="SYNTH"))
        )
        registry.set_instrument_enabled("SYNTH", True)
        feed = replace(
            FEED, volume_unit="units", capabilities=FEED.capabilities | {"volume": "reliable"}
        )
        series = registry.register_series("SYNTH", profile.id, feed, "synthetic")
        row_ids = count(1)
        writer = RevisionWriter(engine, clock=clock, id_factory=lambda: UUID(int=next(row_ids)))
        store = ImportCli(engine, series.id, clock, writer, environ, profile.id)
        a = replace(A, volume=Decimal("4.7500"))
        b = replace(
            B, high=Decimal("15.012345678912"), low=Decimal("1E-12"), volume=Decimal("5.25")
        )
        assert store.write(1, _bar(JAN29, 2, a), _bar(JAN30, 3, b)).counts.inserted == 2
        clock.now = datetime(2024, 3, 2, tzinfo=UTC)
        corrected = replace(_bar(JAN30, 2, replace(b, close=Decimal("14.8"))), authority=AUTH)
        receipt = store.write(
            2, corrected, _bar(FEB5, 3, A), _bar(FEB6, 4, replace(B, volume=None), final=False)
        )
        assert (receipt.counts.updated, receipt.counts.inserted) == (1, 2)
        _grant(operations=["query"])
        yield store
    finally:
        engine.dispose()


def _show(
    environ: dict[str, str],
    timeframe: str,
    *options: str,
    terminal: bool = False,
    symbol: str = SYMBOL,
) -> tuple[int, str, str]:
    out, err = Output(True) if terminal else StringIO(), StringIO()
    args = ("data", "show", "--symbol", symbol, "--timeframe", timeframe, *options)
    code = main(args, environ=environ, stdout=out, stderr=err)
    return code, out.getvalue(), err.getvalue()


def _check_csv(
    text: str, header: str, bars: tuple[DailyBar | PeriodBar, ...]
) -> list[dict[str, str]]:
    reader = csv.DictReader(StringIO(text))
    assert reader.fieldnames == header.rstrip().split(",")
    rows = list(reader)
    for row, bar in zip(rows, bars, strict=True):
        assert row["timestamp"] == bar.timestamp.strftime("%Y-%m-%dT%H:%M:%SZ")
        assert row["is_final"] == ("true" if bar.is_final else "false")
        assert tuple(Decimal(row[key]) for key in ("open", "high", "low", "close")) == (
            bar.open,
            bar.high,
            bar.low,
            bar.close,
        )
        assert (Decimal(row["volume"]) if row["volume"] else None) == bar.volume
        if isinstance(bar, DailyBar):
            assert (row["session_date"], row["data_revision"], row["revision_id"]) == (
                str(bar.session_date),
                str(bar.data_revision),
                str(bar.revision_id),
            )
        else:
            assert (
                row["period_start"],
                row["period_end"],
                row["inputs"],
                row["missing"],
                row["aggregate_ref"],
            ) == (
                str(bar.period_start),
                str(bar.period_end),
                str(len(bar.aggregate_inputs)),
                str(len(bar.missing)),
                bar.aggregate_ref,
            )
    return rows


def _tables(engine: sa.Engine) -> dict[str, list[tuple[object, ...]]]:
    with engine.connect() as conn:
        return {
            table.name: [tuple(row) for row in conn.execute(sa.select(table).order_by(table.c.id))]
            for table in schema.metadata.tables.values()
        }


@pytest.mark.parametrize("timeframe", ["1D", "1W", "1M"])
@pytest.mark.parametrize("partial", [False, True])
def test_tc_009e_service_equality(bars: ImportCli, timeframe: str, partial: bool) -> None:
    before = _tables(bars.engine)
    options = ("--include-partial",) if partial else ()
    code, out, err = _show(bars.environ, timeframe, *RANGE, *options)
    assert (code, err) == (0, "")
    daily = MarketQueryService(bars.engine)
    if timeframe == "1D":
        result = daily.daily(DailyQuery(bars.series_id, JAN29, FEB6, include_partial=partial))
        assert len(result.bars) == (4 if partial else 3)
        _check_csv(out, DAILY, result.bars)
    else:
        periods = PeriodQueryService(bars.engine, daily).periods(
            PeriodQuery(bars.series_id, timeframe, JAN29, FEB6, include_incomplete=partial)
        )
        assert len(periods.bars) == (2 if partial else 1)
        _check_csv(out, PERIOD, periods.bars)
    assert _tables(bars.engine) == before


# For both January periods: first open 10, high max(12,15.012345678912),
# low min(9,0.000000000001), last close 14, volume 4.75 + 5.25 = 10.
@pytest.mark.parametrize(
    ("timeframe", "expected"),
    [
        (
            "1D",
            DAILY + "2024-01-29,2024-01-29T17:00:00Z,10,12,9,11,4.75,true,1,"
            "00000000-0000-0000-0000-000000000002\n"
            "2024-01-30,2024-01-30T17:00:00Z,11,15.012345678912,0.000000000001,14,5.25,true,1,"
            "00000000-0000-0000-0000-000000000003\n",
        ),
        (
            "1W",
            PERIOD + "2024-01-29,2024-02-04,2024-01-30T17:00:00Z,"
            "10,15.012345678912,0.000000000001,14,10,true,2,0,"
            "e41a6eff58e09e0ddd0aee413b39c6ba90b3a57379be19ad1c96a7cf3b255512\n",
        ),
        (
            "1M",
            PERIOD + "2024-01-01,2024-01-31,2024-01-30T17:00:00Z,"
            "10,15.012345678912,0.000000000001,14,10,true,2,0,"
            "b970874b7c8d94b2a107e7a46157bed077e99519a6af02e56d3d41af7c7eeed4\n",
        ),
    ],
)
def test_tc_009e_literal_csv(bars: ImportCli, timeframe: str, expected: str) -> None:
    assert _show(bars.environ, timeframe, *RANGE, "--watermark", "1") == (0, expected, "")


@pytest.mark.parametrize(
    ("cutoff", "watermark", "revision"),
    [(BEFORE, None, 1), (AFTER, None, 2), (None, 1, 1), (AFTER, 1, 1)],
)
@pytest.mark.parametrize("timeframe", ["1D", "1W", "1M"])
def test_tc_009e_pinned_history(
    bars: ImportCli, timeframe: str, cutoff: datetime | None, watermark: int | None, revision: int
) -> None:
    opts = ["--start", str(JAN30), "--end", str(JAN30)]
    if cutoff is not None:
        opts.extend(("--as-of", cutoff.isoformat()))
    if watermark is not None:
        opts.extend(("--watermark", str(watermark)))
    code, out, err = _show(bars.environ, timeframe, *opts)
    assert (code, err) == (0, "")
    daily = MarketQueryService(bars.engine)
    if timeframe == "1D":
        expected = daily.daily(DailyQuery(bars.series_id, JAN30, JAN30, cutoff, watermark))
        (row,) = _check_csv(out, DAILY, expected.bars)
        assert row["data_revision"] == str(revision)
    else:
        periods = PeriodQueryService(bars.engine, daily).periods(
            PeriodQuery(bars.series_id, timeframe, JAN30, JAN30, cutoff, watermark)
        )
        (row,) = _check_csv(out, PERIOD, periods.bars)
    assert row["close"] == ("14" if revision == 1 else "14.8")


@pytest.mark.parametrize("terminal", [True, False])
def test_tc_009e_destination(bars: ImportCli, terminal: bool) -> None:
    allowed, denied = (
        ("local_session", "local_file") if terminal else ("local_file", "local_session")
    )
    _grant(
        operations=["query"], destinations=[allowed], actor="reader", access_record_required=True
    )
    code, out, err = _show(bars.environ, "1D", "--actor", "reader", terminal=terminal)
    assert (code, err) == (0, "") and out.startswith(DAILY)
    assert _show(bars.environ, "1D", "--actor", "reader", terminal=not terminal) == (
        3,
        "",
        "error: UNAUTHORIZED: DESTINATION_NOT_GRANTED\n",
    )
    assert _events(bars, "reader") == [
        ("ALLOW", "query", allowed, "PERMITTED"),
        ("DENY", "query", denied, "DESTINATION_NOT_GRANTED"),
    ]


@pytest.mark.parametrize(
    ("reason", "changes"),
    [
        ("GRANT_MISSING", None),
        ("GRANT_EXPIRED", {"expires_at": "2000-01-01T00:00:00Z", "operations": ["query"]}),
        ("OPERATION_NOT_GRANTED", {"operations": ["preview"]}),
    ],
)
def test_tc_009e_denials(bars: ImportCli, reason: str, changes: dict[str, object] | None) -> None:
    before = _tables(bars.engine)
    if changes is None:
        GRANTS.unlink()
    else:
        _grant(**changes)
    assert _show(bars.environ, "1W", *RANGE) == (3, "", f"error: UNAUTHORIZED: {reason}\n")
    assert _tables(bars.engine) == before
    assert _events(bars) == [("DENY", "query", "local_file", reason)]


def test_tc_009e_required_audit_and_private_read(bars: ImportCli) -> None:
    LOG.parent.mkdir(mode=0o700)
    LOG.parent.chmod(0o755)
    _grant(operations=["query"], access_record_required=True)
    assert _show(bars.environ, "1D", terminal=True) == (
        4,
        "",
        "error: AUDIT_UNAVAILABLE: rights audit log unavailable\n"
        f"hint: {AUDIT_PATH_NOT_PRIVATE_HINT}\n",
    )
    _grant(operations=["query"])
    code, out, err = _show(bars.environ, "1D", terminal=True)
    assert (code, err) == (0, "") and out.startswith(DAILY)
    assert not LOG.exists()


def test_tc_009e_revoke_before_output(bars: ImportCli, monkeypatch: pytest.MonkeyPatch) -> None:
    daily = MarketQueryService.daily

    def revoke(service: MarketQueryService, query: DailyQuery) -> DailyResult:
        result = daily(service, query)
        assert result.bars
        _grant(operations=["query"], revoked=True)
        return result

    monkeypatch.setattr(MarketQueryService, "daily", revoke)
    assert _show(bars.environ, "1D", terminal=True) == (
        3,
        "",
        "error: UNAUTHORIZED: GRANT_REVOKED\n",
    )
    assert _events(bars) == [("DENY", "query", "local_session", "GRANT_REVOKED")]


@pytest.mark.parametrize(
    ("tf", "options"),
    [
        ("1W", ("--start", str(JAN29))),
        ("1W", ("--end", str(JAN30))),
        ("1M", ()),
        ("1D", ("--start", str(JAN30), "--end", str(JAN29))),
        ("1D", ("--as-of", "2024-03-01T02:00:00+02:00")),
        ("1D", ("--watermark", "-1234")),
        ("unsupported", ()),
        ("1D", ("--water", "12345")),
    ],
)
def test_tc_009e_argument_errors(tmp_path: Path, tf: str, options: tuple[str, ...]) -> None:
    code, out, err = _show({DB: f"sqlite:///{tmp_path / 'unused.db'}"}, tf, *options)
    assert (code, out) == (2, "")
    assert err.startswith("usage: trading-analysis ") and err.endswith("error: invalid arguments\n")
    assert all(value not in err for value in (SYMBOL, str(tmp_path), "unsupported", *options[1::2]))
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize(("tf", "header"), [("1D", DAILY), ("1W", PERIOD), ("1M", PERIOD)])
def test_tc_009e_empty(bars: ImportCli, tf: str, header: str) -> None:
    assert _show(bars.environ, tf, "--start", "2024-04-01", "--end", "2024-04-01") == (
        0,
        header,
        "",
    )


@pytest.mark.parametrize(
    ("symbol", "code", "message", "hint"),
    [
        (
            "UNKNOWN",
            "UNKNOWN_SYMBOL",
            "No instrument matches the requested identifier",
            UNKNOWN_SYMBOL_HINT,
        ),
        (
            SYMBOL,
            "INACTIVE_INSTRUMENT",
            "The requested instrument is disabled",
            INACTIVE_INSTRUMENT_HINT,
        ),
    ],
)
def test_tc_009e_resolution_errors(
    bars: ImportCli, symbol: str, code: str, message: str, hint: str
) -> None:
    if symbol == SYMBOL:
        RegistryService(bars.engine).set_instrument_enabled("SYNTH", False)
    assert _show(bars.environ, "1D", symbol=symbol) == (
        2,
        "",
        f"error: {code}: {message}\nhint: {hint}\n",
    )
    assert not LOG.exists()


def test_tc_009e_disabled_import_and_series_filters(bars: ImportCli) -> None:
    bars.environ["TRADING_ANALYSIS_CSV_IMPORT_ENABLED"] = "false"
    other = RegistryService(bars.engine).register_series(
        "SYNTH", bars.profile_id, replace(FEED, provider="other"), "synthetic"
    )
    assert _show(bars.environ, "1D", "--series-id", str(other.id)) == (0, DAILY, "")
    code, out, err = _show(bars.environ, "1D", "--provider", FEED.provider, "--start", str(FEB5))
    assert (code, err) == (0, "")
    expected = MarketQueryService(bars.engine).daily(DailyQuery(bars.series_id, first=FEB5))
    (row,) = _check_csv(out, DAILY, expected.bars)
    assert row["session_date"] == str(FEB5)


def test_tc_009e_schema_not_ready(
    database_url: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    assert _show({DB: database_url}, "1D") == (
        4,
        "",
        "error: SCHEMA_NOT_READY: Run trading-analysis db migrate before importing data\n",
    )


def test_tc_009e_database_unavailable(tmp_path: Path) -> None:
    assert _show({DB: f"sqlite:///{tmp_path / 'absent' / 'bars.db'}"}, "1D") == (
        4,
        "",
        "error: UNAVAILABLE: Could not connect to the configured database\n",
    )
