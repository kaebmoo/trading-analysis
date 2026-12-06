"""TC-010b and TC-010c acceptance against a scripted in-process transport."""

from __future__ import annotations

import socket
import sys
from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from inspect import getsource
from random import Random
from typing import TYPE_CHECKING, Any

import httpx
import pytest

from trading_analysis import data as data_package
from trading_analysis.core.errors import ConfigurationError, TradingAnalysisError

if TYPE_CHECKING:
    from trading_analysis.data.providers import base, transport

URL = "https://provider.test/daily"
OK = "OK"
UNAVAILABLE = "PROVIDER_UNAVAILABLE"
QUOTA = "PROVIDER_QUOTA_EXHAUSTED"
COST = "PROVIDER_COST_CAP"
THROTTLED = "PROVIDER_RATE_LIMITED"
INVALID = "PROVIDER_DATA_INVALID"
REJECTED = "PROVIDER_REJECTED"
AUTH = "PROVIDER_AUTH_FAILED"
BODY = {"ok": True}


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    global base, transport

    def fail_socket(*args: object, **kwargs: object) -> None:
        pytest.fail("Provider transport opened a socket")

    monkeypatch.setattr(socket, "socket", fail_socket)
    previous = set(sys.modules)
    from trading_analysis.data.providers import base, transport

    yield
    package = "trading_analysis.data.providers"
    for name in sys.modules.keys() - previous:
        if name == package or name.startswith(f"{package}."):
            del sys.modules[name]
    if package not in previous:
        delattr(data_package, "providers")


type Script = Callable[[httpx.Request], httpx.Response]
type Event = tuple[str, int, int, int | None, int]


class Scripted:
    def __init__(
        self, handler: Script, *, enabled: bool = True, secrets: tuple[str, ...] = (), **policy: Any
    ) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []
        self.requests: list[httpx.Request] = []
        self.events: list[transport.TransportEvent] = []

        def record(request: httpx.Request) -> httpx.Response:
            self.requests.append(request)
            return handler(request)

        self.mock_transport = httpx.MockTransport(record)
        limits = {"minute_budget": 20, "day_budget": 50, **policy}
        self.subject = transport.BoundedTransport(
            self.mock_transport,
            transport.TransportPolicy("scripted", frozenset({"provider.test"}), **limits),
            enabled=enabled,
            monotonic=lambda: self.now,
            sleep=self.sleep,
            random=lambda: 0.5,
            log=self.events.append,
            secrets=secrets,
        )

    def sleep(self, delay: float) -> None:
        self.sleeps.append(delay)
        self.now += delay

    def call(self, expected: Event, url: str = URL, **options: Any) -> TradingAnalysisError | None:
        code, attempts, _, _, _ = expected
        before, sent = len(self.events), len(self.requests)
        error = None
        try:
            assert self.subject.get_json(url, **options) == BODY
            assert code == OK
        except TradingAnalysisError as exc:
            error = exc
            assert exc.code == code
            assert exc.exit_code == (
                2 if code in {"EXTERNAL_PROVIDERS_DISABLED", "INVALID_PROVIDER_REQUEST"} else 4
            )
        assert self.events[before:] == [transport.TransportEvent("scripted", *expected)]
        assert len(self.requests) - sent == attempts
        return error


type MakeScript = Callable[..., Scripted]


@pytest.fixture
def scripted(request: pytest.FixtureRequest) -> MakeScript:
    def make(
        handler: Script = lambda _: httpx.Response(200, json=BODY), **options: Any
    ) -> Scripted:
        script = Scripted(handler, **options)
        request.addfinalizer(script.mock_transport.close)
        return script

    return make


@pytest.mark.parametrize(
    "option,value", [("connect_timeout", 5.1), ("read_timeout", 20.1), ("max_attempts", 4)]
)
def test_tc_010b_invalid_policy(option: str, value: Any) -> None:
    with pytest.raises(ConfigurationError):
        transport.TransportPolicy("scripted", frozenset({"provider.test"}), **{option: value})


