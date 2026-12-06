"""TC-007i and TC-011a through the CLI on SQLite and disposable PostgreSQL."""

import json
import socket
import sys
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, replace
from io import StringIO
from pathlib import Path
from typing import Any
from unittest.mock import Mock
from uuid import UUID

import pytest
import sqlalchemy as sa

from trading_analysis.cli.main import main
from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.services.csv_import import CsvImportRequest, CsvImportService
from trading_analysis.services.importing import Preview, RevisionWriter
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService

from .test_import_receipt import AFTER_CLOSE, BASE, HEADER, RULES
from .test_registry_resolver import FEED, SPOT
from .test_revision_writer import FrozenClock, Store

DB = "TRADING_ANALYSIS_DATABASE_URL"
AUDIT_ENABLED = "TRADING_ANALYSIS_RIGHTS_AUDIT_ENABLED"
GRANTS = Path(".private/rights/import-test.json")
LOG = Path(".private/audit/import-test.jsonl")
SYMBOL = "SYNTH/USD"
FIXTURE = Path(__file__).resolve().parents[1] / "fixtures/csv/receipt_eight_rows.csv"
CAPTURE = ("--captured-at", "2024-03-11T19:00:00Z", "--capture-trusted")
OPTIONS = (
    *CAPTURE,
    "--allow-zero-range",
    "--correction",
    "2024-03-05:fix-1:SOURCE_CORRECTION",
    "--signer",
    "synthetic-signer",
    "--vintage",
    "fixture-edition",
)
SUMMARY = (
    "source: receipt_eight_rows.csv sha256 "
    "9a8b0fbda7308187f8377e74372cff422"  # pragma: allowlist secret
    "67591e9c1769bcd147bd1b1f58f38dd\n"  # pragma: allowlist secret
    "rows: original=8 valid=4 rejected=3 duplicates=1 inserted=2 updated=1 unchanged=1\n"
    "range: 2024-03-04T17:00:00Z .. 2024-03-07T17:00:00Z\n"
    "issue: 2 HIGH_BELOW_OPEN ERROR REJECT\n"
    "issue: 2024-03-08 LATE_SESSION WARNING ACCEPT\n"
    "issue: 2024-03-11 LATE_SESSION WARNING ACCEPT\n"
    "issue: 3 CONFLICTING_KEY ERROR REJECT\n"
    "issue: 4 CONFLICTING_KEY ERROR REJECT\n"
    "issue: 5 ZERO_RANGE WARNING ACCEPT\n"
)
CANARIES = ("87654.321234", "98765.432345", "76543.210123", "88765.321987", "918273.2468")
AUDIT_ERROR = (4, "", "error: AUDIT_UNAVAILABLE: rights audit log unavailable\n")


class Output(StringIO):
    def __init__(self, terminal: bool) -> None:
        super().__init__()
        self.terminal = terminal

    def isatty(self) -> bool:
        return self.terminal


def _run(
    argv: Sequence[str],
    environ: dict[str, str],
    terminal: bool = True,
) -> tuple[int, str, str]:
    out, err = Output(terminal), StringIO()
    code = main(argv, environ=environ, stdout=out, stderr=err)
    output, errors = out.getvalue(), err.getvalue()
    assert environ[DB] not in output + errors
    return code, output, errors


@dataclass
class ImportCli(Store):
    environ: dict[str, str]
    profile_id: UUID

    def run(
        self,
        path: Path | str,
        *args: str,
        terminal: bool = True,
        symbol: str = SYMBOL,
    ) -> tuple[int, str, str]:
        result = _run(
            ("data", "import", "--symbol", symbol, "--file", str(path), *args),
            self.environ,
            terminal,
        )
        assert str(Path.cwd()) not in result[1] + result[2]
        assert str(path) not in result[2]
        return result

    def seed(self, path: Path) -> None:
        path.write_bytes(HEADER + b"03/05/2024" + BASE + b"03/04/2024" + BASE)
        code, out, err = self.run(path, *CAPTURE)
        assert code == 0 and "generation 1\n" in out and err == ""


