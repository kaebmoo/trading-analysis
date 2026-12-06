"""Exercise the sync command on each isolated database backend."""

from __future__ import annotations

import json
import re
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal
from io import StringIO
from pathlib import Path
from typing import TYPE_CHECKING, Any
from unittest.mock import Mock
from uuid import UUID

import pytest
from sqlalchemy import Engine

from trading_analysis.cli.main import main
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService

from . import test_cli_data_import as cli
from .test_cli_data_import import local_import as local_import
from .test_import_receipt import BASE, HEADER, RULES
from .test_registry_resolver import FEED
from .test_revision_writer import FrozenClock

if TYPE_CHECKING:
    from trading_analysis.data.providers.base import HistoryPage
    from trading_analysis.data.providers.mock_provider import MockProvider

PROVIDER = "mock"
PROVIDER_SYMBOL = "SYNTH-DAILY"
START, END = "2024-03-04", "2024-03-08"
SELECT = ("data", "sync", "--symbol", cli.SYMBOL, "--provider", PROVIDER)
ARGS = (*SELECT, "--start", START, "--end", END)
CALL = ("fetch_history", PROVIDER_SYMBOL, "1D", START, END)
CLOCK = datetime.fromisoformat("2024-03-07T16:00:00Z")
PUBLISHED = datetime.fromisoformat("2024-03-04T18:00:00Z")
CANARY = "87654.321234"
ALLOW = ("ALLOW", "sync", "local_database", "PERMITTED")
ALLOW_PAIR = [ALLOW, ("ALLOW", "receipt_read", "local_session", "PERMITTED")]


def _register_sync_series(engine: Engine, clock: FrozenClock) -> UUID:
    rules = RULES | {"finality": {"trusted_evidence": ["PROVIDER"], "refresh_guarantee": False}}
    profile = ProfileService(engine, clock=clock).register_profile(
        "scripted", "1", "UTC", rules, 3600, "VERIFIED"
    )
    feed = replace(FEED, provider=PROVIDER, provider_symbol=PROVIDER_SYMBOL)
    return RegistryService(engine).register_series("SYNTH", profile.id, feed, "synthetic").id


@pytest.fixture
def sync_store(
    local_import: cli.ImportCli, monkeypatch: pytest.MonkeyPatch, isolated_providers: None
) -> cli.ImportCli:
    monkeypatch.setattr("trading_analysis.cli.data.system_clock", FrozenClock(CLOCK))
    cli._offline(monkeypatch, local_import.environ[cli.DB])
    cli._grant(operations=["sync", "receipt_read"], access_record_required=True)
    return replace(
        local_import, series_id=_register_sync_series(local_import.engine, local_import.clock)
    )


def _adapter(*, max_page: int = 500, expanded: bool = False) -> MockProvider:
    from trading_analysis.data.providers.base import ProviderBar
    from trading_analysis.data.providers.mock_provider import MockProvider

    def bar(
        day: int, prices: tuple[str | int, ...], final: bool, published_at: datetime | None = None
    ) -> ProviderBar:
        open_, high, low, close = map(Decimal, prices)
        return ProviderBar(date(2024, 3, day), open_, high, low, close, None, final, published_at)

    bars = [
        bar(4, (CANARY, 90000, 80000, 85000), True, PUBLISHED),
        bar(5, (11, 14, 10, 12), True),
        bar(6, (12, 15, 11, 13), expanded),
    ]
    if expanded:
        bars.append(bar(7, (13, 16, 12, 14), False))
    return MockProvider({PROVIDER_SYMBOL: bars}, max_page=max_page)


def _run_with_provider(
    environ: dict[str, str],
    adapter: MockProvider | None,
    *,
    terminal: bool = True,
    argv: tuple[str, ...] = ARGS,
) -> tuple[int, str, str]:
    out, err = cli.Output(terminal), StringIO()
    providers = {} if adapter is None else {PROVIDER: adapter}
    code = main(argv, environ=environ, stdout=out, stderr=err, providers=providers)
    output, errors = out.getvalue(), err.getvalue()
    assert CANARY not in output + errors
    return code, output, errors


