"""Connection-scoped access to market receipts, bars and revisions."""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from itertools import batched
from typing import Any, cast
from uuid import UUID

from sqlalchemy import Connection, func, or_, select
from sqlalchemy.engine import MappingResult

from trading_analysis.database import schema
from trading_analysis.domain.bars import Disposition, RowIssue, Severity
from trading_analysis.domain.revisions import CurrentRevision


@dataclass(frozen=True)
class StoredBar:
    bar_id: UUID
    timestamp: datetime
    session_start: datetime
    revision: CurrentRevision | None


@dataclass(frozen=True)
class UnmarkedReceipt:
    id: UUID
    generation: int
    imported_at: datetime


def lock_series(conn: Connection, series_id: UUID) -> int | None:
    """Take the write lock before reading the series generation."""
    table = schema.series
    key, column = table.c.id == series_id, table.c.generation
    if conn.dialect.name == "sqlite":
        update = table.update().where(key).values(generation=column).returning(column)
        result = conn.execute(update)
    else:
        result = conn.execute(select(column).where(key).with_for_update())
    generation = result.scalar_one_or_none()
    return int(generation) if generation is not None else None


def series_identity(conn: Connection, series_id: UUID) -> tuple[str, str]:
    series, profiles = schema.series, schema.session_profiles
    row = conn.execute(
        select(series.c.definition_hash, profiles.c.profile_hash)
        .select_from(series.join(profiles))
        .where(series.c.id == series_id)
    ).one()
    return row.definition_hash, row.profile_hash


def find_receipt(
    conn: Connection, series_id: UUID, request_digest: str
) -> tuple[dict[str, Any], tuple[RowIssue, ...]] | None:
    receipts = schema.data_imports.c
    matches = (receipts.series_id == series_id) & (receipts.request_digest == request_digest)
    row = conn.execute(select(schema.data_imports).where(matches)).mappings().one_or_none()
    if row is None:
        return None
    issues = schema.data_quality_issues.c
    query = (
        select(schema.data_quality_issues)
        .where(issues.import_id == row.id)
        .order_by(issues.location, issues.field, issues.rule)
    )
    return dict(row), tuple(
        RowIssue(
            r.location, r.field, r.rule, Severity(r.severity), Disposition(r.disposition), r.detail
        )
        for r in conn.execute(query)
    )


def has_receipt_source(
    conn: Connection, series_id: UUID, parser_version: str, source_name: str
) -> bool:
    receipts = schema.data_imports.c
    query = select(receipts.id).where(
        receipts.series_id == series_id,
        receipts.parser_version == parser_version,
        receipts.source_name == source_name,
    )
    return conn.scalar(select(query.exists())) is True


def unmarked_receipts(conn: Connection, series_id: UUID) -> list[UnmarkedReceipt]:
    receipts = schema.data_imports.c
    query = (
        select(receipts.id, receipts.generation, receipts.imported_at)
        .where(receipts.series_id == series_id, receipts.available_at.is_(None))
        .order_by(receipts.generation)
    )
    return [UnmarkedReceipt(*row) for row in conn.execute(query)]


def last_marker(conn: Connection, series_id: UUID) -> datetime | None:
    receipts = schema.data_imports.c
    query = (
        select(receipts.available_at)
        .where(receipts.series_id == series_id, receipts.available_at.is_not(None))
        .order_by(receipts.available_at.desc())
        .limit(1)
    )
    return cast(datetime | None, conn.scalar(query))


def visible_generation(conn: Connection, series_id: UUID) -> int:
    """Return the last generation in the series' fully marked prefix."""
    receipts = schema.data_imports.c
    first_unmarked = (
        select(func.min(receipts.generation))
        .where(receipts.series_id == series_id, receipts.available_at.is_(None))
        .scalar_subquery()
    )
    query = select(func.coalesce(func.max(receipts.generation), 0)).where(
        receipts.series_id == series_id,
        or_(first_unmarked.is_(None), receipts.generation < first_unmarked),
    )
    return int(conn.execute(query).scalar_one())


def generation_at(conn: Connection, series_id: UUID, as_of: datetime) -> int:
    """Return the last generation in the prefix marked by the cutoff."""
    receipts = schema.data_imports.c
    first_ineligible = (
        select(func.min(receipts.generation))
        .where(
            receipts.series_id == series_id,
            or_(receipts.available_at.is_(None), receipts.available_at > as_of),
        )
        .scalar_subquery()
    )
    query = select(func.coalesce(func.max(receipts.generation), 0)).where(
        receipts.series_id == series_id,
        or_(first_ineligible.is_(None), receipts.generation < first_ineligible),
    )
    return int(conn.execute(query).scalar_one())