@pytest.fixture
def local_import(
    database_url: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Iterator[ImportCli]:
    monkeypatch.chdir(tmp_path)
    environ = {
        DB: database_url,
        "TRADING_ANALYSIS_RIGHTS_GRANTS_FILE": str(GRANTS),
        "TRADING_ANALYSIS_RIGHTS_AUDIT_LOG": str(LOG),
    }
    assert _run(("db", "migrate"), environ) == (0, "db migrate: empty -> 0002\n", "")
    engine = create_engine_for_url(database_url)
    try:
        clock = FrozenClock(AFTER_CLOSE)
        profile = ProfileService(engine, clock=clock).register_profile(
            "synthetic", "1", "UTC", RULES, 3600, "VERIFIED"
        )
        registry = RegistryService(engine)
        instrument = registry.register_instrument(
            **(SPOT | dict(public_key="SYNTH", symbol=SYMBOL, base="SYNTH", venue="synthetic"))
        )
        registry.set_instrument_enabled(instrument.public_key, True)
        series = registry.register_series(instrument.public_key, profile.id, FEED, "synthetic")
        _grant()
        yield ImportCli(
            engine, series.id, clock, RevisionWriter(engine, clock=clock), environ, profile.id
        )
    finally:
        engine.dispose()


def _grant(**changes: object) -> None:
    grant = {
        "rights_profile": "synthetic",
        "actor": "owner",
        "grant_version": 7,
        "operations": ["import", "receipt_read", "preview"],
        "destinations": ["local_database", "local_session", "local_file"],
        "expires_at": None,
        "revoked": False,
        "access_record_required": False,
    }
    GRANTS.parent.parent.mkdir(mode=0o700, exist_ok=True)
    GRANTS.parent.mkdir(mode=0o700, exist_ok=True)
    GRANTS.write_text(json.dumps({"version": 1, "grants": [grant | changes]}), encoding="utf-8")


def _events(store: ImportCli, actor: str = "owner") -> list[tuple[str, str, str, str]]:
    events = [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines()]
    for event in events:
        assert event["series_id"] == str(store.series_id)
        assert event["actor"] == actor
    return [(e["outcome"], e["operation"], e["destination"], e["reason"]) for e in events]


def _offline(monkeypatch: pytest.MonkeyPatch, database_url: str) -> None:
    url = sa.make_url(database_url)
    connect, create = socket.socket.connect, socket.create_connection

    def only_database(address: object) -> None:
        if url.drivername != "postgresql+psycopg" or address != (url.host, url.port):
            pytest.fail("unexpected socket connection")

    def checked_connect(sock: socket.socket, address: Any) -> None:
        only_database(address)
        connect(sock, address)

    def checked_create(address: tuple[str, int], *args: Any, **kwargs: Any) -> socket.socket:
        only_database(address)
        return create(address, *args, **kwargs)

    monkeypatch.setattr(socket.socket, "connect", checked_connect)
    monkeypatch.setattr(socket, "create_connection", checked_create)
    if url.get_backend_name() == "sqlite":
        monkeypatch.setattr(
            socket.socket, "__init__", Mock(side_effect=pytest.fail.Exception("socket created"))
        )
    else:
        # libpq can open a socket without calling Python's socket module.
        import psycopg

        driver_connect = psycopg.connect

        def checked_driver_connect(
            conninfo: str = "", *, context: Any = None, **kwargs: Any
        ) -> Any:
            effective = psycopg.conninfo.conninfo_to_dict(conninfo, **kwargs)
            only_database((effective["host"], int(str(effective["port"]))))
            assert effective["hostaddr"] == "127.0.0.1" and not effective.get("service")
            return driver_connect(conninfo, context=context, **kwargs)

        monkeypatch.setattr(psycopg, "connect", checked_driver_connect)


def test_tc_007i_offline_receipt_and_retry(
    local_import: ImportCli,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    store = local_import
    _grant(access_record_required=True)
    _offline(monkeypatch, store.environ[DB])
    store.seed(tmp_path / "seed.csv")
    code, out, err = store.run(FIXTURE, *OPTIONS)
    assert (code, err) == (0, "")
    receipt = out.splitlines()[1].removeprefix("receipt: ")
    assert str(UUID(receipt)) == receipt
    assert out == f"data import: WITH_ISSUES generation 2\nreceipt: {receipt}\n{SUMMARY}"
    after = store.snapshot()
    generations, receipts, _, bars, revisions = after
    assert generations == {store.series_id: 2}
    assert str(receipts[-1]["id"]) == receipt
    assert len(bars) == 4
    assert sorted(
        (bar["session_date"].isoformat(), rev["revision_no"], rev["close"], rev["is_final"])
        for bar in bars
        for rev in revisions
        if rev["bar_id"] == bar["id"]
    ) == [
        ("2024-03-04", 1, 11, True),
        ("2024-03-05", 1, 11, True),
        ("2024-03-05", 2, 12, True),
        ("2024-03-06", 1, 11, True),
        ("2024-03-07", 1, 10, True),
    ]
    pair = [
        ("ALLOW", "import", "local_database", "PERMITTED"),
        ("ALLOW", "receipt_read", "local_session", "PERMITTED"),
    ]
    assert _events(store) == pair * 2
    assert store.run(FIXTURE, *OPTIONS) == (
        0,
        f"data import: WITH_ISSUES generation 2 (replay)\nreceipt: {receipt}\n{SUMMARY}",
        "",
    )
    assert store.snapshot() == after
    assert _events(store) == pair * 3
    assert not any(
        name == "trading_analysis.data.providers"
        or name.startswith("trading_analysis.data.providers.")
        for name in sys.modules
    )


def test_tc_007i_preview_and_generation(local_import: ImportCli, tmp_path: Path) -> None:
    store = local_import
    store.seed(tmp_path / "seed.csv")
    before = store.snapshot()
    assert store.run(FIXTURE, *OPTIONS, "--preview") == (
        0,
        f"data import preview: WITH_ISSUES at generation 1\n{SUMMARY}",
        "",
    )
    assert store.snapshot() == before
    code, out, err = store.run(FIXTURE, *OPTIONS, "--expected-generation", "1")
    assert (code, err) == (0, "") and out.startswith("data import: WITH_ISSUES generation 2\n")
    after = store.snapshot()
    assert store.run(FIXTURE, *OPTIONS, "--preview") == (
        0,
        f"data import preview: WITH_ISSUES at generation 2 (already imported)\n{SUMMARY}",
        "",
    )
    assert store.run(FIXTURE, *OPTIONS, "--vintage", "distinct", "--expected-generation", "1") == (
        2,
        "",
        "error: INVALID_INPUT: The series generation has changed since preview\n",
    )
    assert store.snapshot() == after


@pytest.mark.parametrize("case", ["success", "rejection", "denial"])
def test_tc_007i_no_value_output(local_import: ImportCli, tmp_path: Path, case: str) -> None:
    path = tmp_path / "canary.csv"
    header = b"Date,Open,Low,Price,Vol.\n" if case == "rejection" else HEADER
    values = CANARIES[:1] + CANARIES[2:] if case == "rejection" else CANARIES
    path.write_bytes(header + f"03/11/2024,{','.join(values)}\n".encode())
    store = local_import
    if case == "denial":
        GRANTS.unlink()
    if case == "rejection":
        before = store.snapshot()
        code, out, err = store.run(path, *CAPTURE, "--preview")
        assert code == 2 and out.startswith("data import preview: REJECTED at generation 0\n")
        assert err == "error: INVALID_INPUT: MISSING_COLUMN\n"
        assert all(value not in out + err for value in CANARIES)
        assert store.snapshot() == before
    code, out, err = store.run(path, *CAPTURE)
    assert all(value not in out + err for value in CANARIES)
    generations, receipts, issues, bars, revisions = store.snapshot()
    if case == "rejection":
        assert code == 2 and out.startswith("data import: REJECTED generation 1\nreceipt: ")
        assert out.endswith("range: none\nissue: FILE MISSING_COLUMN ERROR REJECT\n")
        assert out.count("issue: ") == 1 and err == "error: INVALID_INPUT: MISSING_COLUMN\n"
        assert [row["status"] for row in receipts] == ["REJECTED"]
        assert len(issues) == 1 and not bars and not revisions
        assert generations == {store.series_id: 1}
    elif case == "success":
        assert code == 0 and out.startswith("data import: ACCEPTED generation 1\n")
        assert err == "" and len(bars) == 1 and len(revisions) == 1
    else:
        assert (code, out, err) == (3, "", "error: UNAUTHORIZED: GRANT_MISSING\n")
        assert store.snapshot() == ({store.series_id: 0}, [], [], [], [])


@pytest.mark.parametrize("case", ["oversized", "traversal", "absent", "symlink"])
def test_tc_007i_bad_file(local_import: ImportCli, tmp_path: Path, case: str) -> None:
    path = tmp_path / "synthetic.csv"
    target = tmp_path / "target.csv"
    target.write_bytes(HEADER + b"03/04/2024" + BASE)
    message = "The path must identify a readable regular file."
    if case == "oversized":
        path.write_bytes(f"{CANARIES[0]}\n".encode())
        local_import.environ["TRADING_ANALYSIS_CSV_MAX_BYTES"] = "1"
        message = "The input exceeds the byte limit."
    elif case == "traversal":
        path = tmp_path / "nested" / ".." / target.name
        (tmp_path / "nested").mkdir()
    elif case == "symlink":
        path.symlink_to(target)
    assert local_import.run(path) == (2, "", f"error: INVALID_INPUT: {message}\n")
    assert local_import.snapshot() == ({local_import.series_id: 0}, [], [], [], [])


def test_tc_007i_series_filters(local_import: ImportCli, tmp_path: Path) -> None:
    store = local_import
    second = RegistryService(store.engine).register_series(
        "SYNTH", store.profile_id, replace(FEED, provider="other"), "synthetic"
    )
    path = tmp_path / "one.csv"
    path.write_bytes(HEADER + b"03/04/2024" + BASE)
    before = store.snapshot()
    assert store.run(path) == (
        2,
        "",
        "error: AMBIGUOUS_SERIES: Multiple series match the instrument and filters\n",
    )
    assert store.run(path, symbol="UNREGISTERED") == (
        2,
        "",
        "error: UNKNOWN_SYMBOL: No instrument matches the requested identifier\n"
        'hint: register the instrument and a series with "trading-analysis registry", then retry\n',
    )
    assert store.snapshot() == before and not LOG.exists()
    assert store.run(path, *CAPTURE, "--provider", FEED.provider)[0] == 0
    after = store.snapshot()
    assert after[0] == {store.series_id: 1, second.id: 0}
    assert [r["series_id"] for r in after[1]] == [store.series_id]
    assert [b["series_id"] for b in after[3]] == [store.series_id]
    assert store.run(path, *CAPTURE, "--series-id", str(store.series_id))[0] == 0
    assert store.snapshot() == after


@pytest.mark.parametrize(
    ("reason", "changes"),
    [
        ("GRANT_MISSING", None),
        ("GRANT_EXPIRED", {"expires_at": "2000-01-01T00:00:00Z"}),
        ("GRANT_REVOKED", {"revoked": True}),
        ("OPERATION_NOT_GRANTED", {"operations": ["receipt_read"]}),
        ("DESTINATION_NOT_GRANTED", {"destinations": ["local_database", "local_session"]}),
    ],
)
def test_tc_011a_denial_before_input(
    local_import: ImportCli,
    tmp_path: Path,
    reason: str,
    changes: dict[str, object] | None,
) -> None:
    store = local_import
    if changes is None:
        GRANTS.unlink()
    else:
        _grant(**changes)
    path = tmp_path / "missing.csv"
    redirected = reason == "DESTINATION_NOT_GRANTED"
    assert store.run(path, terminal=not redirected) == (3, "", f"error: UNAUTHORIZED: {reason}\n")
    assert store.snapshot() == ({store.series_id: 0}, [], [], [], [])
    denied = (
        ("DENY", "receipt_read", "local_file", reason)
        if redirected
        else (
            "DENY",
            "import",
            "local_database",
            reason,
        )
    )
    allow_import = ("ALLOW", "import", "local_database", "PERMITTED")
    prior = [allow_import, denied] if redirected else [denied]
    assert _events(store) == prior
    _grant()
    path.write_bytes(HEADER + b"03/04/2024" + BASE)
    code, out, err = store.run(path, *CAPTURE, terminal=not redirected)
    assert code == 0 and "generation 1\n" in out and err == ""
    output_event = [("ALLOW", "receipt_read", "local_file", "PERMITTED")] if redirected else []
    assert _events(store) == [*prior, allow_import, *output_event]


def test_tc_011a_tc_011c_disabled_audit(local_import: ImportCli, tmp_path: Path) -> None:
    store = local_import
    store.environ[AUDIT_ENABLED] = "false"
    path = tmp_path / "not-created.csv"
    before = store.snapshot()
    assert store.run(path) == AUDIT_ERROR
    assert store.snapshot() == before
    path.write_bytes(HEADER + b"03/04/2024" + BASE)
    code, out, err = store.run(path, *CAPTURE, "--preview")
    assert code == 0 and out.startswith("data import preview: WITH_ISSUES at generation 0\n")
    assert err == "" and store.snapshot() == before and not LOG.exists()


@pytest.mark.parametrize("audit_enabled", [True, False])
def test_tc_011a_tc_011c_display_recheck(
    local_import: ImportCli,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    audit_enabled: bool,
) -> None:
    store = local_import
    store.environ[AUDIT_ENABLED] = str(audit_enabled).lower()
    _grant(actor="operator")
    path = tmp_path / "one.csv"
    path.write_bytes(HEADER + b"03/04/2024" + BASE)
    preview = CsvImportService.preview

    def revoke(service: CsvImportService, request: CsvImportRequest) -> Preview:
        result = preview(service, request)
        _grant(actor="operator", revoked=True)
        return result

    monkeypatch.setattr(CsvImportService, "preview", revoke)
    before = store.snapshot()
    expected = (3, "", "error: UNAUTHORIZED: GRANT_REVOKED\n") if audit_enabled else AUDIT_ERROR
    assert store.run(path, *CAPTURE, "--actor", "operator", "--preview") == expected
    assert store.snapshot() == before
    if audit_enabled:
        assert _events(store, "operator") == [("DENY", "preview", "local_session", "GRANT_REVOKED")]
    else:
        assert not LOG.exists()


def test_tc_007i_schema_and_disabled(
    database_url: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    args = ("data", "import", "--symbol", SYMBOL, "--file", "missing.csv")
    with monkeypatch.context() as disabled:
        disabled.setattr(
            "trading_analysis.cli.data.create_engine_for_url",
            Mock(side_effect=AssertionError("opened disabled database")),
        )
        assert _run(args, {DB: database_url, "TRADING_ANALYSIS_CSV_IMPORT_ENABLED": "false"}) == (
            2,
            "",
            "error: INVALID_CONFIGURATION: CSV import is disabled\n",
        )
    assert _run(args, {DB: database_url}) == (
        4,
        "",
        "error: SCHEMA_NOT_READY: Run trading-analysis db migrate before importing data\n",
    )
    engine = create_engine_for_url(database_url)
    try:
        assert sa.inspect(engine).get_table_names() == []
    finally:
        engine.dispose()


@pytest.mark.parametrize(
    "options",
    [
        ("--captured-at", "2024-03-11T19:00:00"),
        ("--captured-at", "2024-03-11T19:00:00+01:00"),
        ("--preview", "--expected-generation", "439872"),
        ("--series-id", "private-id"),
        ("--correction", "private-correction"),
    ],
)
def test_tc_007i_safe_argument_errors(tmp_path: Path, options: tuple[str, ...]) -> None:
    argv = ("data", "import", "--symbol", SYMBOL, "--file", "private-file", *options)
    code, out, err = _run(argv, {DB: f"sqlite:///{tmp_path / 'unused.db'}"})
    assert (code, out) == (2, "")
    assert err.startswith("usage: trading-analysis data import ")
    assert err.endswith("error: invalid arguments\n")
    assert all(value not in err for value in (SYMBOL, "private-file", options[-1]))
    assert not list(tmp_path.iterdir())


def test_tc_007i_unexpected_failure(
    local_import: ImportCli,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = tmp_path / "synthetic.csv"
    path.write_bytes(HEADER + b"03/04/2024" + BASE)
    monkeypatch.setattr(CsvImportService, "commit", Mock(side_effect=RuntimeError(str(path))))
    assert local_import.run(path) == (1, "", "error: INTERNAL_ERROR: unexpected failure\n")
    assert local_import.snapshot() == ({local_import.series_id: 0}, [], [], [], [])