@pytest.mark.parametrize(
    "failure",
    [httpx.ReadTimeout, httpx.ConnectTimeout, httpx.ConnectError, 500, 503, 429],
)
@pytest.mark.parametrize(
    ("failures", "latency", "waits"),
    [(1, 562, [0.5625]), (2, 1688, [0.5625, 1.125]), (3, 1688, [0.5625, 1.125])],
)
def test_tc_010b_transient(
    scripted: MakeScript,
    failure: int | type[httpx.RequestError],
    failures: int,
    latency: int,
    waits: list[float],
) -> None:
    remaining = iter([failure] * failures + [200])

    def handler(request: httpx.Request) -> httpx.Response:
        outcome = next(remaining)
        if isinstance(outcome, int):
            return httpx.Response(outcome, json=BODY)
        raise outcome("scripted failure", request=request)

    script = scripted(handler)
    if failures < 3:
        script.call((OK, failures + 1, latency, 200, failures + 1))
    else:
        status = failure if isinstance(failure, int) else None
        script.call((THROTTLED if status == 429 else UNAVAILABLE, 3, latency, status, 3))
    assert script.sleeps == waits
    for request in script.requests:
        assert request.extensions["timeout"] == {"connect": 5, "read": 20, "write": 20, "pool": 5}


@pytest.mark.parametrize(
    ("after", "deadline", "event", "waits"),
    [
        ("4", 60, (OK, 2, 4000, 200, 2), [4.0]),
        ("Sat, 01 Jan 2000 00:00:05 GMT", 60, (OK, 2, 5000, 200, 2), [5.0]),
        ("5", 4, (THROTTLED, 1, 0, 429, 1), []),
        ("-2", 60, (OK, 2, 562, 200, 2), [0.5625]),
    ],
)
def test_tc_010b_retry_after(
    scripted: MakeScript, after: str, deadline: float, event: Event, waits: list[float]
) -> None:
    headers = {"Retry-After": after, "Date": "Sat, 01 Jan 2000 00:00:00 GMT"}
    responses = iter([httpx.Response(429, headers=headers), httpx.Response(200, json=BODY)])
    script = scripted(lambda _: next(responses), deadline=deadline)
    script.call(event)
    assert script.sleeps == waits


@pytest.mark.parametrize(
    "status,code", [(400, REJECTED), (404, REJECTED), (301, REJECTED), (401, AUTH), (403, AUTH)]
)
def test_tc_010b_permanent(scripted: MakeScript, status: int, code: str) -> None:
    script = scripted(lambda _: httpx.Response(status, headers={"Location": URL}))
    script.call((code, 1, 0, status, 1))
    assert script.sleeps == []


@pytest.mark.parametrize(("budget", "window"), [("minute_budget", 60), ("day_budget", 86400)])
def test_tc_010b_window(scripted: MakeScript, budget: str, window: int) -> None:
    script = scripted(**{budget: 3})
    script.call((OK, 1, 0, 200, 1))
    script.call((OK, 1, 0, 200, 2), weight=2)
    script.now = window - 0.001
    script.call((QUOTA, 0, 0, None, 0))
    script.now = window
    script.call((OK, 1, 0, 200, 1))


def test_tc_010b_retry_quota_and_cost(scripted: MakeScript) -> None:
    quota = scripted(lambda _: httpx.Response(503), minute_budget=3)
    quota.call((QUOTA, 1, 562, 503, 2), weight=2)
    zero = scripted(day_budget=0)
    zero.call((QUOTA, 0, 0, None, 0))
    cost = scripted(cost_per_credit=Decimal("0.11"), cost_cap=Decimal("0.34"))
    cost.call((OK, 1, 0, 200, 2), weight=2)
    cost.call((OK, 1, 0, 200, 1))
    cost.now = 86401
    cost.call((COST, 0, 0, None, 0))


def test_tc_010b_seeded_zero_overruns(scripted: MakeScript) -> None:
    rng = Random(121)
    sent: list[tuple[float, int]] = []
    weight = 1

    def handler(_: httpx.Request) -> httpx.Response:
        sent.append((script.now, weight))
        return httpx.Response(503) if rng.randrange(4) == 0 else httpx.Response(200, json=BODY)

    script = scripted(
        handler,
        minute_budget=5,
        day_budget=17,
        cost_per_credit=Decimal("0.07"),
        cost_cap=Decimal("4.50"),
    )
    for index in range(200):
        script.now += rng.choice([0, 5, 30, 61, 3600, 86401])
        weight = rng.randint(1, 4)
        request_count = len(script.requests)
        try:
            assert script.subject.get_json(URL, weight=weight) == {"ok": True}
        except TradingAnalysisError as error:
            assert error.code in {QUOTA, COST, UNAVAILABLE}
        assert len(script.events) == index + 1
        event = script.events[index]
        assert event.attempts == len(script.requests) - request_count
        assert event.credits == event.attempts * weight
    assert {OK, QUOTA, COST} <= {event.code for event in script.events}
    for now, _ in sent:
        assert sum(w for t, w in sent if now - 60 < t <= now) <= 5
        assert sum(w for t, w in sent if now - 86400 < t <= now) <= 17
    assert sum(w for _, w in sent) == 64  # 64 × 0.07 = 4.48, 65 × 0.07 = 4.55.


