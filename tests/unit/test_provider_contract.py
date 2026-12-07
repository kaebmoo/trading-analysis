"""TC-010a compatibility checks for the two offline daily adapters."""

from __future__ import annotations

import inspect
import os
import socket
import sys
from collections import UserDict
from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING
from unittest.mock import Mock
from uuid import UUID

import pytest

from trading_analysis import data as data_package
from trading_analysis.core.clock import Clock
from trading_analysis.core.errors import TradingAnalysisError
from trading_analysis.data.importers.csv_parser import DisallowedPathError, FileTooLargeError
from trading_analysis.domain.sessions import TZDATA_VERSION, SessionProfile, profile_hash_for

if TYPE_CHECKING:
    from trading_analysis.data.providers import base, csv_provider, mock_provider

SYMBOL = "SYNTH-A"
OTHER = "SYNTH-B"
UNKNOWN = "unmapped-symbol-canary"
PATH_CANARY = "/private/path-canary.csv"
VALUE_CANARY = "row-value-canary"
START, END = date(2048, 9, 14), date(2048, 9, 19)
BEFORE = datetime.fromisoformat("2048-09-18T17:59:59Z")
BOUNDARY = datetime.fromisoformat("2048-09-18T18:00:00Z")
AFTER = datetime.fromisoformat("2048-09-18T18:00:01Z")
FILE = Path(__file__).resolve().parents[1] / "fixtures/csv/provider_five_rows.csv"
HEADER = b"Date,Price,Open,High,Low,Vol.\n"


def expected_bar(
    day: int, prices: tuple[int, int, int, int], volume: int | None
) -> base.ProviderBar:
    open_, high, low, close = map(Decimal, prices)
    amount = Decimal(volume) if volume is not None else None
    return base.ProviderBar(date(2048, 9, day), open_, high, low, close, amount, None, None)


EXPECTED: tuple[base.ProviderBar, ...]


class ClearedEnvironment(UserDict[str, str]):
    def __getitem__(self, key: str) -> str:
        if key.startswith("TRADING_ANALYSIS_"):
            pytest.fail("Provider contract read application environment")
        return super().__getitem__(key)