@pytest.mark.parametrize("max_page", [500, 2])
def test_tc_010f_success_replay_pagination_and_new_data(
    sync_store: cli.ImportCli, max_page: int
) -> None:
    store, adapter = sync_store, _adapter(max_page=max_page)
    code, out, err = _run_with_provider(store.environ, adapter)
    assert (code, err) == (0, "")
    receipt = out.splitlines()[1].removeprefix("receipt: ")
    checksum = out.splitlines()[2].removeprefix("source: mock sha256 ")
    assert str(UUID(receipt)) == receipt
    assert re.fullmatch("[0-9a-f]{64}", checksum)
    assert out == (
        f"data sync: ACCEPTED generation 1\nreceipt: {receipt}\nsource: mock sha256 {checksum}\n"
        "rows: original=3 valid=3 rejected=0 duplicates=0 inserted=3 updated=0 unchanged=0\n"
        "range: 2024-03-04T17:00:00Z .. 2024-03-06T17:00:00Z\n"
    )
    first = store.snapshot()
    _, receipts, issues, bars, revisions = first
    assert len(receipts) == 1 and not issues and len(bars) == len(revisions) == 3
    assert str(receipts[0]["id"]) == receipt and receipts[0]["parser_version"] == "provider-v1"
    assert sorted(
        (r["row_number"], r["is_final"], r["evidence_kind"], r["published_at"]) for r in revisions
    ) == [
        (1, True, "PROVIDER", PUBLISHED),
        (2, True, "PROVIDER", None),
        (3, False, "PARTIAL", None),
    ]
    assert cli._events(store) == ALLOW_PAIR

    other = _adapter(max_page=2 if max_page == 500 else 500)
    replay = out.replace("generation 1\n", "generation 1 (replay)\n")
    assert _run_with_provider(store.environ, other) == (0, replay, "")
    assert store.snapshot() == first and cli._events(store) == ALLOW_PAIR * 2
    paged, unpaged = (other, adapter) if max_page == 500 else (adapter, other)
    first_call, second_call = paged.calls
    assert unpaged.calls == [CALL] and first_call == second_call[:5] == CALL
    assert len(second_call) == 6 and second_call[5]

    code, new, err = _run_with_provider(store.environ, _adapter(expanded=True))
    assert (code, err) == (0, "") and new.startswith("data sync: ACCEPTED generation 2\n")
    assert "original=4 valid=4 rejected=0 duplicates=0 inserted=1 updated=1 unchanged=2\n" in new
    generations, later_receipts, _, later_bars, later_revisions = store.snapshot()
    assert generations[store.series_id] == 2 and later_receipts[:1] == receipts
    assert len(later_receipts) == 2 and later_receipts[1]["checksum"] != checksum
    assert all(bar in later_bars for bar in bars) and len(later_bars) == 4
    assert all(revision in later_revisions for revision in revisions) and len(later_revisions) == 5
    successor = next(r for r in later_revisions if r["revision_no"] == 2)
    partial = next(r for r in revisions if r["row_number"] == 3)
    assert successor["previous_id"] == partial["id"]
    assert successor["is_final"] and successor["evidence_kind"] == "PROVIDER"


@pytest.mark.parametrize(
    ("fault", "code", "diagnostic"),
    [
        ("unavailable", 4, "PROVIDER_UNAVAILABLE: The provider source is unavailable."),
        ("unconfigured", 4, "PROVIDER_NOT_CONFIGURED"),
        ("mismatch", 2, "PROVIDER_MISMATCH"),
        ("outside", 4, "PROVIDER_DATA_INVALID: The provider data failed validation."),
        ("empty", 4, "PROVIDER_NO_DATA: The provider has no bar for this symbol."),
    ],
)
def test_tc_010f_provider_failures(
    sync_store: cli.ImportCli,
    monkeypatch: pytest.MonkeyPatch,
    fault: str,
    code: int,
    diagnostic: str,
) -> None:
    adapter = _adapter()
    argv = ARGS
    if fault == "unavailable":
        adapter.set_available(False)
    elif fault == "mismatch":
        adapter.name = "other-script"
    elif fault in ("outside", "empty"):
        argv = (*SELECT, "--start", "2024-03-07", "--end", END)
        if fault == "outside":
            page = adapter.fetch_history(
                PROVIDER_SYMBOL, "1D", date.fromisoformat(START), date.fromisoformat(END)
            )
            adapter.calls.clear()
            monkeypatch.setattr(adapter, "fetch_history", Mock(return_value=page))
    before = sync_store.snapshot()
    exit_code, out, err = _run_with_provider(
        sync_store.environ, None if fault == "unconfigured" else adapter, argv=argv
    )
    assert (exit_code, out) == (code, "")
    assert err.startswith(f"error: {diagnostic}")
    if fault == "unavailable":
        assert err == f"error: {diagnostic}\n"
    assert sync_store.snapshot() == before
    events = cli._events(sync_store) if cli.LOG.exists() else []
    assert events == ([] if fault == "unconfigured" else ALLOW_PAIR)
    if fault in ("unconfigured", "mismatch"):
        assert not adapter.calls
    elif fault == "unavailable":
        assert adapter.calls == [CALL]


