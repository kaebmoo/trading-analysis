"""Read daily market data at a pinned point in knowledge history."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, fields
from datetime import date, datetime, timedelta
from decimal import Decimal
from itertools import groupby
from operator import itemgetter
from sqlite3 import Connection as SQLiteConnection
from typing import cast
from uuid import UUID

from sqlalchemy import Connection, Engine, RowMapping

from trading_analysis.core.errors import InvalidInputError
from trading_analysis.data.repositories import market_data as repository
from trading_analysis.data.repositories.registry import fetch_series
from trading_analysis.domain.registry import SeriesNotFoundError


@dataclass(frozen=True)
class DailyQuery:
    series_id: UUID
    first: date | None = None
    last: date | None = None
    as_of: datetime | None = None
    watermark: int | None = None
    include_partial: bool = False


@dataclass(frozen=True)
class DailyBar:
    instrument_id: UUID
    timeframe: str
    timestamp: datetime
    session_date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal | None
    is_final: bool
    source: str
    imported_at: datetime
    data_revision: int
    series_id: UUID
    bar_id: UUID
    revision_id: UUID
    recorded_at: datetime
    generation: int
    evidence_kind: str


@dataclass(frozen=True)
class DailyResult:
    bars: tuple[DailyBar, ...]
    watermark: int
    as_of: datetime | None
    timestamp_only: bool


def _watermark(conn: Connection, query: DailyQuery) -> int:
    if query.watermark is None and query.as_of is not None:
        return repository.generation_at(conn, query.series_id, query.as_of)
    visible = repository.visible_generation(conn, query.series_id)
    if query.watermark is None:
        return visible
    if not 0 <= query.watermark <= visible:
        raise InvalidInputError("Watermark must be between zero and the visible generation")
    return query.watermark


def _eligible(row: RowMapping, as_of: datetime | None) -> bool:
    if as_of is None:
        return True
    instants: list[datetime] = [row.recorded_at, row.profile_available_at]
    if row.published_at is not None:
        instants.append(row.published_at)
    # Comparing elapsed time avoids overflowing the datetime at the upper date boundary.
    if row.is_final and as_of - row.timestamp < timedelta(seconds=row.grace_seconds):
        return False
    return max(instants) <= as_of


_BAR_FIELDS = tuple(field.name for field in fields(DailyBar))


def _select_bars(rows: Iterable[RowMapping], query: DailyQuery) -> Iterator[DailyBar]:
    for _, revisions in groupby(rows, key=itemgetter("session_date")):
        selected = next((row for row in revisions if _eligible(row, query.as_of)), None)
        if selected is not None and not selected.withdrawn:
            if selected.is_final or query.include_partial:
                yield DailyBar(**{name: selected[name] for name in _BAR_FIELDS})


class MarketQueryService:
    """Project daily bars for an already authorized caller."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def daily(self, query: DailyQuery) -> DailyResult:
        """Read one snapshot. Raise InvalidInputError or SeriesNotFoundError for bad queries."""
        if query.as_of is not None and query.as_of.utcoffset() != timedelta(0):
            raise InvalidInputError("The as_of cutoff must be UTC-aware")
        if query.first is not None and query.last is not None and query.first > query.last:
            raise InvalidInputError("The first session date must not follow the last")
        with self._engine.connect() as conn:
            if conn.dialect.name == "postgresql":
                conn.execution_options(isolation_level="REPEATABLE READ", postgresql_readonly=True)
            with conn.begin():
                # The default SQLite driver mode does not begin a transaction on SELECT.
                if conn.dialect.name == "sqlite":
                    driver = cast(SQLiteConnection, conn.connection.driver_connection)
                    if not driver.in_transaction:
                        conn.exec_driver_sql("BEGIN")
                if fetch_series(conn, query.series_id) is None:
                    raise SeriesNotFoundError("The requested series does not exist")
                watermark = _watermark(conn, query)
                rows = repository.daily_candidates(
                    conn, query.series_id, watermark, query.first, query.last
                )
                bars = tuple(_select_bars(rows, query))
        return DailyResult(
            bars, watermark, query.as_of, query.as_of is not None and query.watermark is None
        )
