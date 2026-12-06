"""Bounded HTTP transport and response checks for future provider adapters."""

import json
import re
from collections import deque
from collections.abc import Callable, Mapping, Sequence
from contextlib import suppress
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from email.utils import parsedate_to_datetime
from fractions import Fraction
from math import isfinite
from threading import Lock

import httpx

from trading_analysis.core.errors import ConfigurationError
from trading_analysis.data.providers import base


@dataclass(frozen=True)
class TransportPolicy:
    provider: str
    allowed_hosts: frozenset[str]
    connect_timeout: float = 5.0
    read_timeout: float = 20.0
    max_attempts: int = 3
    backoff_base: float = 0.5
    backoff_cap: float = 8.0
    jitter: float = 0.25
    deadline: float = 60.0
    minute_budget: int = 0
    day_budget: int = 0
    cost_per_credit: Decimal = Decimal(0)
    cost_cap: Decimal = Decimal(0)
    max_response_bytes: int = 1_048_576

    def __post_init__(self) -> None:
        time_limits = (self.backoff_base, self.backoff_cap, self.deadline)
        budgets = self.minute_budget, self.day_budget
        costs = self.cost_per_credit, self.cost_cap
        if (
            not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", self.provider)
            or not self.allowed_hosts
            or not all(isfinite(value) and value > 0 for value in time_limits)
            or not 0 < self.connect_timeout <= 5
            or not 0 < self.read_timeout <= 20
            or type(self.max_attempts) is not int
            or not 1 <= self.max_attempts <= 3
            or not isfinite(self.jitter)
            or self.jitter < 0
            or type(self.max_response_bytes) is not int
            or self.max_response_bytes <= 0
            or any(type(budget) is not int or budget < 0 for budget in budgets)
            or any(not cost.is_finite() or cost < 0 for cost in costs)
        ):
            raise ConfigurationError("Invalid provider transport policy.")


@dataclass(frozen=True)
class TransportEvent:
    provider: str
    code: str
    attempts: int
    latency_ms: int
    status: int | None
    credits: int


@dataclass
class _Call:
    deadline: float
    attempts: int = 0
    status: int | None = None
    credits: int = 0


class _Window:
    def __init__(self, seconds: int, budget: int) -> None:
        self.seconds = seconds
        self.budget = budget
        self.entries: deque[tuple[float, int]] = deque()
        self.used = 0

    def permits(self, now: float, weight: int) -> bool:
        while self.entries and self.entries[0][0] <= now - self.seconds:
            self.used -= self.entries.popleft()[1]
        return self.used + weight <= self.budget

    def charge(self, now: float, weight: int) -> None:
        self.entries.append((now, weight))
        self.used += weight


