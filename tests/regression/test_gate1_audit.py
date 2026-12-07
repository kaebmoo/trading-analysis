"""Regression cases for exit audit findings V1-G1-001 to V1-G1-004 on both stores.

Expected values are the audit's hand-derived cases, never output of the code under test.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from itertools import count
from pathlib import Path
from typing import TYPE_CHECKING, Any
from unittest.mock import Mock
from uuid import uuid4

import pytest
import sqlalchemy as sa

from trading_analysis.core.errors import PublicationPausedError, TradingAnalysisError
from trading_analysis.data.importers.csv_parser import SYNTHETIC_DAILY_PROFILE, CsvProfile
from trading_analysis.data.repositories import market_data as repository
from trading_analysis.database import schema
from trading_analysis.domain.finality import EvidenceKind, InvalidEvidenceError
from trading_analysis.domain.revisions import BarValues, CorrectionAuthority, IncomingBar
from trading_analysis.domain.sessions import SessionProfile
from trading_analysis.services.csv_import import CsvImportRequest, CsvImportService
from trading_analysis.services.importing import Receipt, RevisionWriter
from trading_analysis.services.market_query import DailyBar, DailyQuery, MarketQueryService
from trading_analysis.services.period_query import PeriodBar, PeriodQuery, PeriodQueryService
from trading_analysis.services.profiles import ProfileService
from trading_analysis.services.registry import RegistryService

from ..integration import test_cli_data_import as cli
from ..integration.conftest import database_url as database_url
from ..integration.conftest import isolated_providers as isolated_providers
from ..integration.conftest import market_rows as market_rows
from ..integration.conftest import migrated_url as migrated_url
from ..integration.conftest import registry_rows as registry_rows
from ..integration.test_cli_data_import import local_import as local_import
from ..integration.test_import_receipt import RULES
from ..integration.test_period_query import _closed_except
from ..integration.test_period_query import engine as engine
from ..integration.test_registry_resolver import FEED, SPOT
from ..integration.test_revision_writer import TABLES, FrozenClock, Store, _sizes

if TYPE_CHECKING:
    from trading_analysis.services.syncing import SyncService

THU, FRI, MON = date(2024, 3, 28), date(2024, 3, 29), date(2024, 4, 1)
FIRST, LAST = date(2024, 3, 1), date(2024, 4, 7)
REGISTERED = datetime(2024, 3, 1, tzinfo=UTC)
SATURDAY = datetime(2024, 3, 30, 12, tzinfo=UTC)
MONDAY_NOON = datetime(2024, 4, 1, 12, tzinfo=UTC)
VALIDATED = datetime(2024, 4, 2, 8, 0, 2, tzinfo=UTC)
REGRESSED = VALIDATED - timedelta(seconds=2)
RESTORED = VALIDATED + timedelta(seconds=1)
TICK = timedelta(microseconds=1)

HEADER = b"Date,Open,High,Low,Price,Vol.\n"
THURSDAY = b"03/28/2024,17.125,22.25,13.75,20,1.2K\n"
FRIDAY = b"03/29/2024,20,28,14.25,24,0.05K\n"
FRIDAY_CHANGED = b"03/29/2024,20,28,14.25,25,0.05K\n"
MONDAY = b"04/01/2024,24,26,23,25,\n"
# Hand aggregate of the two sessions above: first open, greatest high, least low, last close, sum.
WEEK = tuple(map(Decimal, ("17.125", "28", "13.75", "24", "1250")))
SYMBOL = "SYNTH-DAILY"


@dataclass
class Gate(Store):
    service: CsvImportService
    profile: SessionProfile

    def csv(self, data: bytes, **evidence: Any) -> CsvImportRequest:
        return CsvImportRequest(self.series_id, data, "synthetic.csv", "operator", 1, **evidence)

    def daily(self, **query: Any) -> tuple[DailyBar, ...]:
        return MarketQueryService(self.engine).daily(DailyQuery(self.series_id, **query)).bars

    def periods(self, timeframe: str, **query: Any) -> tuple[PeriodBar, ...]:
        service = PeriodQueryService(self.engine, MarketQueryService(self.engine))
        return service.periods(PeriodQuery(self.series_id, timeframe, THU, FRI, **query)).bars

    def rows(self, table: sa.Table) -> list[dict[str, Any]]:
        with self.engine.connect() as conn:
            return [dict(row) for row in conn.execute(sa.select(table)).mappings()]

    def stored(self) -> tuple[tuple[Decimal, Decimal | None], ...]:
        """Latest close and volume per session, straight from the sealed tables."""
        latest: dict[date, dict[str, Any]] = {}
        labels = {bar["id"]: bar["session_date"] for bar in self.rows(schema.market_data)}
        for revision in sorted(
            self.rows(schema.market_data_revisions), key=lambda row: row["revision_no"]
        ):
            latest[labels[revision["bar_id"]]] = revision
        return tuple((latest[day]["close"], latest[day]["volume"]) for day in sorted(latest))


type GateFactory = Callable[..., Gate]


@pytest.fixture
def gate(engine: sa.Engine) -> GateFactory:
    numbers = count(1)

    def build(
        *trusted: str,
        provider: str = "synthetic-a",
        csv_profile: CsvProfile = SYNTHETIC_DAILY_PROFILE,
    ) -> Gate:
        number = next(numbers)
        clock = FrozenClock(REGISTERED)
        rules = RULES | {
            "coverage": {"start": FIRST.isoformat(), "end": LAST.isoformat()},
            "exceptions": _closed_except(FIRST, LAST, THU, FRI, MON),
            "finality": {"trusted_evidence": list(trusted), "refresh_guarantee": True},
        }
        profile = ProfileService(engine, clock=clock).register_profile(
            f"gate-{number}", "1", "UTC", rules, 3600, "VERIFIED"
        )
        registry = RegistryService(engine)
        key = f"SYNTH{number}"
        registry.register_instrument(
            **(SPOT | {"public_key": key, "symbol": f"{key}/USD", "base": key, "venue": "synth"})
        )
        feed = replace(
            FEED,
            provider=provider,
            provider_symbol=SYMBOL,
            volume_unit="units",
            capabilities=FEED.capabilities | {"volume": "reliable"},
        )
        series = registry.register_series(key, profile.id, feed, "synthetic")
        service = CsvImportService(
            engine, clock=clock, csv_profile=csv_profile, max_bytes=4096, max_rows=16
        )
        return Gate(engine, series.id, clock, RevisionWriter(engine, clock=clock), service, profile)

    return build


def _lines(result: Any) -> dict[int, tuple[str, str | None, str | None]]:
    return {
        row["line"]: (row["disposition"], row["rule"], row["evidence_kind"])
        for row in result.row_map["rows"]
    }


def _ohlcv(bar: PeriodBar) -> tuple[Decimal | None, ...]:
    return (bar.open, bar.high, bar.low, bar.close, bar.volume)


def _seed_friday(store: Gate) -> None:
    store.clock.now = SATURDAY
    seeded = store.service.commit(
        store.csv(HEADER + FRIDAY, captured_at=SATURDAY, capture_trusted=True)
    )
    assert _lines(seeded) == {2: ("INSERTED", None, "EXPORT")}


def _unwitnessed_thursday(store: Gate) -> tuple[Any, Any]:
    """Thursday arrives with a changed Friday that the stored final rejects."""
    _seed_friday(store)
    store.clock.now = SATURDAY + timedelta(hours=1)
    request = store.csv(HEADER + THURSDAY + FRIDAY_CHANGED)
    return store.service.preview(request), store.service.commit(request)


def test_tc_007k_rejected_row_cannot_witness(gate: GateFactory) -> None:
    for result in _unwitnessed_thursday(gate("EXPORT", "LATER_ROW")):
        lines = _lines(result)
        assert lines[3] == ("REJECTED", "STALE_PARTIAL", "PARTIAL")
        # Friday is the only later row, so Thursday has no accepted witness.
        assert lines[2] == ("INSERTED", None, "PARTIAL")
        assert (result.counts.inserted, result.counts.rejected) == (1, 1)


def test_tc_007k_unwitnessed_bar_stays_out_of_completed_reads(gate: GateFactory) -> None:
    store = gate("EXPORT", "LATER_ROW")
    _unwitnessed_thursday(store)
    completed = store.daily()
    assert [(bar.session_date, bar.close, bar.data_revision) for bar in completed] == [
        (FRI, Decimal(24), 1)
    ]
    latest = store.daily(include_partial=True)
    assert [(bar.session_date, bar.is_final) for bar in latest] == [(THU, False), (FRI, True)]
    for timeframe in ("1W", "1M"):
        assert store.periods(timeframe) == ()
        (incomplete,) = store.periods(timeframe, include_incomplete=True)
        assert not incomplete.is_final and incomplete.knowledge_time is None
        assert incomplete.missing == ((THU, "PARTIAL"),)


def test_tc_007k_accepted_later_row_confirms(gate: GateFactory) -> None:
    store = gate("EXPORT", "LATER_ROW")
    _seed_friday(store)
    data = HEADER + THURSDAY + FRIDAY_CHANGED + MONDAY

    store.clock.now = MONDAY_NOON
    receipt = store.service.commit(store.csv(data))
    assert _lines(receipt) == {
        2: ("INSERTED", None, "LATER_ROW"),
        3: ("REJECTED", "FINAL_VALUE_CONFLICT", "LATER_ROW"),
        4: ("INSERTED", None, "PARTIAL"),
    }
    original = {}
    for timeframe in ("1W", "1M"):
        (bar,) = store.periods(timeframe)
        assert bar.is_final and _ohlcv(bar) == WEEK
        assert [label for label, _, _ in bar.aggregate_inputs] == [THU, FRI]
        original[timeframe] = bar

    store.clock.now = MONDAY_NOON + timedelta(hours=1)
    authority = CorrectionAuthority("fix-friday", "SOURCE_CORRECTION")
    corrected = store.service.commit(store.csv(data, corrections={FRI: authority}))
    assert _lines(corrected) == {
        2: ("UNCHANGED", None, "LATER_ROW"),
        3: ("UPDATED", None, "LATER_ROW"),
        4: ("UNCHANGED", None, "PARTIAL"),
    }
    assert corrected.generation == 3
    for timeframe in ("1W", "1M"):
        (current,) = store.periods(timeframe)
        assert current.is_final and _ohlcv(current) == (*WEEK[:3], Decimal(25), WEEK[4])
        # The positive control's watermark reproduces its own result after the correction.
        assert store.periods(timeframe, watermark=2) == (original[timeframe],)
        # The first watermark still knows only Friday.
        assert store.periods(timeframe, watermark=1) == ()
        (first,) = store.periods(timeframe, watermark=1, include_incomplete=True)
        assert first.missing == ((THU, "MISSING"),)
        assert [label for label, _, _ in first.aggregate_inputs] == [FRI]


def _assert_published_once(store: Gate, receipt: Receipt) -> None:
    """One receipt and one revision per bar, visible only from the restored instant."""
    assert (receipt.replay, receipt.imported_at, receipt.available_at) == (
        True,
        VALIDATED,
        RESTORED,
    )
    assert _sizes(store.snapshot()) == (1, 1, 2, 2)
    for cutoff, visible in ((RESTORED - TICK, 0), (RESTORED, 2), (RESTORED + TICK, 2)):
        daily = store.daily(as_of=cutoff)
        assert len(daily) == visible, cutoff
        assert all(bar.is_final and bar.available_at == RESTORED for bar in daily)
        weeks = store.periods("1W", as_of=cutoff)
        assert len(weeks) == visible // 2, cutoff
        assert all(week.is_final and week.knowledge_time == RESTORED for week in weeks)


def _assert_withheld(store: Gate) -> None:
    """Nothing is readable at the regressed instant or at the validation instant."""
    for cutoff in (REGRESSED, VALIDATED):
        assert store.daily(as_of=cutoff, include_partial=True) == (), cutoff
        assert store.periods("1W", as_of=cutoff, include_incomplete=True) == (), cutoff
    assert store.daily(include_partial=True) == ()
    for stored in store.rows(schema.data_imports):
        captured = stored["evidence"].get("captured_at")
        assert stored["imported_at"] == VALIDATED
        assert captured is None or datetime.fromisoformat(captured) <= stored["imported_at"]
        assert stored["available_at"] is None


def test_tc_008f_capture_is_never_visible_before_its_receipt(
    gate: GateFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = gate("EXPORT")
    request = store.csv(HEADER + THURSDAY + FRIDAY, captured_at=VALIDATED, capture_trusted=True)
    commit = RevisionWriter.commit

    def regress_after_validation(writer: RevisionWriter, batch: Any) -> Receipt:
        store.clock.now = REGRESSED
        return commit(writer, batch)

    store.clock.now = VALIDATED
    paused: list[TradingAnalysisError] = []
    with monkeypatch.context() as patch:
        patch.setattr(RevisionWriter, "commit", regress_after_validation)
        try:
            store.service.commit(request)
        except TradingAnalysisError as exc:
            paused.append(exc)
    _assert_withheld(store)
    assert [type(exc) for exc in paused] == [PublicationPausedError]
    with pytest.raises(PublicationPausedError):
        store.writer.recover(store.series_id)
    _assert_withheld(store)

    store.clock.now = RESTORED
    _assert_published_once(store, store.service.commit(request))


def test_tc_008f_writer_rejects_capture_after_its_receipt(gate: GateFactory) -> None:
    store = gate("EXPORT")
    start, end = (datetime(2024, 3, 28, hour, tzinfo=UTC) for hour in (9, 17))
    values = BarValues(Decimal("17.125"), Decimal("22.25"), Decimal("13.75"), Decimal(20), None)
    bar = IncomingBar(THU, end, start, 2, values, True, EvidenceKind.EXPORT)
    store.clock.now = REGRESSED
    # A caller that supplies no receipt instant is judged at the writer's own clock.
    with pytest.raises(InvalidEvidenceError) as rejected:
        store.write(1, bar, captured_at=VALIDATED, capture_trusted=True)
    assert rejected.value.rule == "FUTURE_CAPTURE"
    assert store.snapshot() == ({store.series_id: 0}, [], [], [], [])


def test_tc_008f_sync_receipt_instant_survives_clock_regression(
    gate: GateFactory, isolated_providers: None
) -> None:
    from trading_analysis.data.providers.base import ProviderBar
    from trading_analysis.data.providers.mock_provider import MockProvider
    from trading_analysis.services.syncing import SyncRequest, SyncService

    store = gate("PROVIDER", provider="mock")
    thursday = Decimal("17.125"), Decimal("22.25"), Decimal("13.75"), Decimal(20), Decimal(1200)
    friday = Decimal(20), Decimal(28), Decimal("14.25"), Decimal(24), Decimal(50)
    bars = [
        ProviderBar(THU, *thursday, provider_final=True, published_at=None),
        ProviderBar(FRI, *friday, provider_final=True, published_at=None),
    ]
    service = SyncService(store.engine, clock=store.clock, provider=MockProvider({SYMBOL: bars}))
    request = SyncRequest(store.series_id, THU, MON, "operator", 1)

    store.clock.now = VALIDATED
    batch = service.prepare(request)
    store.clock.now = REGRESSED
    paused: list[TradingAnalysisError] = []
    try:
        service.commit(batch)
    except TradingAnalysisError as exc:
        paused.append(exc)
    _assert_withheld(store)
    assert [type(exc) for exc in paused] == [PublicationPausedError]

    store.clock.now = RESTORED
    _assert_published_once(store, service.commit(service.prepare(request)))


EDITION_A = HEADER + THURSDAY + FRIDAY
EDITIONS = {
    "price": HEADER + b"03/28/2024,17.125,22.25,13.75,21,1.2K\n" + FRIDAY_CHANGED,
    "volume": HEADER + b"03/28/2024,17.125,22.25,13.75,20,1.3K\n03/29/2024,20,28,14.25,24,0.06K\n",
}
STORED_A = ((Decimal(20), Decimal(1200)), (Decimal(24), Decimal(50)))
STORED_B = {
    "price": ((Decimal(21), Decimal(1200)), (Decimal(25), Decimal(50))),
    "volume": ((Decimal(20), Decimal(1300)), (Decimal(24), Decimal(60))),
}


def _paged_sync(store: Gate, loader: Callable[[], bytes]) -> SyncService:
    from trading_analysis.data.providers.csv_provider import CsvProvider
    from trading_analysis.services.syncing import SyncService

    adapter = CsvProvider(
        {SYMBOL: loader},
        sessions=store.profile,
        clock=store.clock,
        max_bytes=4096,
        max_rows=16,
        max_page=1,
    )
    return SyncService(store.engine, clock=store.clock, provider=adapter)


@pytest.mark.parametrize("changed", ["price", "volume"])
def test_tc_010g_paged_sync_never_mixes_editions(
    gate: GateFactory, isolated_providers: None, changed: str
) -> None:
    from trading_analysis.services.syncing import SyncRequest

    store = gate("LATER_ROW", provider="csv")
    store.clock.now = MONDAY_NOON
    edition_b = EDITIONS[changed]
    # The file changes between the first and the second page of one sync.
    service = _paged_sync(store, Mock(side_effect=[EDITION_A, *[edition_b] * 6]))
    request = SyncRequest(store.series_id, THU, MON, "operator", 1)
    failed: list[TradingAnalysisError] = []
    try:
        service.commit(service.prepare(request))
    except TradingAnalysisError as exc:
        failed.append(exc)
    assert store.stored() in ((), STORED_A, STORED_B[changed]), "mixed source editions"
    assert [(exc.code, exc.exit_code) for exc in failed] == [("INVALID_PROVIDER_REQUEST", 2)]
    assert store.snapshot() == ({store.series_id: 0}, [], [], [], [])

    receipt = service.commit(service.prepare(request))
    assert (receipt.generation, receipt.replay, receipt.counts.inserted) == (1, False, 2)
    assert store.stored() == STORED_B[changed]
    assert _sizes(store.snapshot()) == (1, 0, 2, 2)


def test_tc_010g_unchanged_multipage_file_commits_once(
    gate: GateFactory, isolated_providers: None
) -> None:
    from trading_analysis.services.syncing import SyncRequest

    store = gate("LATER_ROW", provider="csv")
    store.clock.now = MONDAY_NOON
    loader = Mock(return_value=EDITION_A)
    service = _paged_sync(store, loader)
    request = SyncRequest(store.series_id, THU, MON, "operator", 1)
    receipt = service.commit(service.prepare(request))
    assert loader.call_count == 2
    assert _lines(receipt) == {1: ("INSERTED", None, "LATER_ROW"), 2: ("INSERTED", None, "PARTIAL")}
    assert store.stored() == STORED_A
    before = store.snapshot()
    assert _sizes(before) == (1, 0, 2, 2)

    retry = service.commit(service.prepare(request))
    assert retry == replace(receipt, replay=True)
    assert store.snapshot() == before


PERCENT_HEADER = b"Date,Open,High,Low,Price,Vol.,Change %\n"
PERCENT_FILE = (
    PERCENT_HEADER
    + b"03/28/2024,17.125,22.25,13.75,20,1.2K,-1.25%\n"
    + b"03/29/2024,20,28,14.25,24,0.05K,+0.50%\n"
    + b"04/01/2024,24,26,23,25,,\n"
    + b"03/27/2024,17,18,16,17.125,,0%\n"
)
# Percentage points by source line: signed, positive, blank and zero on a quarantined row.
PERCENT_EVIDENCE = {
    "unit": "percentage_points",
    "rows": [[2, "-1.25"], [3, "0.5"], [4, None], [5, "0"]],
}


def test_tc_007m_change_percent_kept_only_where_permitted(gate: GateFactory) -> None:
    permitted = gate("EXPORT")
    unkept = replace(SYNTHETIC_DAILY_PROFILE, keep_change_percent=False)
    withheld = gate("EXPORT", csv_profile=unkept)
    receipts = []
    for store in (permitted, withheld):
        store.clock.now = MONDAY_NOON
        request = store.csv(PERCENT_FILE, captured_at=MONDAY_NOON, capture_trusted=True)
        receipts.append(store.service.commit(request))
    evidence = {row["series_id"]: row["evidence"] for row in permitted.rows(schema.data_imports)}
    assert evidence[permitted.series_id]["change_percent"] == PERCENT_EVIDENCE
    assert "change_percent" not in evidence[withheld.series_id]
    first, second = receipts
    # Retention changes private evidence only: same dispositions, counts and checksum.
    assert (first.counts, first.checksum, _lines(first)) == (
        second.counts,
        second.checksum,
        _lines(second),
    )
    assert _lines(first)[5] == ("REJECTED", "UNEXPECTED_SESSION", None)
    assert permitted.stored() == withheld.stored()
    # Neither a receipt nor a preview exposes the private values.
    assert "change_percent" not in repr(first) and "-1.25" not in repr(first)


def test_tc_007m_version_1_receipt_still_replays(
    gate: GateFactory, market_rows: dict[sa.Table, dict[str, object]]
) -> None:
    store = gate("EXPORT")
    store.clock.now = MONDAY_NOON
    request = store.csv(PERCENT_FILE)
    legacy = market_rows[schema.data_imports] | dict(
        id=uuid4(),
        series_id=store.series_id,
        request_digest=store.service.preview(request).request_digest,
        evidence={
            "version": 1,
            "vintage": None,
            "captured_at": None,
            "capture_trusted": False,
            "signer_reference": None,
            "allow_zero_range": False,
        },
        imported_at=SATURDAY,
        available_at=SATURDAY,
        original=0,
        valid=0,
        inserted=0,
        first_end=None,
        last_end=None,
    )
    with store.engine.begin() as conn:
        repository.insert_receipt(conn, legacy)
        repository.advance_generation(conn, store.series_id, 1)
    before = [store.rows(table) for table in TABLES]

    replayed = store.service.commit(request)
    assert (replayed.id, replayed.replay, replayed.imported_at) == (legacy["id"], True, SATURDAY)
    assert replayed.counts.original == 0
    assert [store.rows(table) for table in TABLES] == before
    assert store.daily(include_partial=True) == ()


def test_tc_007m_cli_never_prints_change_percent(local_import: cli.ImportCli) -> None:
    store = local_import
    canaries = ("7.654321", "6.543219")
    path = Path("percent.csv")
    path.write_bytes(
        PERCENT_HEADER + b"03/05/2024,10,12,9,11,,-7.654321%\n03/04/2024,10,12,9,11,,+6.543219%\n"
    )
    for arguments in (("--preview", *cli.CAPTURE), cli.CAPTURE):
        code, out, err = store.run(path, *arguments)
        assert code == 0 and err == ""
        assert not any(canary in out + err for canary in canaries)
    assert not any(canary in cli.LOG.read_text(encoding="utf-8") for canary in canaries)
    with store.engine.connect() as conn:
        (evidence,) = conn.execute(sa.select(schema.data_imports.c.evidence)).scalars()
    assert evidence["change_percent"] == {
        "unit": "percentage_points",
        "rows": [[2, "-7.654321"], [3, "6.543219"]],
    }
