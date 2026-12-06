"""Compose the Phase 1 local data paths with sockets disabled."""

import os
import sys
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.rights import DestinationClass
from trading_analysis.services.audit_log import JsonlAuditLog
from trading_analysis.services.csv_import import CsvImportService
from trading_analysis.services.guarded import GuardedMarketData
from trading_analysis.services.importing import RevisionWriter
from trading_analysis.services.market_query import DailyQuery, MarketQueryService
from trading_analysis.services.period_query import PeriodQuery, PeriodQueryService
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService
from trading_analysis.services.rights import FileGrantSource, RightsService

from ..integration import test_cli_data_import as cli
from ..integration.conftest import isolated_providers as isolated_providers
from ..integration.test_cli_data_sync import (
    CLOCK,
    _adapter,
    _register_sync_series,
    _run_with_provider,
)
from ..integration.test_import_receipt import AFTER_CLOSE, BASE, HEADER, RULES
from ..integration.test_registry_resolver import FEED, SPOT
from ..integration.test_revision_writer import FrozenClock


def test_tc_004e_tc_007i_tc_010f_offline_smoke(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    request: pytest.FixtureRequest,
    isolated_providers: None,
) -> None:
    db = tmp_path / "market.sqlite"
    cli._offline(monkeypatch, url := f"sqlite:///{db}")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    watching = True

    def watch_creates(event: str, args: tuple[Any, ...]) -> None:
        if watching and (event == "sqlite3.connect" or (event == "open" and args[2] & os.O_CREAT)):
            assert Path(os.fsdecode(args[0])).resolve().is_relative_to(tmp_path)

    def stop_watching() -> None:
        nonlocal watching
        watching = False

    sys.addaudithook(watch_creates)
    request.addfinalizer(stop_watching)
    environ = {
        cli.DB: url,
        "TRADING_ANALYSIS_RIGHTS_GRANTS_FILE": str(cli.GRANTS),
        "TRADING_ANALYSIS_RIGHTS_AUDIT_LOG": str(cli.LOG),
    }
    assert cli._run(("db", "migrate"), environ) == (0, "db migrate: empty -> 0002\n", "")
    before = db.read_bytes()
    assert cli._run(("db", "migrate"), environ) == (0, "db migrate: 0002 -> 0002 (no change)\n", "")
    assert db.read_bytes() == before
    engine = create_engine_for_url(url)
    try:
        clock = FrozenClock(AFTER_CLOSE)
        monkeypatch.setattr("trading_analysis.cli.data.system_clock", clock)
        profile = ProfileService(engine, clock=clock).register_profile(
            "synthetic", "1", "UTC", RULES, 3600, "VERIFIED"
        )
        registry = RegistryService(engine)
        instrument = registry.register_instrument(
            **(SPOT | dict(public_key="SYNTH", symbol=cli.SYMBOL, base="SYNTH", venue="synthetic"))
        )
        registry.set_instrument_enabled(instrument.public_key, True)
        series = registry.register_series(instrument.public_key, profile.id, FEED, "synthetic")
        synced = _register_sync_series(engine, clock)
        cli._grant(operations=["import", "sync", "receipt_read", "query"])
        store = cli.ImportCli(
            engine, series.id, clock, RevisionWriter(engine, clock=clock), environ, profile.id
        )
        import_options = (*cli.OPTIONS, "--series-id", str(series.id))
        seed = tmp_path / "seed.csv"
        seed.write_bytes(HEADER + b"03/05/2024" + BASE + b"03/04/2024" + BASE)
        code, out, err = store.run(seed, *cli.CAPTURE, "--series-id", str(series.id))
        assert (code, err) == (0, "") and out.startswith("data import: WITH_ISSUES generation 1\n")
        code, imported, err = store.run(cli.FIXTURE, *import_options)
        assert (code, err) == (0, "")
        receipt = imported.splitlines()[1]
        assert imported == f"data import: WITH_ISSUES generation 2\n{receipt}\n{cli.SUMMARY}"

        clock.now = CLOCK
        adapter = _adapter()
        code, output, err = _run_with_provider(environ, adapter)
        assert (code, err) == (0, "") and output.startswith("data sync: ACCEPTED generation 1\n")
        after = store.snapshot()
        replay = output.replace("generation 1\n", "generation 1 (replay)\n")
        assert _run_with_provider(environ, adapter) == (0, replay, "")
        clock.now = AFTER_CLOSE
        replay = imported.replace("generation 2\n", "generation 2 (replay)\n")
        assert store.run(cli.FIXTURE, *import_options) == (0, replay, "")
        assert store.snapshot() == after
        assert after[0] == {series.id: 2, synced: 1}

        audit = cli.LOG.read_bytes()
        rights = RightsService(FileGrantSource(cli.GRANTS), JsonlAuditLog(tmp_path, cli.LOG), clock)
        queries = MarketQueryService(engine)
        imports = CsvImportService(engine, clock=clock, max_bytes=4096, max_rows=20)
        guarded = GuardedMarketData(
            engine, rights, imports, queries, periods=PeriodQueryService(engine, queries)
        )
        dest = DestinationClass.LOCAL_SESSION
        daily, auth = guarded.daily("owner", DailyQuery(series.id), dest)
        rights.recheck(auth)
        first, last = date(2024, 3, 4), date(2024, 3, 10)
        week = PeriodQuery(series.id, "1W", first, last, include_incomplete=True)
        weekly, auth = guarded.periods("owner", week, dest)
        rights.recheck(auth)
        assert (daily.watermark, weekly.watermark) == (2, 2)
        assert len(daily.bars) == 4 and len(weekly.bars) == 1
        assert cli.LOG.read_bytes() == audit
    finally:
        engine.dispose()
    files = {path.relative_to(tmp_path) for path in tmp_path.rglob("*") if path.is_file()}
    assert files == {Path(db.name), cli.GRANTS, cli.LOG, Path("seed.csv")}