class BoundedTransport:
    """Use an injected, vetted HTTPX transport with a per-instance credit ledger."""

    def __init__(
        self,
        transport: httpx.BaseTransport,
        policy: TransportPolicy,
        *,
        enabled: bool,
        monotonic: Callable[[], float],
        sleep: Callable[[float], None],
        random: Callable[[], float],
        log: Callable[[TransportEvent], None],
        secrets: Sequence[str] = (),
    ) -> None:
        self._transport = transport
        self._policy = policy
        self._enabled = enabled
        self._monotonic = monotonic
        self._sleep = sleep
        self._random = random
        self._log = log
        self._label = "" if any(s and s in policy.provider for s in secrets) else policy.provider
        self._windows = _Window(60, policy.minute_budget), _Window(86400, policy.day_budget)
        self._total = 0
        self._price = Fraction(policy.cost_per_credit)
        self._cap = Fraction(policy.cost_cap)
        self._dispatch_lock = Lock()

    def get_json(
        self,
        url: str,
        *,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
        weight: int = 1,
    ) -> object:
        if not self._enabled:
            error = base.ExternalProvidersDisabledError()
            self._log(TransportEvent(self._label, error.code, 0, 0, None, 0))
            raise error from None
        start = self._monotonic()
        call = _Call(start + self._policy.deadline)
        failure: base._ProviderError | None = None
        result: object = None
        try:
            request = self._request(url, params, headers, weight)
            result = self._get_json(request, call, weight)
        except base._ProviderError as exc:
            # Reconstruct the fixed error after leaving the handler to drop its context.
            failure = type(exc)()
        except Exception:
            failure = base.ProviderUnavailableError()
        latency = round((self._monotonic() - start) * 1000)
        code = "OK" if failure is None else failure.code
        event = TransportEvent(self._label, code, call.attempts, latency, call.status, call.credits)
        self._log(event)
        if failure is not None:
            raise failure from None
        return result

    def _request(
        self,
        value: str,
        params: Mapping[str, str] | None,
        headers: Mapping[str, str] | None,
        weight: int,
    ) -> httpx.Request:
        policy = self._policy
        try:
            url = httpx.URL(value)
            request_headers = httpx.Headers(headers)
            if (
                url.scheme != "https"
                or not url.is_absolute_url
                or url.host not in policy.allowed_hosts
                or url.userinfo
                or "host" in request_headers
                or type(weight) is not int
                or weight <= 0
            ):
                raise base.InvalidProviderRequestError
            request_headers["accept-encoding"] = "identity"
            timeout = httpx.Timeout(
                connect=policy.connect_timeout,
                read=policy.read_timeout,
                write=policy.read_timeout,
                pool=policy.connect_timeout,
            )
            if params:
                url = url.copy_merge_params(params)
            return httpx.Request(
                "GET", url, headers=request_headers, extensions={"timeout": timeout.as_dict()}
            )
        except (httpx.InvalidURL, UnicodeError, ValueError):
            raise base.InvalidProviderRequestError from None

    def _send(
        self, request: httpx.Request, call: _Call, weight: int, last_error: base._ProviderError
    ) -> httpx.Response:
        with self._dispatch_lock:
            now = self._monotonic()
            if now >= call.deadline:
                raise last_error
            if not all(window.permits(now, weight) for window in self._windows):
                raise base.ProviderQuotaError
            if (self._total + weight) * self._price > self._cap:
                raise base.ProviderCostCapError
            for window in self._windows:
                window.charge(now, weight)
            self._total += weight
            call.attempts += 1
            call.credits += weight
            return self._transport.handle_request(request)

    def _get_json(self, request: httpx.Request, call: _Call, weight: int) -> object:
        policy = self._policy
        failure: base._ProviderError = base.ProviderUnavailableError()
        for attempt in range(1, policy.max_attempts + 1):
            retry_after = 0.0
            try:
                response = self._send(request, call, weight, failure)
                try:
                    status = call.status = response.status_code
                    if 200 <= status < 300:
                        return self._read_json(response, call.deadline)
                    if status in (401, 403):
                        raise base.ProviderAuthError
                    if status != 429 and not 500 <= status <= 599:
                        raise base.ProviderRejectedError
                    if status == 429:
                        failure = base.ProviderRateLimitedError()
                    else:
                        failure = base.ProviderUnavailableError()
                    retry_after = _retry_after(response.headers)
                finally:
                    with suppress(httpx.CloseError):
                        response.close()
            except (httpx.ConnectTimeout, httpx.ReadTimeout, httpx.ConnectError, httpx.ReadError):
                failure = base.ProviderUnavailableError()
            except httpx.DecodingError:
                raise base.InvalidProviderDataError from None
            if attempt == policy.max_attempts:
                break
            delay = min(policy.backoff_cap, policy.backoff_base * 2 ** (attempt - 1))
            delay = max(retry_after, delay * (1 + policy.jitter * self._random()))
            if self._monotonic() + delay >= call.deadline:
                break
            self._sleep(delay)
        raise failure

    def _read_json(self, response: httpx.Response, deadline: float) -> object:
        media = response.headers.get("content-type", "").partition(";")[0].strip().lower()
        if media != "application/json" and not (
            media.startswith("application/") and media.endswith("+json")
        ):
            raise base.InvalidProviderDataError
        if response.headers.get("content-encoding", "identity").lower() != "identity":
            raise base.InvalidProviderDataError
        body = bytearray()
        for chunk in response.iter_bytes():
            if self._monotonic() >= deadline:
                raise base.ProviderUnavailableError
            if len(body) + len(chunk) > self._policy.max_response_bytes:
                raise base.InvalidProviderDataError
            body.extend(chunk)
        try:
            result: object = json.loads(body.decode("utf-8"), parse_constant=_invalid_constant)
        except (ValueError, RecursionError):
            raise base.InvalidProviderDataError from None
        if self._monotonic() >= deadline:
            raise base.ProviderUnavailableError
        return result


def _invalid_constant(_: str) -> object:
    raise ValueError


def _retry_after(headers: httpx.Headers) -> float:
    value = headers.get("retry-after", "").strip()
    if value.isascii() and value.isdecimal():
        return float(value)
    if value and "date" in headers:
        # Use the server's Date as the reference without consulting a local wall clock.
        try:
            retry_at = parsedate_to_datetime(value)
            sent_at = parsedate_to_datetime(headers["date"])
            return (retry_at - sent_at).total_seconds()
        except (ValueError, TypeError, OverflowError):
            pass
    return 0.0


def check_identity(*, expected_symbol: str, expected_basis: str, symbol: str, basis: str) -> None:
    if symbol != expected_symbol or basis != expected_basis:
        raise base.InvalidProviderDataError


def check_bars(bars: Sequence[base.ProviderBar], *, start: date, end: date, max_bars: int) -> None:
    if len(bars) > max_bars or start >= end:
        raise base.InvalidProviderDataError
    previous: date | None = None
    for bar in bars:
        label = bar.session_date
        if not start <= label < end or (previous is not None and label <= previous):
            raise base.InvalidProviderDataError
        if not base.validate_bar(bar):
            raise base.InvalidProviderDataError
        previous = label


class PageGuard:
    def __init__(self, max_pages: int) -> None:
        self._max_pages = max_pages
        self._pages = 0
        self._seen: set[str] = set()

    def advance(self, token: str | None) -> None:
        if self._pages >= self._max_pages or token in self._seen:
            raise base.InvalidProviderDataError
        self._pages += 1
        if token is not None:
            self._seen.add(token)


def is_late(*, session_end: datetime, grace_seconds: int, observed_at: datetime) -> bool:
    utc = timedelta(0)
    if session_end.utcoffset() != utc or observed_at.utcoffset() != utc or grace_seconds < 0:
        raise base.InvalidProviderDataError
    return observed_at - session_end > timedelta(seconds=grace_seconds)
