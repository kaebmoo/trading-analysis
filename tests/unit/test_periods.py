"""Hand fixtures for period aggregation and calendar labels."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal, localcontext
from uuid import UUID

import pytest

from trading_analysis.core.errors import InvalidInputError
from trading_analysis.domain.periods import (
    PeriodInput,
    UnsupportedTimeframeError,
    aggregate,
    period_bounds,
)
from trading_analysis.domain.sessions import SessionResolution

MON, TUE, WED, THU = (date(2024, 1, day) for day in (1, 2, 3, 4))
START = datetime(2024, 1, 1, 9, tzinfo=UTC)
OPENS = tuple(
    SessionResolution("OPEN", label, START + timedelta(days=i), START + timedelta(days=i, hours=8))
    for i, label in enumerate((MON, TUE, WED))
)


def _input(label: date, identity: int, prices: tuple[int, int, int, int, int]) -> PeriodInput:
    open_, high, low, close, volume = map(Decimal, prices)
    return PeriodInput(
        label, UUID(int=identity), UUID(int=identity + 1), open_, high, low, close, volume, True
    )


FIRST = _input(MON, 1, (10, 12, 9, 11, 4))
SECOND = _input(TUE, 3, (11, 15, 10, 14, 5))
THIRD = replace(SECOND, session_date=WED, bar_id=UUID(int=5), revision_id=UUID(int=6))


@pytest.mark.parametrize(
    "reliable, volume, total", [(True, 5, 9), (True, None, None), (False, 5, None)]
)
def test_tc_009a_hand_aggregation(reliable: bool, volume: int | None, total: int | None) -> None:
    bars = [FIRST, replace(SECOND, volume=Decimal(volume) if volume is not None else None)]
    candle = aggregate(MON, TUE, OPENS[:2], bars, reliable_volume=reliable)
    assert candle is not None and candle.is_final
    assert (candle.open, candle.high, candle.low, candle.close) == tuple(
        map(Decimal, (10, 15, 9, 14))
    )
    assert candle.volume == (Decimal(total) if total is not None else None)
    assert (candle.scheduled_start, candle.timestamp) == (
        START,
        datetime(2024, 1, 2, 17, tzinfo=UTC),
    )
    assert candle.aggregate_inputs == (
        (MON, UUID(int=1), UUID(int=2)),
        (TUE, UUID(int=3), UUID(int=4)),
    )
    assert candle.missing == candle.anomalies == ()
    assert aggregate(MON, TUE, OPENS[:2], bars[::-1], reliable_volume=reliable) == candle


def test_tc_009a_volume_retains_all_digits() -> None:
    volume = Decimal("999999999999999999.999999999999")
    with localcontext() as context:
        context.prec = 3
        candle = aggregate(
            MON,
            TUE,
            OPENS[:2],
            [replace(FIRST, volume=volume), replace(SECOND, volume=volume)],
            reliable_volume=True,
        )
    assert candle is not None and candle.volume == Decimal("1999999999999999999.999999999998")


@pytest.mark.parametrize("timeframe", ["4H", "1H", "15m", "1D", "", "1w"])
def test_tc_009a_unsupported_timeframe(timeframe: str) -> None:
    with pytest.raises(UnsupportedTimeframeError, match="Daily inputs cannot produce") as error:
        period_bounds(MON, timeframe)
    assert isinstance(error.value, InvalidInputError)
    assert error.value.rule == "UNSUPPORTED_TIMEFRAME"


@pytest.mark.parametrize("missing", [MON, TUE, WED])
def test_tc_009b_missing_edge_or_interior(missing: date) -> None:
    bars = [bar for bar in (FIRST, SECOND, THIRD) if bar.session_date != missing]
    candle = aggregate(MON, WED, OPENS, bars, reliable_volume=True)
    assert candle is not None and not candle.is_final
    assert candle.missing == ((missing, "MISSING"),)
    assert (candle.scheduled_start, candle.timestamp) == (
        START,
        datetime(2024, 1, 3, 17, tzinfo=UTC),
    )


def test_tc_009b_partial_and_empty() -> None:
    candle = aggregate(
        MON, TUE, OPENS[:2], [FIRST, replace(SECOND, is_final=False)], reliable_volume=True
    )
    assert candle is not None and not candle.is_final
    assert candle.missing == ((TUE, "PARTIAL"),)
    assert (candle.high, candle.close, candle.volume) == (Decimal(15), Decimal(14), Decimal(9))
    assert aggregate(MON, TUE, OPENS[:2], [], reliable_volume=True) is None


def test_tc_009b_non_open_labels() -> None:
    closed = SessionResolution("CLOSED", TUE)
    candle = aggregate(MON, TUE, [OPENS[0], closed], [FIRST, SECOND], reliable_volume=True)
    assert candle is not None and candle.is_final
    assert candle.anomalies == (TUE,)
    assert candle.missing == ()
    assert (candle.high, candle.close, candle.volume) == (Decimal(12), Decimal(11), Decimal(4))
    assert aggregate(TUE, TUE, [closed], [SECOND], reliable_volume=True) is None
    unresolved = [SessionResolution("OUTSIDE_COVERAGE", WED), SessionResolution("NO_PROFILE", THU)]
    incomplete = aggregate(MON, THU, [OPENS[0], closed, *unresolved], [FIRST], reliable_volume=True)
    assert incomplete is not None and not incomplete.is_final
    assert incomplete.missing == ((WED, "OUTSIDE_COVERAGE"), (THU, "NO_PROFILE"))


@pytest.mark.parametrize(
    "timeframe, label, first, last",
    [
        ("1W", "2024-05-01", "2024-04-29", "2024-05-05"),
        ("1W", "2024-12-30", "2024-12-30", "2025-01-05"),
        ("1W", "2025-01-05", "2024-12-30", "2025-01-05"),
        ("1M", "2024-02-06", "2024-02-01", "2024-02-29"),
        ("1M", "2025-02-06", "2025-02-01", "2025-02-28"),
    ],
)
def test_tc_009b_period_bounds(timeframe: str, label: str, first: str, last: str) -> None:
    assert period_bounds(date.fromisoformat(label), timeframe) == (
        date.fromisoformat(first),
        date.fromisoformat(last),
    )
