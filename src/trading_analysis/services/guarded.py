"""Authorize access to previews, imports and daily market data."""

from collections.abc import Callable
from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Engine

from trading_analysis.core.errors import InvalidInputError
from trading_analysis.data.repositories.registry import fetch_series
from trading_analysis.domain.registry import SeriesNotFoundError
from trading_analysis.domain.rights import DestinationClass, Operation, RightsRequest
from trading_analysis.services.csv_import import CsvImportRequest, CsvImportService
from trading_analysis.services.importing import Preview, Receipt
from trading_analysis.services.market_query import DailyQuery, DailyResult, MarketQueryService
from trading_analysis.services.period_query import PeriodQuery, PeriodQueryService, PeriodResult
from trading_analysis.services.rights import Authorization, RightsService

if TYPE_CHECKING:
    from trading_analysis.services.syncing import SyncService


class GuardedMarketData:
    """Service entry point for callers that need current market-data rights."""

    def __init__(
        self,
        engine: Engine,
        rights: RightsService,
        imports: CsvImportService,
        queries: MarketQueryService,
        *,
        periods: PeriodQueryService | None = None,
        sync: "SyncService | None" = None,
    ) -> None:
        self._engine = engine
        self._rights = rights
        self._imports = imports
        self._queries = queries
        self._periods = periods
        self._sync = sync

    def rights_request(
        self, actor: str, series_id: UUID, operation: Operation, destination: DestinationClass
    ) -> RightsRequest:
        """Resolve registry metadata or raise InvalidInputError or SeriesNotFoundError."""
        if not isinstance(series_id, UUID):
            raise InvalidInputError("Invalid rights request")
        with self._engine.connect() as conn:
            series = fetch_series(conn, series_id)
        if series is None:
            raise SeriesNotFoundError("The requested series does not exist")
        try:
            return RightsRequest(actor, series_id, series.rights_profile, operation, destination)
        except ValueError:
            raise InvalidInputError("Invalid rights request") from None

    def preview_import(
        self,
        actor: str,
        series_id: UUID,
        destination: DestinationClass,
        load: Callable[[], CsvImportRequest],
    ) -> tuple[Preview, Authorization]:
        """Authorize before loading the CSV and return the authorization for display."""
        authorization = self._rights.authorize(
            self.rights_request(actor, series_id, Operation.PREVIEW, destination)
        )
        return self._imports.preview(_load_import(load, authorization)), authorization

    def commit_import(
        self,
        actor: str,
        series_id: UUID,
        load: Callable[[], CsvImportRequest],
        *,
        output: DestinationClass | None = None,
    ) -> tuple[Receipt, Authorization | None]:
        """Authorize the write and any receipt output, then recheck before committing."""
        authorization = self._rights.authorize(
            self.rights_request(actor, series_id, Operation.IMPORT, DestinationClass.LOCAL_DATABASE)
        )
        output_authorization = None
        if output is not None:
            output_authorization = self._rights.authorize(
                self.rights_request(actor, series_id, Operation.RECEIPT_READ, output)
            )
        request = _load_import(load, authorization)
        self._rights.recheck(authorization)
        return self._imports.commit(request), output_authorization

    def commit_sync(
        self,
        actor: str,
        series_id: UUID,
        start: date,
        end: date,
        *,
        output: DestinationClass | None = None,
    ) -> tuple[Receipt, Authorization | None]:
        """Authorize before fetching and recheck before committing the prepared batch."""
        from trading_analysis.data.providers.base import ProviderNotConfiguredError
        from trading_analysis.services.syncing import SyncRequest

        if self._sync is None:
            raise ProviderNotConfiguredError
        authorization = self._rights.authorize(
            self.rights_request(actor, series_id, Operation.SYNC, DestinationClass.LOCAL_DATABASE)
        )
        output_authorization = None
        if output is not None:
            output_authorization = self._rights.authorize(
                self.rights_request(actor, series_id, Operation.RECEIPT_READ, output)
            )
        batch = self._sync.prepare(
            SyncRequest(series_id, start, end, actor, authorization.decision.grant_version)
        )
        self._rights.recheck(authorization)
        return self._sync.commit(batch), output_authorization

    def daily(
        self, actor: str, query: DailyQuery, destination: DestinationClass
    ) -> tuple[DailyResult, Authorization]:
        """Authorize before querying and return the authorization for display."""
        if not isinstance(query, DailyQuery):
            raise InvalidInputError("Invalid daily query")
        authorization = self._rights.authorize(
            self.rights_request(actor, query.series_id, Operation.QUERY, destination)
        )
        return self._queries.daily(query), authorization

    def periods(
        self, actor: str, query: PeriodQuery, destination: DestinationClass
    ) -> tuple[PeriodResult, Authorization]:
        """Authorize before querying periods and return the authorization for display."""
        if self._periods is None:
            raise InvalidInputError("Period query service is not configured")
        if not isinstance(query, PeriodQuery):
            raise InvalidInputError("Invalid period query")
        authorization = self._rights.authorize(
            self.rights_request(actor, query.series_id, Operation.QUERY, destination)
        )
        return self._periods.periods(query), authorization


def _load_import(
    load: Callable[[], CsvImportRequest], authorization: Authorization
) -> CsvImportRequest:
    request = load()
    if (
        not isinstance(request, CsvImportRequest)
        or request.series_id != authorization.request.series_id
    ):
        raise InvalidInputError("The import request must match the authorized series")
    return replace(
        request,
        actor=authorization.request.actor,
        grant_version=authorization.decision.grant_version,
    )
