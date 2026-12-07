"""Prepare and commit bounded daily batches from a series' own adapter."""

from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import date
from uuid import UUID, uuid4

from sqlalchemy import Engine

from trading_analysis.core.canonical import canonical_hash
from trading_analysis.core.clock import Clock
from trading_analysis.core.errors import InvalidInputError
from trading_analysis.data.providers import base
from trading_analysis.data.providers.transport import PageGuard, check_bars
from trading_analysis.data.repositories.registry import fetch_series
from trading_analysis.data.validators.sessions import classify_sessions
from trading_analysis.domain import finality
from trading_analysis.domain.bars import Disposition, RowIssue, Severity, SourceRow
from trading_analysis.domain.registry import SeriesNotFoundError
from trading_analysis.domain.revisions import BarValues, IncomingBar
from trading_analysis.domain.sessions import ProfileError
from trading_analysis.services.importing import BatchRequest, Receipt, RevisionWriter, SourceRowNote
from trading_analysis.services.profiles import ProfileService


class ProviderMismatchError(InvalidInputError):
    """The adapter identifier differs from the series' registered provider."""

    code = "PROVIDER_MISMATCH"

    def __init__(self) -> None:
        super().__init__("The provider adapter does not match the registered series.")


@dataclass(frozen=True)
class SyncRequest:
    series_id: UUID
    start: date
    end: date
    actor: str
    grant_version: int | None


class SyncService:
    def __init__(
        self,
        engine: Engine,
        *,
        clock: Clock,
        provider: base.MarketDataProvider,
        max_pages: int = 20,
        max_bars: int = 5000,
        id_factory: Callable[[], UUID] = uuid4,
    ) -> None:
        self._engine = engine
        self._clock = clock
        self._provider = provider
        self._max_pages = max_pages
        self._max_bars = max_bars
        self._profiles = ProfileService(engine, clock=clock)
        self._writer = RevisionWriter(engine, clock=clock, id_factory=id_factory)

    def prepare(self, request: SyncRequest) -> BatchRequest:
        """Fetch and classify the requested labels without writing market data."""
        with self._engine.connect() as conn:
            series = fetch_series(conn, request.series_id)
        if series is None:
            raise SeriesNotFoundError("The requested series does not exist")
        if series.provider != self._provider.name:
            raise ProviderMismatchError

        provider, symbol, timeframe = series.provider, series.provider_symbol, "1D"
        bars: list[base.ProviderBar] = []
        guard = PageGuard(self._max_pages)
        token = None
        while True:
            guard.advance(token)
            page = self._provider.fetch_history(
                symbol, timeframe, request.start, request.end, page_token=token
            )
            if (page.provider, page.symbol, page.timeframe) != (provider, symbol, timeframe):
                raise base.InvalidProviderDataError
            if len(bars) + len(page.bars) > self._max_bars:
                raise base.InvalidProviderDataError
            bars.extend(page.bars)
            token = page.next_token
            if token is None:
                break
        check_bars(bars, start=request.start, end=request.end, max_bars=self._max_bars)
        if not bars:
            raise base.NoProviderDataError
        envelope = dict(
            kind="provider-batch",
            version=1,
            provider=provider,
            symbol=symbol,
            timeframe=timeframe,
            start=request.start,
            end=request.end,
            bars=[asdict(bar) for bar in bars],
        )
        checksum = canonical_hash(envelope)
        received_at = self._clock()
        rows = [
            SourceRow(i, bar.session_date, bar.open, bar.high, bar.low, bar.close, bar.volume, None)
            for i, bar in enumerate(bars, 1)
        ]
        try:
            profile = self._profiles.get_profile(series.profile_id)
            sessions = classify_sessions(rows, profile, received_at=received_at)
        except ProfileError:
            profile = None
            sessions = classify_sessions(rows, None, received_at=received_at)
        policy = (
            finality.FinalityPolicy(frozenset(), False)
            if profile is None
            else finality.policy_from_rules(profile.rules)
        )
        candidates = []
        for item in sessions.scheduled:
            line = item.row.line
            bar = bars[line - 1]
            candidates.append(
                finality.Candidate(
                    line, item.session, checksum, bar.provider_final, bar.published_at
                )
            )
        evidence = finality.BatchEvidence(received_at)
        decisions = finality.evaluate_finality(candidates, policy, evidence)
        issues = list(sessions.issues)
        incoming = []
        for entry, candidate, decision in zip(
            sessions.scheduled, candidates, decisions, strict=True
        ):
            row, session = entry.row, entry.session
            if decision.state == finality.FinalityState.QUARANTINE:
                issue = RowIssue(
                    str(row.line),
                    "ROW",
                    decision.reason,
                    Severity.ERROR,
                    Disposition.QUARANTINE,
                    "The row has ineligible finality evidence.",
                )
                issues.append(issue)
                continue
            assert session.end is not None and session.start is not None
            assert decision.evidence_kind is not None
            incoming.append(
                IncomingBar(
                    row.session_date,
                    session.end,
                    session.start,
                    row.line,
                    BarValues(row.open, row.high, row.low, row.close, row.volume),
                    decision.state == finality.FinalityState.FINAL,
                    decision.evidence_kind,
                    published_at=bars[row.line - 1].published_at,
                    witness_from=session.finality_boundary
                    if decision.evidence_kind == finality.EvidenceKind.LATER_ROW
                    else None,
                    may_witness=finality.may_witness(candidate, policy, evidence),
                )
            )
        notes = tuple(
            SourceRowNote(int(issue.location), "REJECTED", issue.rule)
            for issue in issues
            if issue.disposition == Disposition.QUARANTINE
        )
        return BatchRequest(
            request.series_id,
            "SYNC",
            checksum,
            provider,
            "provider-v1",
            tuple(incoming),
            tuple(issues),
            notes,
            len(bars),
            request.actor,
            request.grant_version,
            received_at=received_at,
        )

    def commit(self, batch: BatchRequest) -> Receipt:
        """Commit through the revision writer or return the previous receipt."""
        return self._writer.commit(batch)