def daily_candidates(
    conn: Connection, series_id: UUID, watermark: int, first: date | None, last: date | None
) -> MappingResult:
    """Read marked daily revisions within the bounds, newest first per session."""
    bar_table, revision_table = schema.market_data, schema.market_data_revisions
    receipt_table, series_table = schema.data_imports, schema.series
    profile_table = schema.session_profiles
    bars, revs, receipts = bar_table.c, revision_table.c, receipt_table.c
    series, profiles = series_table.c, profile_table.c
    query = (
        select(
            series.instrument_id,
            bars.timeframe,
            bars.timestamp,
            bars.session_date,
            revs.open,
            revs.high,
            revs.low,
            revs.close,
            revs.volume,
            revs.is_final,
            series.provider.label("source"),
            receipts.imported_at,
            revs.revision_no.label("data_revision"),
            bars.series_id,
            bars.id.label("bar_id"),
            revs.id.label("revision_id"),
            receipts.available_at.label("recorded_at"),
            receipts.generation,
            revs.evidence_kind,
            revs.withdrawn,
            revs.published_at,
            profiles.available_at.label("profile_available_at"),
            profiles.grace_seconds,
        )
        .select_from(
            bar_table.join(revision_table, revs.bar_id == bars.id)
            .join(
                receipt_table,
                (revs.import_id == receipts.id) & (bars.series_id == receipts.series_id),
            )
            .join(series_table, bars.series_id == series.id)
            .join(profile_table, series.profile_id == profiles.id)
        )
        .where(
            bars.series_id == series_id,
            bars.timeframe == "1D",
            receipts.available_at.is_not(None),
            receipts.generation <= watermark,
        )
        .order_by(bars.session_date, revs.revision_no.desc())
    )
    if first is not None:
        query = query.where(bars.session_date >= first)
    if last is not None:
        query = query.where(bars.session_date <= last)
    return conn.execute(query).mappings()


def receipt_marker(conn: Connection, receipt_id: UUID) -> datetime | None:
    receipts = schema.data_imports.c
    return cast(
        datetime | None, conn.scalar(select(receipts.available_at).where(receipts.id == receipt_id))
    )


def current_revisions(
    conn: Connection, series_id: UUID, session_dates: Collection[date]
) -> dict[date, StoredBar]:
    bar_table, revision_table = schema.market_data, schema.market_data_revisions
    bars, revisions = bar_table.c, revision_table.c
    latest = (
        select(func.max(revisions.revision_no))
        .where(revisions.bar_id == bars.id)
        .correlate(bar_table)
        .scalar_subquery()
    )
    match = (revisions.bar_id == bars.id) & (revisions.revision_no == latest)
    query = (
        select(
            bar_table,
            revisions.id.label("revision_id"),
            revisions.revision_no,
            revisions.content_hash,
            revisions.is_final,
            revisions.withdrawn,
        )
        .select_from(bar_table.outerjoin(revision_table, match))
        .where(bars.series_id == series_id, bars.timeframe == "1D")
        .order_by(bars.session_date)
    )
    result = {}
    # Keep each query under both engines' bind parameter limits.
    for labels in batched(sorted(session_dates), 900):
        for row in conn.execute(query.where(bars.session_date.in_(labels))):
            revision = (
                CurrentRevision(
                    row.revision_id, row.revision_no, row.content_hash, row.is_final, row.withdrawn
                )
                if row.revision_id is not None
                else None
            )
            result[row.session_date] = StoredBar(row.id, row.timestamp, row.session_start, revision)
    return result


def insert_receipt(conn: Connection, row: Mapping[str, Any]) -> None:
    conn.execute(schema.data_imports.insert(), row)


def insert_issues(conn: Connection, rows: Sequence[Mapping[str, Any]]) -> None:
    if rows:
        conn.execute(schema.data_quality_issues.insert(), rows)


def insert_bar(conn: Connection, row: Mapping[str, Any]) -> None:
    conn.execute(schema.market_data.insert(), row)


def insert_revision(conn: Connection, row: Mapping[str, Any]) -> None:
    conn.execute(schema.market_data_revisions.insert(), row)


def advance_generation(conn: Connection, series_id: UUID, generation: int) -> None:
    series = schema.series
    conn.execute(series.update().where(series.c.id == series_id).values(generation=generation))


def mark_available(conn: Connection, receipt_id: UUID, instant: datetime) -> bool:
    data_imports = schema.data_imports
    cols = data_imports.c
    result = conn.execute(
        data_imports.update()
        .where(cols.id == receipt_id, cols.available_at.is_(None))
        .values(available_at=instant)
    )
    return result.rowcount == 1
