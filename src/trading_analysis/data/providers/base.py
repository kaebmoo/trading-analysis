"""Typed market data boundary and shared rules for offline daily adapters."""

from collections.abc import Container
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import ClassVar, Literal, Protocol, runtime_checkable

from trading_analysis.core.canonical import canonical_hash
from trading_analysis.core.errors import (
    ConfigurationError,
    InvalidInputError,
    TradingAnalysisError,
    UnavailableError,
)


@dataclass(frozen=True)
class ProviderBar:
    """Source OHLCV and finality evidence for one session label."""

    session_date: date
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal | None
    provider_final: bool | None
    published_at: datetime | None


@dataclass(frozen=True)
class HistoryPage:
    """Ascending bars for one history page."""

    provider: str
    symbol: str
    timeframe: str
    bars: tuple[ProviderBar, ...]
    next_token: str | None


@dataclass(frozen=True)
class ProviderHealth:
    provider: str
    available: bool
    code: str


@dataclass(frozen=True)
class ProviderCapabilities:
    timeframes: frozenset[str]
    volume: Literal["none", "unreliable", "reliable"]
    states_finality: bool
    max_page: int


@runtime_checkable
class MarketDataProvider(Protocol):
    name: str
    capabilities: ProviderCapabilities

    def fetch_history(
        self, symbol: str, timeframe: str, start: date, end: date, *, page_token: str | None = None
    ) -> HistoryPage:
        """Return a page of session labels in [start, end)."""

    def fetch_latest(self, symbol: str, timeframe: str) -> ProviderBar:
        """Return the greatest session label, which may be partial."""

    def health_check(self) -> ProviderHealth:
        """Report availability using a safe status code."""


class _ProviderError(TradingAnalysisError):
    """Initialize provider errors with their fixed, safe diagnostics."""

    message: ClassVar[str]

    def __init__(self) -> None:
        super().__init__(self.message)


class UnknownProviderSymbolError(_ProviderError, InvalidInputError):
    code, message = "UNKNOWN_PROVIDER_SYMBOL", "The provider symbol is unknown."


class UnsupportedIntervalError(_ProviderError, InvalidInputError):
    code, message = "UNSUPPORTED_INTERVAL", "The provider interval is unsupported."


class InvalidProviderRequestError(_ProviderError, InvalidInputError):
    code, message = "INVALID_PROVIDER_REQUEST", "The provider range or pagination input is invalid."


class ProviderUnavailableError(_ProviderError, UnavailableError):
    code, message = "PROVIDER_UNAVAILABLE", "The provider source is unavailable."


class ProviderNotConfiguredError(_ProviderError, UnavailableError):
    """The selected series has no injected adapter."""

    code, message = "PROVIDER_NOT_CONFIGURED", "No provider adapter is configured for this series."


class InvalidProviderDataError(_ProviderError, UnavailableError):
    code, message = "PROVIDER_DATA_INVALID", "The provider data failed validation."


class NoProviderDataError(_ProviderError, UnavailableError):
    code, message = "PROVIDER_NO_DATA", "The provider has no bar for this symbol."


class ExternalProvidersDisabledError(_ProviderError, ConfigurationError):
    code, message = "EXTERNAL_PROVIDERS_DISABLED", "External provider connections are disabled."


class ProviderQuotaError(_ProviderError, UnavailableError):
    code, message = "PROVIDER_QUOTA_EXHAUSTED", "The provider request quota is exhausted."


class ProviderCostCapError(_ProviderError, UnavailableError):
    code, message = "PROVIDER_COST_CAP", "The provider cost cap has been reached."


class ProviderRateLimitedError(_ProviderError, UnavailableError):
    code, message = "PROVIDER_RATE_LIMITED", "The provider throttled the request."


class ProviderRejectedError(_ProviderError, UnavailableError):
    code, message = "PROVIDER_REJECTED", "The provider rejected the request."


class ProviderAuthError(_ProviderError, UnavailableError):
    code, message = "PROVIDER_AUTH_FAILED", "Provider authentication or entitlement failed."


def validate_bar(bar: ProviderBar) -> bool:
    """Check finite, ordered spot prices, volume and UTC publication time."""
    prices = (bar.open, bar.high, bar.low, bar.close)
    return (
        all(price.is_finite() for price in prices)
        and 0 < bar.low <= min(bar.open, bar.close) <= max(bar.open, bar.close) <= bar.high
        and (bar.volume is None or (bar.volume.is_finite() and bar.volume >= 0))
        and (bar.published_at is None or bar.published_at.utcoffset() == timedelta(0))
    )


def _check_market(symbol: str, timeframe: str, symbols: Container[str]) -> None:
    if symbol not in symbols:
        raise UnknownProviderSymbolError
    if timeframe != "1D":
        raise UnsupportedIntervalError


def _latest(bars: tuple[ProviderBar, ...]) -> ProviderBar:
    if not bars:
        raise NoProviderDataError
    return bars[-1]


def _health(provider: str, available: bool) -> ProviderHealth:
    return ProviderHealth(provider, available, "OK" if available else "SOURCE_UNAVAILABLE")


@dataclass(frozen=True)
class _HistoryRequest:
    symbol: str
    timeframe: str
    start: date
    end: date

    def __post_init__(self) -> None:
        if self.start >= self.end:
            raise InvalidProviderRequestError

    def page(
        self, provider: str, bars: tuple[ProviderBar, ...], max_page: int, token: str | None
    ) -> HistoryPage:
        eligible = tuple(bar for bar in bars if self.start <= bar.session_date < self.end)
        offset = 0
        next_token = None
        if token is not None or len(eligible) > max_page:
            # A cursor continues one source edition. Any reloaded bar field that differs,
            # in range or not, rejects it, so pages never combine two editions.
            # ponytail: hashes the whole source per page, same order as its reload.
            # Cache per edition if large paged syncs become slow.
            edition = [asdict(bar) for bar in bars]
            scope = canonical_hash(
                (self.symbol, self.timeframe, self.start, self.end, max_page, edition)
            )

            def cursor(index: int) -> str:
                return f"{index}:{canonical_hash((scope, index))}"

            if token is not None:
                index = token.partition(":")[0]
                if not index.isdecimal() or len(index) > len(str(len(eligible))):
                    raise InvalidProviderRequestError
                offset = int(index)
                if not 0 < offset < len(eligible) or offset % max_page or token != cursor(offset):
                    raise InvalidProviderRequestError
            if offset + max_page < len(eligible):
                next_token = cursor(offset + max_page)
        return HistoryPage(
            provider, self.symbol, self.timeframe, eligible[offset : offset + max_page], next_token
        )
