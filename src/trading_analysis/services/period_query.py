"""Compute weekly and monthly market data using one daily selection."""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from itertools import groupby
from uuid import UUID

from sqlalchemy import Engine

from trading_analysis.core.clock import system_clock
from trading_analysis.core.errors import InvalidInputError
from trading_analysis.data.repositories.registry import fetch_series
from trading_analysis.domain.periods import (
    PeriodInput,
    aggregate,
    aggregate_reference,
    period_bounds,
)
from trading_analysis.domain.registry import SeriesNotFoundError, volume_kind
from trading_analysis.domain.sessions import SessionProfile, SessionResolution, expected_sessions
from trading_analysis.services.market_query import DailyQuery, MarketQueryService
from trading_analysis.services.profiles import ProfileService

_MAX_DATES = 3660


@dataclass(frozen=True)
class PeriodQuery:
    series_id: UUID
    timeframe: str
    first: date
    last: date
    as_of: datetime | None = None
    watermark: int | None = None
    include_incomplete: bool = False


@dataclass(frozen=True)
class PeriodBar:
    instrument_id: UUID
    series_id: UUID
    source: str
    timeframe: str
    period_start: date
    period_end: date
    scheduled_start: datetime
    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal | None
    is_final: bool
    missing: tuple[tuple[date, str], ...]
    aggregate_inputs: tuple[tuple[date, UUID, UUID], ...]
    anomalies: tuple[date, ...]
    withdrawals: tuple[tuple[date, UUID], ...]
    knowledge_time: datetime | None
    aggregate_ref: str


@dataclass(frozen=True)
class PeriodResult:
    bars: tuple[PeriodBar, ...]
    watermark: int
    as_of: datetime | None
    timestamp_only: bool


def _sessions(profile: SessionProfile, first: date, last: date) -> Iterator[SessionResolution]:
    # Widening a valid request can exceed the resolver's per-call limit.
    for start in range(first.toordinal(), last.toordinal() + 1, _MAX_DATES):
        end = min(start + _MAX_DATES - 1, last.toordinal())
        yield from expected_sessions(profile, date.fromordinal(start), date.fromordinal(end))


class PeriodQueryService:
    """Project scheduled periods for an already authorized caller."""

    def __init__(self, engine: Engine, queries: MarketQueryService) -> None:
        self._engine = engine
        self._queries = queries
        self._profiles = ProfileService(engine, clock=system_clock)

    def periods(self, query: PeriodQuery) -> PeriodResult:
        """Read one pinned daily result and combine its children into scheduled periods."""
        first, _ = period_bounds(query.first, query.timeframe)
        if query.first > query.last:
            raise InvalidInputError("The first session date must not follow the last")
        if (query.last - query.first).days >= _MAX_DATES:
            raise InvalidInputError("The period query range exceeds 3660 calendar dates")
        _, last = period_bounds(query.last, query.timeframe)

        with self._engine.connect() as conn:
            series = fetch_series(conn, query.series_id)
        if series is None:
            raise SeriesNotFoundError("The requested series does not exist")
        profile = self._profiles.get_profile(series.profile_id)
        reliable = volume_kind(series.capabilities) == "reliable"
        sessions = list(_sessions(profile, first, last))
        daily = self._queries.daily(
            DailyQuery(
                query.series_id, first, last, query.as_of, query.watermark, include_partial=True
            )
        )
        inputs = {
            bar.session_date: PeriodInput(
                bar.session_date,
                bar.bar_id,
                bar.revision_id,
                bar.open,
                bar.high,
                bar.low,
                bar.close,
                bar.volume,
                bar.is_final,
            )
            for bar in daily.bars
        }
        availability = {bar.session_date: bar.available_at for bar in daily.bars}
        withdrawn = {label: revision_id for label, _, revision_id in daily.withdrawn}
        bars = []
        for (start, end), group in groupby(
            sessions, key=lambda session: period_bounds(session.label, query.timeframe)
        ):
            resolved = list(group)
            children = [inputs[s.label] for s in resolved if s.label in inputs]
            candle = aggregate(
                start, end, resolved, children, reliable_volume=reliable, withdrawn=withdrawn
            )
            if candle is not None and (candle.is_final or query.include_incomplete):
                knowledge_time = None
                if candle.is_final:
                    knowledge_time = max(
                        candle.timestamp,
                        profile.available_at,
                        *(availability[label] for label, _, _ in candle.aggregate_inputs),
                    )
                bars.append(
                    PeriodBar(
                        series.instrument_id,
                        series.id,
                        series.provider,
                        query.timeframe,
                        start,
                        end,
                        candle.scheduled_start,
                        candle.timestamp,
                        candle.open,
                        candle.high,
                        candle.low,
                        candle.close,
                        candle.volume,
                        candle.is_final,
                        candle.missing,
                        candle.aggregate_inputs,
                        candle.anomalies,
                        candle.withdrawals,
                        knowledge_time,
                        aggregate_reference(
                            series_id=series.id,
                            timeframe=query.timeframe,
                            period_start=start,
                            period_end=end,
                            profile_hash=profile.profile_hash,
                            children=candle.aggregate_inputs,
                            missing=candle.missing,
                            withdrawals=candle.withdrawals,
                            is_final=candle.is_final,
                        ),
                    )
                )
        return PeriodResult(tuple(bars), daily.watermark, daily.as_of, daily.timestamp_only)
