"""Compute period candles from selected daily bars and resolved sessions."""

from calendar import monthrange
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Context, Decimal, localcontext
from uuid import UUID

from trading_analysis.core.canonical import canonical_hash
from trading_analysis.core.errors import InvalidInputError
from trading_analysis.domain.sessions import SessionResolution


class UnsupportedTimeframeError(InvalidInputError):
    """Daily selections support weekly and monthly aggregation only."""

    rule = "UNSUPPORTED_TIMEFRAME"

    def __init__(self) -> None:
        super().__init__("Daily inputs cannot produce the requested timeframe")


@dataclass(frozen=True)
class PeriodInput:
    session_date: date
    bar_id: UUID
    revision_id: UUID
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal | None
    is_final: bool


@dataclass(frozen=True)
class PeriodAggregate:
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
    withdrawals: tuple[tuple[date, UUID], ...] = ()


def aggregate_reference(
    *,
    series_id: UUID,
    timeframe: str,
    period_start: date,
    period_end: date,
    profile_hash: str,
    children: Sequence[tuple[date, UUID, UUID]],
    missing: Sequence[tuple[date, str]],
    withdrawals: Sequence[tuple[date, UUID]],
    is_final: bool,
) -> str:
    """Hash the ordered evidence and immutable definitions of one period bar."""
    return canonical_hash(
        {
            "kind": "period-aggregate",
            "version": 1,
            "aggregation": "ohlcv-first-max-min-last-sum@1",
            "series_id": series_id,
            "timeframe": timeframe,
            "period_start": period_start,
            "period_end": period_end,
            "profile_hash": profile_hash,
            "children": children,
            "missing": missing,
            "withdrawals": withdrawals,
            "is_final": is_final,
        }
    )


def period_bounds(label: date, timeframe: str) -> tuple[date, date]:
    """Return inclusive ISO-week or calendar-month labels."""
    if timeframe == "1W":
        monday = label - timedelta(days=label.weekday())
        try:
            return monday, monday + timedelta(days=6)
        except OverflowError:
            raise InvalidInputError("The week exceeds the supported date range") from None
    if timeframe == "1M":
        return label.replace(day=1), label.replace(day=monthrange(label.year, label.month)[1])
    raise UnsupportedTimeframeError()


def _volume(children: Sequence[PeriodInput], reliable: bool) -> Decimal | None:
    if not reliable:
        return None
    volumes = [child.volume for child in children if child.volume is not None]
    if len(volumes) != len(children):
        return None
    highest = max(value.adjusted() for value in volumes)
    lowest = min(value.adjusted() - len(value.as_tuple().digits) + 1 for value in volumes)
    # A period has at most 31 children, so two extra digits cover any carry.
    with localcontext(Context(prec=highest - lowest + 3)):
        return sum(volumes, Decimal(0))


def aggregate(
    first: date,
    last: date,
    sessions: Sequence[SessionResolution],
    bars: Sequence[PeriodInput],
    *,
    reliable_volume: bool,
    withdrawn: Mapping[date, UUID] | None = None,
) -> PeriodAggregate | None:
    """Aggregate one period from one selected daily state per label."""
    selected = {bar.session_date: bar for bar in bars if first <= bar.session_date <= last}
    missing: list[tuple[date, str]] = []
    withdrawals: list[tuple[date, UUID]] = []
    expected: list[tuple[datetime, date, datetime]] = []
    for session in sessions:
        label = session.label
        if session.status == "OPEN":
            assert session.start is not None and session.end is not None
            expected.append((session.end, label, session.start))
            child = selected.get(label)
            withdrawal = withdrawn.get(label) if withdrawn is not None else None
            if withdrawal is not None:
                missing.append((label, "WITHDRAWN"))
                withdrawals.append((label, withdrawal))
            elif child is None:
                missing.append((label, "MISSING"))
            elif not child.is_final:
                missing.append((label, "PARTIAL"))
        elif session.status != "CLOSED":
            missing.append((label, session.status))

    expected.sort()
    children = [selected[label] for _, label, _ in expected if label in selected]
    if not children:
        return None
    return PeriodAggregate(
        scheduled_start=min(start for _, _, start in expected),
        timestamp=expected[-1][0],
        open=children[0].open,
        high=max(child.high for child in children),
        low=min(child.low for child in children),
        close=children[-1].close,
        volume=_volume(children, reliable_volume),
        is_final=not missing,
        missing=tuple(sorted(missing)),
        aggregate_inputs=tuple(
            (child.session_date, child.bar_id, child.revision_id) for child in children
        ),
        anomalies=tuple(sorted(selected.keys() - {label for _, label, _ in expected})),
        withdrawals=tuple(sorted(withdrawals)),
    )
