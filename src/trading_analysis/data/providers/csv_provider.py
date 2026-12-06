"""Offline adapter for bounded, date-only daily CSV data."""

from collections.abc import Callable, Mapping
from datetime import date

from trading_analysis.core.clock import Clock
from trading_analysis.data.importers.csv_parser import (
    SYNTHETIC_DAILY_PROFILE,
    CsvFileError,
    CsvProfile,
    DisallowedPathError,
    FileTooLargeError,
    ParsedCsv,
    TooManyRowsError,
    parse_csv,
)
from trading_analysis.data.providers import base
from trading_analysis.data.validators.rows import validate_rows
from trading_analysis.domain.sessions import ProfileError, SessionProfile, resolve_session


class CsvProvider:
    """Read each symbol through its injected byte loader."""

    def __init__(
        self,
        sources: Mapping[str, Callable[[], bytes]],
        *,
        sessions: SessionProfile,
        clock: Clock,
        csv_profile: CsvProfile = SYNTHETIC_DAILY_PROFILE,
        max_bytes: int,
        max_rows: int,
        max_page: int = 500,
        name: str = "csv",
    ) -> None:
        if max_page <= 0:
            raise base.InvalidProviderRequestError
        self.name = name
        self.capabilities = base.ProviderCapabilities(
            frozenset({"1D"}), "unreliable", False, max_page
        )
        self._sources = dict(sources)
        self._sessions = sessions
        self._clock = clock
        self._csv_profile = csv_profile
        self._max_bytes = max_bytes
        self._max_rows = max_rows

    def _read(self, loader: Callable[[], bytes]) -> ParsedCsv:
        try:
            data = loader()
        except (OSError, DisallowedPathError, FileTooLargeError, TooManyRowsError):
            raise base.ProviderUnavailableError from None
        if len(data) > self._max_bytes:
            raise base.ProviderUnavailableError
        try:
            return parse_csv(
                data, self._csv_profile, max_bytes=self._max_bytes, max_rows=self._max_rows
            )
        except TooManyRowsError:
            raise base.ProviderUnavailableError from None

    def _bars(self, symbol: str) -> tuple[base.ProviderBar, ...]:
        try:
            parsed = self._read(self._sources[symbol])
        except CsvFileError:
            raise base.InvalidProviderDataError from None
        validated = validate_rows(parsed.rows, allow_zero_range=False)
        if parsed.issues or validated.rejected_lines:
            raise base.InvalidProviderDataError

        now = self._clock()
        bars = []
        for row in validated.accepted:
            try:
                session = resolve_session(self._sessions, row.session_date)
            except ProfileError:
                raise base.InvalidProviderDataError from None
            boundary = session.finality_boundary
            if session.status != "OPEN" or boundary is None:
                raise base.InvalidProviderDataError
            ohlcv = row.open, row.high, row.low, row.close, row.volume
            partial = False if now < boundary else None
            bars.append(base.ProviderBar(row.session_date, *ohlcv, partial, None))
        return tuple(bars)

    def fetch_history(
        self, symbol: str, timeframe: str, start: date, end: date, *, page_token: str | None = None
    ) -> base.HistoryPage:
        base._check_market(symbol, timeframe, self._sources)
        request = base._HistoryRequest(symbol, timeframe, start, end)
        return request.page(self.name, self._bars(symbol), self.capabilities.max_page, page_token)

    def fetch_latest(self, symbol: str, timeframe: str) -> base.ProviderBar:
        base._check_market(symbol, timeframe, self._sources)
        return base._latest(self._bars(symbol))

    def health_check(self) -> base.ProviderHealth:
        for loader in self._sources.values():
            try:
                self._read(loader)
            except CsvFileError:
                # Fetching validates content. A readable malformed file can be available.
                continue
            except Exception:
                return base._health(self.name, False)
        return base._health(self.name, True)