@pytest.fixture(autouse=True)
def offline(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    # Isolate adapter imports from the CLI's offline import check.
    global base, csv_provider, mock_provider, EXPECTED
    failure = pytest.fail.Exception("Provider contract opened a socket")
    monkeypatch.setattr(socket, "socket", Mock(side_effect=failure))
    monkeypatch.setattr(os, "environ", ClearedEnvironment())
    previous = set(sys.modules)
    from trading_analysis.data.providers import base, csv_provider, mock_provider

    EXPECTED = (
        expected_bar(14, (11, 14, 9, 12), 1200),
        expected_bar(15, (12, 14, 10, 13), 3),
        expected_bar(16, (13, 17, 12, 16), None),
        expected_bar(17, (16, 19, 15, 17), 0),
        expected_bar(18, (18, 20, 17, 19), 2),
    )
    yield
    package = "trading_analysis.data.providers"
    for name in sys.modules.keys() - previous:
        if name == package or name.startswith(f"{package}."):
            del sys.modules[name]
    if package not in previous:
        delattr(data_package, "providers")


@pytest.fixture
def profile() -> SessionProfile:
    rules = {
        "version": 1,
        "weekdays": [1, 2, 3, 4, 5],
        "open": "09:00",
        "close": "17:00",
        "close_day_offset": 0,
        "coverage": {"start": "2048-09-14", "end": "2048-09-20"},
        "exceptions": {},
        "week_start": "monday",
        "finality": {"trusted_evidence": [], "refresh_guarantee": False},
    }
    definition = ("synthetic", "1", "UTC", TZDATA_VERSION, rules, 3600, "SYNTHETIC")
    pinned_at = datetime.fromisoformat("2048-09-01T00:00:00Z")
    profile = SessionProfile(UUID(int=1), *definition, pinned_at, "")
    return replace(profile, profile_hash=profile_hash_for(profile))


def csv_adapter(
    profile: SessionProfile,
    loader: Callable[[], bytes] = FILE.read_bytes,
    *,
    clock: Clock = lambda: AFTER,
    max_page: int = 500,
    max_rows: int = 10,
) -> csv_provider.CsvProvider:
    sources = {SYMBOL: loader, OTHER: loader}
    return csv_provider.CsvProvider(
        sources, sessions=profile, clock=clock, max_bytes=1024, max_rows=max_rows, max_page=max_page
    )


@pytest.fixture(params=["csv", "mock"])
def provider(request: pytest.FixtureRequest, profile: SessionProfile) -> base.MarketDataProvider:
    if request.param == "csv":
        return csv_adapter(profile, max_page=2)
    return mock_provider.MockProvider({SYMBOL: EXPECTED, OTHER: EXPECTED}, max_page=2)


@pytest.mark.parametrize("max_page", [500, 2])
def test_tc_010a_typed_parity(profile: SessionProfile, max_page: int) -> None:
    mock = mock_provider.MockProvider({SYMBOL: EXPECTED}, max_page=max_page)
    csv: base.MarketDataProvider = csv_adapter(profile, max_page=max_page)
    scripted: base.MarketDataProvider = mock
    assert isinstance(csv, base.MarketDataProvider) and isinstance(
        scripted, base.MarketDataProvider
    )
    assert not csv.capabilities.states_finality and scripted.capabilities.states_finality
    for adapter in (csv, scripted):
        assert adapter.capabilities.timeframes == frozenset({"1D"})
        assert adapter.fetch_latest(SYMBOL, "1D") == EXPECTED[-1]
        assert adapter.health_check() == base.ProviderHealth(adapter.name, True, "OK")

    token = None
    chunks = (EXPECTED,) if max_page == 500 else (EXPECTED[:2], EXPECTED[2:4], EXPECTED[4:])
    for index, chunk in enumerate(chunks):
        left = csv.fetch_history(SYMBOL, "1D", START, END, page_token=token)
        right = scripted.fetch_history(SYMBOL, "1D", START, END, page_token=token)
        assert left == replace(right, provider=csv.name)
        assert left == base.HistoryPage(csv.name, SYMBOL, "1D", chunk, left.next_token)
        token = left.next_token
        assert (token is None) == (index == len(chunks) - 1)
    assert [call[0] for call in mock.calls] == ["fetch_latest", "health_check"] + [
        "fetch_history"
    ] * len(chunks)


def assert_error(
    exc: pytest.ExceptionInfo[TradingAnalysisError], code: str, exit_code: int, *private: str
) -> None:
    error = exc.value
    assert (error.code, error.exit_code) == (code, exit_code)
    hidden = (SYMBOL, UNKNOWN, PATH_CANARY, VALUE_CANARY, *private)
    assert all(value not in str(error) for value in hidden)


def test_tc_010a_range_and_tokens(provider: base.MarketDataProvider) -> None:
    second, fourth = date(2048, 9, 15), date(2048, 9, 17)
    assert provider.fetch_history(SYMBOL, "1D", second, fourth) == base.HistoryPage(
        provider.name, SYMBOL, "1D", EXPECTED[1:3], None
    )
    assert provider.fetch_history(SYMBOL, "1D", END, date(2048, 9, 21)) == base.HistoryPage(
        provider.name, SYMBOL, "1D", (), None
    )
    token = provider.fetch_history(SYMBOL, "1D", START, END).next_token
    assert token is not None
    for symbol, start, end, cursor in (
        (SYMBOL, START, START, None),
        (SYMBOL, END, START, None),
        (SYMBOL, second, END, token),
        (OTHER, START, END, token),
        (SYMBOL, START, END, VALUE_CANARY),
    ):
        with pytest.raises(base.InvalidProviderRequestError) as caught:
            provider.fetch_history(symbol, "1D", start, end, page_token=cursor)
        assert_error(caught, "INVALID_PROVIDER_REQUEST", 2)


def test_tc_010a_latest_finality(profile: SessionProfile) -> None:
    clock = Mock(return_value=BEFORE)
    csv = csv_adapter(profile, clock=clock)
    partial = replace(EXPECTED[-1], provider_final=False)
    assert csv.fetch_latest(SYMBOL, "1D") == partial
    assert csv.fetch_history(SYMBOL, "1D", START, END).bars == (*EXPECTED[:-1], partial)
    for now in (BOUNDARY, AFTER):
        clock.return_value = now
        assert csv.fetch_history(SYMBOL, "1D", START, END).bars == EXPECTED
        assert csv.fetch_latest(SYMBOL, "1D") == EXPECTED[-1]
    final = replace(EXPECTED[-1], provider_final=True, published_at=AFTER)
    for latest in (partial, final):
        scripted = mock_provider.MockProvider({SYMBOL: (*EXPECTED[:-1], latest)})
        assert scripted.fetch_latest(SYMBOL, "1D") == latest
        assert scripted.fetch_history(SYMBOL, "1D", START, END).bars == (*EXPECTED[:-1], latest)


def assert_fetch_error(
    adapter: base.MarketDataProvider,
    kind: tuple[type[TradingAnalysisError], str, int],
    symbol: str = SYMBOL,
    timeframe: str = "1D",
) -> None:
    error, code, exit_code = kind
    with pytest.raises(error) as latest:
        adapter.fetch_latest(symbol, timeframe)
    with pytest.raises(error) as history:
        adapter.fetch_history(symbol, timeframe, START, END)
    assert_error(latest, code, exit_code)
    assert_error(history, code, exit_code)


def test_tc_010a_invalid_market(profile: SessionProfile) -> None:
    loader = Mock(side_effect=AssertionError("Invalid inputs must precede a load"))
    unknown = (base.UnknownProviderSymbolError, "UNKNOWN_PROVIDER_SYMBOL", 2)
    unsupported = (base.UnsupportedIntervalError, "UNSUPPORTED_INTERVAL", 2)
    for adapter in (csv_adapter(profile, loader), mock_provider.MockProvider({SYMBOL: EXPECTED})):
        assert_fetch_error(adapter, unknown, symbol=UNKNOWN)
        for timeframe in ("1W", "1M", "4H", "1H", "15m", ""):
            assert_fetch_error(adapter, unsupported, timeframe=timeframe)
    loader.assert_not_called()


def test_tc_010a_unavailable(profile: SessionProfile) -> None:
    mock = mock_provider.MockProvider({SYMBOL: EXPECTED})
    mock.set_available(False)
    errors = (OSError(PATH_CANARY), DisallowedPathError(), FileTooLargeError())
    loaders = [Mock(return_value=b"x" * 1025), *(Mock(side_effect=err) for err in errors)]
    adapters: list[base.MarketDataProvider] = [
        mock,
        *(csv_adapter(profile, load) for load in loaders),
    ]
    for adapter in adapters:
        assert_fetch_error(adapter, (base.ProviderUnavailableError, "PROVIDER_UNAVAILABLE", 4))
        assert adapter.health_check() == base.ProviderHealth(
            adapter.name, False, "SOURCE_UNAVAILABLE"
        )
    assert_fetch_error(
        csv_adapter(profile, max_rows=1), (base.ProviderUnavailableError, "PROVIDER_UNAVAILABLE", 4)
    )
    broken = csv_adapter(profile, Mock(side_effect=RuntimeError(PATH_CANARY)))
    assert broken.health_check() == base.ProviderHealth(broken.name, False, "SOURCE_UNAVAILABLE")
    mock.set_available(True)
    assert mock.fetch_latest(SYMBOL, "1D") == EXPECTED[-1]


@pytest.mark.parametrize(
    "suffix",
    [
        b"09/15/2048," + VALUE_CANARY.encode() + b",12,14,10,3\n",
        b"09/15/2048,13,12,8,10,3\n",
        b"09/15/2048,12,12,12,12,3\n",
        b"09/14/2048,13,11,14,9,1.2K\n",
        b"09/19/2048,13,12,14,10,3\n",
        b"09/21/2048,13,12,14,10,3\n",
    ],
)
def test_tc_010a_csv_rejects_whole_file(profile: SessionProfile, suffix: bytes) -> None:
    csv = csv_adapter(profile, lambda: HEADER + b"09/14/2048,12,11,14,9,1.2K\n" + suffix)
    with pytest.raises(base.InvalidProviderDataError) as caught:
        csv.fetch_history(SYMBOL, "1D", START, date(2048, 9, 15))
    assert_error(caught, "PROVIDER_DATA_INVALID", 4, suffix.decode().strip())


def test_tc_010a_file_errors_and_empty_script(profile: SessionProfile) -> None:
    for data in (HEADER, FILE.read_bytes().replace(b"Price", VALUE_CANARY.encode(), 1)):
        csv = csv_adapter(profile, Mock(return_value=data))
        with pytest.raises(base.InvalidProviderDataError) as caught:
            csv.fetch_latest(SYMBOL, "1D")
        assert_error(caught, "PROVIDER_DATA_INVALID", 4)
        assert csv.health_check() == base.ProviderHealth(csv.name, True, "OK")
    bounded = csv_adapter(profile, max_rows=1)
    with pytest.raises(base.ProviderUnavailableError) as too_many:
        bounded.fetch_latest(SYMBOL, "1D")
    assert_error(too_many, "PROVIDER_UNAVAILABLE", 4)
    assert bounded.health_check() == base.ProviderHealth(bounded.name, False, "SOURCE_UNAVAILABLE")
    empty = mock_provider.MockProvider({SYMBOL: ()})
    with pytest.raises(base.NoProviderDataError) as missing:
        empty.fetch_latest(SYMBOL, "1D")
    assert_error(missing, "PROVIDER_NO_DATA", 4)


def test_tc_010a_csv_deduplicates_and_reloads(profile: SessionProfile) -> None:
    data = FILE.read_bytes()
    row = data.splitlines(keepends=True)[-1]
    loader = Mock(side_effect=[data + row, data, HEADER + row])
    csv = csv_adapter(profile, loader, max_page=2)
    first = csv.fetch_history(SYMBOL, "1D", START, END)
    assert first.bars == EXPECTED[:2] and first.next_token is not None
    second = csv.fetch_history(SYMBOL, "1D", START, END, page_token=first.next_token)
    assert second.bars == EXPECTED[2:4]
    with pytest.raises(base.InvalidProviderRequestError) as caught:
        csv.fetch_history(SYMBOL, "1D", START, END, page_token=first.next_token)
    assert_error(caught, "INVALID_PROVIDER_REQUEST", 2)
    assert loader.call_count == 3


def test_tc_010a_invalid_mock_script() -> None:
    first, second = EXPECTED[:2]
    for bars in (
        (replace(first, high=Decimal(1)),),
        (replace(first, low=Decimal("NaN")),),
        (replace(first, volume=Decimal(-1)),),
        (replace(first, published_at=datetime(2048, 9, 14)),),
        (replace(first, published_at=datetime.fromisoformat("2048-09-14T17:00:00+01:00")),),
        (first, first),
        (second, first),
    ):
        with pytest.raises(base.InvalidProviderDataError) as caught:
            mock_provider.MockProvider({SYMBOL: bars})
        assert_error(caught, "PROVIDER_DATA_INVALID", 4)


def test_tc_010a_offline_imports() -> None:
    forbidden = ("httpx", "sqlalchemy", "socket", "urllib", "requests", "settings", "os.environ")
    for module in (base, csv_provider, mock_provider):
        source = inspect.getsource(module)
        assert all(name not in source for name in forbidden)


EDITION_CHANGES = {
    "price": (b"09/18/2048,19,18,20,17,2", b"09/18/2048,19.5,18,20,17,2"),
    "volume": (b"09/16/2048,16,13,17,12,", b"09/16/2048,16,13,17,12,7"),
}


@pytest.mark.parametrize("change", ["unchanged", "price", "volume", "partial_flag"])
def test_tc_010g_continuation_needs_the_same_edition(profile: SessionProfile, change: str) -> None:
    """V1-G1-003: equal labels alone never continue a read across source editions."""
    data = FILE.read_bytes()
    old, new = EDITION_CHANGES.get(change, (b"", b""))
    assert old in data
    # The calendar partial flag is finality evidence that the file bytes do not carry.
    clock = Mock(side_effect=[BEFORE if change == "partial_flag" else AFTER, AFTER])
    csv = csv_adapter(
        profile, Mock(side_effect=[data, data.replace(old, new)]), clock=clock, max_page=2
    )
    first = csv.fetch_history(SYMBOL, "1D", START, END)
    assert first.bars == EXPECTED[:2] and first.next_token is not None
    if change == "unchanged":
        second = csv.fetch_history(SYMBOL, "1D", START, END, page_token=first.next_token)
        assert second.bars == EXPECTED[2:4] and second.next_token is not None
        return
    with pytest.raises(base.InvalidProviderRequestError) as caught:
        csv.fetch_history(SYMBOL, "1D", START, END, page_token=first.next_token)
    assert_error(caught, "INVALID_PROVIDER_REQUEST", 2)
