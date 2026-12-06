"""Connection-scoped access to market receipts, bars and revisions."""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime
from itertools import batched
from typing import Any
from uuid import UUID

from sqlalchemy import Connection, func, select

from trading_analysis.database import schema
from trading_analysis.domain.bars import Disposition, RowIssue, Severity
from trading_analysis.domain.revisions import CurrentRevision


@dataclass(frozen=True)
class StoredBar:
    bar_id: UUID
    timestamp: datetime
    session_start: datetime
    revision: CurrentRevision | None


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