def test_tc_010b_disabled_and_disallowed(scripted: MakeScript) -> None:
    disabled = scripted(enabled=False)
    error = disabled.call(("EXTERNAL_PROVIDERS_DISABLED", 0, 0, None, 0), url="bad", weight=0)
    assert isinstance(error, ConfigurationError)
    script = scripted()
    for url in ("http://provider.test/daily", "https://example.invalid/daily", "https://[invalid"):
        script.call(("INVALID_PROVIDER_REQUEST", 0, 0, None, 0), url=url)


@pytest.mark.parametrize(
    ("media", "content"),
    [
        ("application/json", b'{"ok":   true}'),
        ("application/json", b"{"),
        ("application/json", b'"\xff"'),
        ("application/json", b"NaN"),
        ("text/plain", b"{}"),
    ],
)
def test_tc_010c_body(scripted: MakeScript, media: str, content: bytes) -> None:
    script = scripted(
        lambda _: httpx.Response(
            200, headers={"Content-Type": media}, stream=httpx.ByteStream(content)
        ),
        max_response_bytes=12,
    )
    script.call((INVALID, 1, 0, 200, 1))
    assert script.sleeps == []


def test_tc_010c_contract_checks() -> None:
    start, end = date(2040, 1, 1), date(2040, 1, 4)
    low, mid, high = Decimal(2), Decimal(3), Decimal(4)
    bar = base.ProviderBar(start, mid, high, low, mid, None, None, None)
    later = replace(bar, session_date=date(2040, 1, 2))
    transport.check_bars([bar, later], start=start, end=end, max_bars=2)
    for bars, limit in (
        ([replace(bar, high=Decimal(1))], 2),
        ([later, bar], 2),
        ([replace(bar, session_date=end)], 2),
        ([bar, later], 1),
    ):
        with pytest.raises(base.InvalidProviderDataError):
            transport.check_bars(bars, start=start, end=end, max_bars=limit)
    for symbol, basis in (("other", "mid"), ("X", "bid")):
        with pytest.raises(base.InvalidProviderDataError):
            transport.check_identity(
                expected_symbol="X", expected_basis="mid", symbol=symbol, basis=basis
            )
    guard = transport.PageGuard(2)
    guard.advance("one")
    with pytest.raises(base.InvalidProviderDataError):
        guard.advance("one")
    guard.advance(None)
    with pytest.raises(base.InvalidProviderDataError):
        guard.advance("three")
    close = datetime(2040, 1, 1, tzinfo=UTC)
    boundary = close + timedelta(seconds=30)
    assert not transport.is_late(session_end=close, grace_seconds=30, observed_at=boundary)
    assert transport.is_late(
        session_end=close, grace_seconds=30, observed_at=boundary + timedelta(microseconds=1)
    )


def test_tc_010c_logs_are_safe(
    scripted: MakeScript,
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
) -> None:
    source = getsource(transport)
    assert "._transport_for_url" not in source and "httpx.Client" not in source
    key = "synthetic-example-header-query-canary"
    body = "synthetic-example-body-canary"
    caplog.set_level("DEBUG")

    def handler(request: httpx.Request) -> httpx.Response:
        if len(script.requests) == 1:
            return httpx.Response(503, content=body, extensions={"reason_phrase": key.encode()})
        raise httpx.ConnectError(f"{request.url} {body}", request=request)

    script = scripted(handler, secrets=(key,))
    error = script.call(
        (UNAVAILABLE, 3, 1688, 503, 3), params={"key": key}, headers={"X-Test-Key": key}
    )
    assert error is not None
    assert error.__context__ is error.__cause__ is None
    for request in script.requests:
        assert request.url.params["key"] == request.headers["X-Test-Key"] == key
    stdout, stderr = capsys.readouterr()
    outputs = str(error), repr(error), repr(script.events), caplog.text, stdout, stderr
    for output in outputs:
        assert key not in output and body not in output and "key=" not in output