def test_tc_010f_csv_offline(sync_store: cli.ImportCli, tmp_path: Path) -> None:
    adapter = _adapter()
    adapter.set_available(False)
    cli._grant()
    path = tmp_path / "one.csv"
    path.write_bytes(HEADER + b"03/04/2024" + BASE)
    argv = ("data", "import", "--symbol", cli.SYMBOL, "--provider", PROVIDER, "--file", str(path))
    code, out, err = _run_with_provider(sync_store.environ, adapter, argv=argv)
    assert (code, err) == (0, "") and out.startswith("data import: WITH_ISSUES generation 1\n")
    assert not adapter.calls


@pytest.mark.parametrize(
    ("reason", "changes"),
    [
        ("GRANT_MISSING", None),
        ("GRANT_REVOKED", {"revoked": True}),
        ("OPERATION_NOT_GRANTED", {"operations": ["receipt_read"]}),
        ("DESTINATION_NOT_GRANTED", {"destinations": ["local_database", "local_session"]}),
    ],
)
def test_tc_011a_sync_denials(
    sync_store: cli.ImportCli,
    reason: str,
    changes: dict[str, object] | None,
) -> None:
    adapter = _adapter()
    grant = {"operations": ["sync", "receipt_read"], "access_record_required": True}
    if changes is None:
        cli.GRANTS.unlink()
    else:
        cli._grant(**(grant | changes))
    terminal = reason != "DESTINATION_NOT_GRANTED"
    before = sync_store.snapshot()
    outcome = _run_with_provider(sync_store.environ, adapter, terminal=terminal)
    assert outcome == (3, "", f"error: UNAUTHORIZED: {reason}\n")
    assert not adapter.calls and sync_store.snapshot() == before
    expected = (
        [("DENY", "sync", "local_database", reason)]
        if terminal
        else [ALLOW, ("DENY", "receipt_read", "local_file", reason)]
    )
    assert cli._events(sync_store) == expected
    cli._grant(**grant)
    code, out, err = _run_with_provider(sync_store.environ, adapter, terminal=terminal)
    assert (code, err) == (0, "") and out.startswith("data sync: ACCEPTED generation 1\n")
    assert adapter.calls == [CALL]


def test_tc_011b_revoked_during_fetch(
    sync_store: cli.ImportCli, monkeypatch: pytest.MonkeyPatch
) -> None:
    adapter = _adapter()
    fetch = adapter.fetch_history

    def revoke(*args: Any, **kwargs: Any) -> HistoryPage:
        result = fetch(*args, **kwargs)
        assert cli._events(sync_store) == ALLOW_PAIR
        cli._grant(operations=["sync", "receipt_read"], revoked=True)
        return result

    monkeypatch.setattr(adapter, "fetch_history", revoke)
    before = sync_store.snapshot()
    result = _run_with_provider(sync_store.environ, adapter)
    assert result == (3, "", "error: UNAUTHORIZED: GRANT_REVOKED\n")
    assert adapter.calls == [CALL] and sync_store.snapshot() == before
    denial = ("DENY", "sync", "local_database", "GRANT_REVOKED")
    assert cli._events(sync_store) == [*ALLOW_PAIR, denial]
    allow, _, deny = [json.loads(line) for line in cli.LOG.read_text().splitlines()]
    assert allow["correlation_id"] == deny["correlation_id"]


def test_tc_011c_sync_audit_disabled(sync_store: cli.ImportCli) -> None:
    sync_store.environ[cli.AUDIT_ENABLED] = "false"
    before, adapter = sync_store.snapshot(), _adapter()
    assert _run_with_provider(sync_store.environ, adapter) == cli.AUDIT_ERROR
    assert not adapter.calls and not cli.LOG.exists() and sync_store.snapshot() == before


@pytest.mark.parametrize(
    "options",
    [
        ("--start", END, "--end", START),
        ("--start", "private-date", "--end", END),
        ("--start", START),
    ],
)
def test_tc_010f_sync_usage(tmp_path: Path, options: tuple[str, ...]) -> None:
    environ = {cli.DB: f"sqlite:///{tmp_path / 'unused.db'}"}
    code, out, err = _run_with_provider(environ, None, argv=(*SELECT, *options))
    assert (code, out) == (2, "")
    assert err.startswith("usage: trading-analysis data sync ")
    assert all(value not in err for value in (cli.SYMBOL, START, END, "private-date"))
    assert "error:" not in err and not list(tmp_path.iterdir())


def test_tc_010f_sync_requires_schema(
    database_url: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, isolated_providers: None
) -> None:
    monkeypatch.chdir(tmp_path)
    cli._offline(monkeypatch, database_url)
    assert _run_with_provider({cli.DB: database_url}, None) == (
        4,
        "",
        "error: SCHEMA_NOT_READY: Run trading-analysis db migrate before importing data\n",
    )
    assert not cli.LOG.exists()
