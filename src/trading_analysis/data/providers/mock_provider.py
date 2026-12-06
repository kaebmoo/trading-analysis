"""Offline scripted market data adapter."""

from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from itertools import pairwise

from trading_analysis.data.providers import base


def _valid_bar(bar: base.ProviderBar) -> bool:
    prices = (bar.open, bar.high, bar.low, bar.close)
    return (
        all(price.is_finite() for price in prices)
        and 0 < bar.low <= min(bar.open, bar.close) <= max(bar.open, bar.close) <= bar.high
        and (bar.volume is None or (bar.volume.is_finite() and bar.volume >= 0))
        and (bar.published_at is None or bar.published_at.utcoffset() == timedelta(0))
    )


class MockProvider:
    """Return validated scripted bars and record attempted calls in order."""

    def __init__(
        self,
        bars: Mapping[str, Sequence[base.ProviderBar]],
        *,
        max_page: int = 500,
        name: str = "mock",
        capabilities: base.ProviderCapabilities | None = None,
    ) -> None:
        self.name = name
        self.capabilities = capabilities or base.ProviderCapabilities(
            frozenset({"1D"}), "unreliable", True, max_page
        )
        if self.capabilities.max_page <= 0:
            raise base.InvalidProviderRequestError
        self.calls: list[tuple[str, ...]] = []
        self._available = True
        self._bars = {symbol: tuple(series) for symbol, series in bars.items()}
        for series in self._bars.values():
            if any(not _valid_bar(bar) for bar in series) or any(
                a.session_date >= b.session_date for a, b in pairwise(series)
            ):
                raise base.InvalidProviderDataError

    def set_available(self, available: bool) -> None:
        """Control the scripted source's availability."""
        self._available = available

    def _check_available_market(self, symbol: str, timeframe: str) -> None:
        if not self._available:
            raise base.ProviderUnavailableError
        base._check_market(symbol, timeframe, self._bars)

    def fetch_history(
        self, symbol: str, timeframe: str, start: date, end: date, *, page_token: str | None = None
    ) -> base.HistoryPage:
        call = ("fetch_history", symbol, timeframe, start.isoformat(), end.isoformat())
        self.calls.append(call if page_token is None else (*call, page_token))
        self._check_available_market(symbol, timeframe)
        request = base._HistoryRequest(symbol, timeframe, start, end)
        return request.page(self.name, self._bars[symbol], self.capabilities.max_page, page_token)

    def fetch_latest(self, symbol: str, timeframe: str) -> base.ProviderBar:
        self.calls.append(("fetch_latest", symbol, timeframe))
        self._check_available_market(symbol, timeframe)
        return base._latest(self._bars[symbol])

    def health_check(self) -> base.ProviderHealth:
        self.calls.append(("health_check",))
        return base._health(self.name, self._available)
