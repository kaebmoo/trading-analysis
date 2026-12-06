"""Exercise TC-011 rights at the market-data boundary on both migrated engines."""

import json
from collections.abc import Callable
from dataclasses import replace
from decimal import Decimal
from itertools import count
from pathlib import Path
from typing import cast
from unittest.mock import Mock
from uuid import UUID

import pytest
import sqlalchemy as sa

from tests.unit.test_audit_log import LOG, file_snapshot
from trading_analysis.core.errors import AuditUnavailableError, InvalidInputError, UnauthorizedError
from trading_analysis.data.repositories import market_data as repository
from trading_analysis.database import schema
from trading_analysis.domain.registry import SeriesNotFoundError
from trading_analysis.domain.revisions import Counts
from trading_analysis.domain.rights import DestinationClass as Dest
from trading_analysis.domain.rights import Grant
from trading_analysis.domain.rights import Operation as Op
from trading_analysis.services.audit_log import JsonlAuditLog
from trading_analysis.services.csv_import import CsvImportRequest
from trading_analysis.services.guarded import GuardedMarketData
from trading_analysis.services.importing import Preview, Receipt
from trading_analysis.services.market_query import DailyQuery, DailyResult, MarketQueryService
from trading_analysis.services.rights import Authorization, RightsService

from .conftest import insert_registry
from .test_import_receipt import AFTER_CLOSE, BASE, D1_END, EMPTY, HEADER, CsvStore
from .test_import_receipt import csv_store as csv_store
from .test_revision_writer import TABLES, _sizes

ACTOR = "synthetic-owner"
GRANT = Grant(
    "synthetic",
    ACTOR,
    7,
    frozenset({Op.PREVIEW, Op.IMPORT, Op.QUERY}),
    frozenset({Dest.LOCAL_SESSION, Dest.LOCAL_DATABASE}),
    None,
    False,
    False,
)
ONE_BAR = Counts(1, 1, 0, 0, 1, 0, 0, D1_END, D1_END)


class Boundary:
    def __init__(self, store: CsvStore, root: Path) -> None:
        self.store, self.root, self.path = store, root, root / LOG
        self.grants: tuple[Grant, ...] = (GRANT,)
        self.sink = Mock(wraps=JsonlAuditLog(root, LOG))
        correlations = count(1)
        self.rights = RightsService(
            self, self.sink, store.clock, lambda: f"{next(correlations):032x}"
        )
        self.imports = Mock(wraps=store.service)
        self.query_service = MarketQueryService(store.engine)
        self.queries = Mock(wraps=self.query_service)
        self.guarded = GuardedMarketData(store.engine, self.rights, self.imports, self.queries)
        self.query = DailyQuery(store.series_id)
        self.request = replace(
            store.csv(HEADER + b"03/04/2024" + BASE),
            captured_at=AFTER_CLOSE,
            capture_trusted=True,
        )
        self.load = Mock(return_value=self.request)

    def current_grants(self) -> tuple[Grant, ...]:
        return self.grants

    def lines(self) -> list[dict[str, object]]:
        data = self.path.read_bytes() if self.path.exists() else b""
        return [json.loads(line) for line in data.splitlines()]

    def event(
        self,
        operation: Op,
        destination: Dest,
        reason: str = "PERMITTED",
        *,
        version: int | None = 7,
        correlation: int = 1,
    ) -> dict[str, object]:
        return {
            "occurred_at": "2024-03-11T19:00:00.000000Z",
            "correlation_id": f"{correlation:032x}",
            "actor": ACTOR,
            "series_id": str(self.store.series_id),
            "operation": operation.value,
            "destination": destination.value,
            "grant_version": version,
            "outcome": "ALLOW" if reason == "PERMITTED" else "DENY",
            "reason": reason,
        }

    def commit(self, *, output: Dest | None = None) -> tuple[Receipt, Authorization | None]:
        return self.guarded.commit_import(ACTOR, self.store.series_id, self.load, output=output)

    def preview(self, destination: Dest = Dest.LOCAL_SESSION) -> tuple[Preview, Authorization]:
        return self.guarded.preview_import(ACTOR, self.store.series_id, destination, self.load)

    def daily(self, destination: Dest = Dest.LOCAL_SESSION) -> tuple[DailyResult, Authorization]:
        return self.guarded.daily(ACTOR, self.query, destination)

    def assert_no_access(self) -> None:
        self.load.assert_not_called()
        assert self.imports.mock_calls == self.queries.mock_calls == []


@pytest.fixture
def boundary(csv_store: CsvStore, tmp_path: Path) -> Boundary:
    return Boundary(csv_store, tmp_path)


@pytest.mark.parametrize("operation", [Op.PREVIEW, Op.IMPORT, Op.QUERY])
@pytest.mark.parametrize(
    ("grant", "reason", "version"),
    [
        (None, "GRANT_MISSING", None),
        (replace(GRANT, expires_at=AFTER_CLOSE), "GRANT_EXPIRED", 7),
        (replace(GRANT, revoked=True), "GRANT_REVOKED", 7),
        (replace(GRANT, operations=frozenset()), "OPERATION_NOT_GRANTED", 7),
        (replace(GRANT, destinations=frozenset()), "DESTINATION_NOT_GRANTED", 7),
        (GRANT, "DESTINATION_UNKNOWN", None),
    ],
    ids=["missing", "expired", "revoked", "operation", "destination", "unknown"],
)
def test_tc_011a_denial_matrix(
    boundary: Boundary,
    operation: Op,
    grant: Grant | None,
    reason: str,
    version: int | None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    before = boundary.store.snapshot()
    boundary.grants = (grant,) if grant is not None else ()
    destination = Dest.LOCAL_DATABASE if operation is Op.IMPORT else Dest.LOCAL_SESSION
    requested = destination
    denied_operation = operation
    expected = []
    if reason == "DESTINATION_UNKNOWN":
        requested = Dest.UNKNOWN
        build_request = boundary.guarded.rights_request
        monkeypatch.setattr(
            boundary.guarded,
            "rights_request",
            lambda *args: replace(build_request(*args), caller_claims_local=True),
        )
        if operation is Op.IMPORT:
            # The import target is fixed. The requested receipt output can be unknown.
            expected.append(boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE))
            denied_operation = Op.RECEIPT_READ
    expected.append(
        boundary.event(
            denied_operation, requested, reason, version=version, correlation=len(expected) + 1
        )
    )

    def call(target: Dest) -> object:
        if operation is Op.PREVIEW:
            return boundary.preview(target)[0].counts
        if operation is Op.QUERY:
            return boundary.daily(target)[0]
        return boundary.commit(output=None if target is Dest.LOCAL_DATABASE else target)[0].counts

    with pytest.raises(UnauthorizedError, match=f"^{reason}$") as denied:
        call(requested)
    assert denied.value.exit_code == 3
    boundary.assert_no_access()
    assert boundary.store.snapshot() == before
    assert boundary.lines() == expected

    boundary.grants = (GRANT,)
    assert call(destination) == (
        DailyResult((), 0, None, False) if operation is Op.QUERY else ONE_BAR
    )


def test_tc_011a_import_records_before_load_and_uses_grant(boundary: Boundary) -> None:
    expected = [boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE)]

    def load() -> CsvImportRequest:
        assert boundary.lines() == expected
        return boundary.request

    boundary.load.side_effect = load
    receipt, output = boundary.commit()
    boundary.load.assert_called_once_with()
    assert (receipt.generation, receipt.counts, output) == (1, ONE_BAR, None)
    assert boundary.lines() == expected
    snapshot = boundary.store.snapshot()
    assert _sizes(snapshot) == (1, 5, 1, 1)  # Five scheduled sessions follow March 4.
    assert snapshot[1][0]["authority"] == {
        "version": 1,
        "operation": "IMPORT",
        "actor": ACTOR,
        "grant_version": 7,
        "corrections": [],
    }


@pytest.mark.parametrize("method", ["preview", "commit"])
def test_tc_011a_rejects_loader_series_mismatch(
    boundary: Boundary, method: str, registry_rows: dict[sa.Table, dict[str, object]]
) -> None:
    insert_registry(boundary.store.engine, registry_rows)
    other = cast(UUID, registry_rows[schema.series]["id"])
    boundary.load.return_value = replace(boundary.request, series_id=other)
    before = boundary.store.snapshot()
    with pytest.raises(
        InvalidInputError, match="^The import request must match the authorized series$"
    ):
        getattr(boundary, method)()
    boundary.load.assert_called_once_with()
    assert boundary.imports.mock_calls == []
    assert boundary.store.snapshot() == before


def test_tc_011a_unknown_series_and_invalid_rights_inputs(
    boundary: Boundary, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = boundary.store.snapshot()
    authorize = Mock(wraps=boundary.rights.authorize)
    monkeypatch.setattr(boundary.rights, "authorize", authorize)
    with pytest.raises(SeriesNotFoundError, match="^The requested series does not exist$"):
        boundary.guarded.commit_import(ACTOR, UUID(int=0), boundary.load)
    for args in (
        ("invalid actor", boundary.store.series_id, Op.QUERY, Dest.LOCAL_SESSION),
        (ACTOR, str(boundary.store.series_id), Op.QUERY, Dest.LOCAL_SESSION),
        (ACTOR, boundary.store.series_id, "query", Dest.LOCAL_SESSION),
        (ACTOR, boundary.store.series_id, Op.QUERY, "local_session"),
    ):
        with pytest.raises(InvalidInputError, match="^Invalid rights request$"):
            boundary.guarded.rights_request(*cast(tuple[str, UUID, Op, Dest], args))
    boundary.assert_no_access()
    authorize.assert_not_called()
    assert boundary.store.snapshot() == before


def test_tc_011a_private_reads_and_redirects(boundary: Boundary) -> None:
    boundary.store.service.commit(boundary.request)
    before = boundary.store.snapshot()
    preview = boundary.store.service.preview(boundary.request)
    daily = boundary.query_service.daily(boundary.query)
    assert (daily.watermark, daily.bars[0].close) == (1, Decimal(11))
    expected: list[dict[str, object]] = []

    def load() -> CsvImportRequest:
        assert boundary.lines() == expected
        return boundary.request

    def query(request: DailyQuery) -> DailyResult:
        assert boundary.lines() == expected
        return boundary.query_service.daily(request)

    boundary.load.side_effect = load
    boundary.queries.daily.side_effect = query
    for record in (False, True):
        boundary.grants = (replace(GRANT, access_record_required=record),)
        if record:
            expected.append(boundary.event(Op.PREVIEW, Dest.LOCAL_SESSION, correlation=3))
        guarded_preview, authorization = boundary.preview()
        assert (guarded_preview, authorization.request.operation) == (preview, Op.PREVIEW)
        assert boundary.imports.preview.call_args.args[0] == replace(
            boundary.request, actor=ACTOR, grant_version=7
        )
        if record:
            expected.append(boundary.event(Op.QUERY, Dest.LOCAL_SESSION, correlation=4))

        guarded_daily, authorization = boundary.daily()
        assert (guarded_daily, authorization.request.operation) == (daily, Op.QUERY)
        assert boundary.lines() == expected
        assert boundary.sink.append.call_count == len(expected)

    boundary.grants = (replace(GRANT, destinations=frozenset({Dest.LOCAL_SESSION})),)
    boundary.load.reset_mock()
    boundary.imports.reset_mock()
    boundary.queries.reset_mock()
    for correlation, (op, read) in enumerate(
        ((Op.PREVIEW, boundary.preview), (Op.QUERY, boundary.daily)), start=5
    ):
        with pytest.raises(UnauthorizedError, match="^DESTINATION_NOT_GRANTED$"):
            read(Dest.LOCAL_FILE)
        expected.append(
            boundary.event(op, Dest.LOCAL_FILE, "DESTINATION_NOT_GRANTED", correlation=correlation)
        )
        assert boundary.lines() == expected
    boundary.assert_no_access()
    assert boundary.store.snapshot() == before


def test_tc_011a_receipt_output_authorization(boundary: Boundary) -> None:
    before = boundary.store.snapshot()
    grant = replace(GRANT, operations=GRANT.operations | {Op.RECEIPT_READ})
    boundary.grants = (grant,)
    expected = [
        boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE),
        boundary.event(Op.RECEIPT_READ, Dest.LOCAL_FILE, "DESTINATION_NOT_GRANTED", correlation=2),
    ]
    with pytest.raises(UnauthorizedError, match="^DESTINATION_NOT_GRANTED$"):
        boundary.commit(output=Dest.LOCAL_FILE)
    boundary.assert_no_access()
    assert boundary.store.snapshot() == before
    assert boundary.lines() == expected

    boundary.grants = (replace(grant, destinations=grant.destinations | {Dest.LOCAL_FILE}),)
    expected += [
        boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE, correlation=3),
        boundary.event(Op.RECEIPT_READ, Dest.LOCAL_FILE, correlation=4),
    ]

    def load() -> CsvImportRequest:
        assert boundary.lines() == expected
        return boundary.request

    boundary.load.side_effect = load
    receipt, output = boundary.commit(output=Dest.LOCAL_FILE)
    assert receipt.counts == ONE_BAR
    assert output is not None and output.request.operation is Op.RECEIPT_READ
    assert output.request.destination is Dest.LOCAL_FILE
    assert boundary.lines() == expected

    boundary.grants = (replace(GRANT, revoked=True, grant_version=8),)
    with pytest.raises(UnauthorizedError, match="^GRANT_REVOKED$"):
        boundary.rights.recheck(output)
    assert boundary.lines() == [
        *expected,
        boundary.event(Op.RECEIPT_READ, Dest.LOCAL_FILE, "GRANT_REVOKED", version=8, correlation=4),
    ]


def test_tc_011b_revoked_between_preview_and_commit(boundary: Boundary) -> None:
    before = boundary.store.snapshot()
    preview, _ = boundary.preview()
    assert (preview.generation, preview.counts, boundary.lines()) == (0, ONE_BAR, [])
    boundary.load.reset_mock()
    boundary.load.return_value = replace(boundary.request, expected_generation=preview.generation)
    boundary.grants = (replace(GRANT, revoked=True, grant_version=8),)

    with pytest.raises(UnauthorizedError, match="^GRANT_REVOKED$"):
        boundary.commit()
    boundary.load.assert_not_called()
    boundary.imports.commit.assert_not_called()
    assert boundary.store.snapshot() == before
    assert boundary.lines() == [
        boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE, "GRANT_REVOKED", version=8, correlation=2)
    ]


def test_tc_011b_revoked_during_load(boundary: Boundary) -> None:
    before = boundary.store.snapshot()
    allow = boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE)

    def revoke() -> CsvImportRequest:
        assert boundary.lines() == [allow]
        boundary.grants = (replace(GRANT, revoked=True, grant_version=8),)
        return boundary.request

    boundary.load.side_effect = revoke
    with pytest.raises(UnauthorizedError, match="^GRANT_REVOKED$"):
        boundary.commit()
    boundary.load.assert_called_once_with()
    boundary.imports.commit.assert_not_called()
    assert boundary.store.snapshot() == before
    assert boundary.lines() == [
        allow,
        boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE, "GRANT_REVOKED", version=8),
    ]


def test_tc_011b_allow_survives_market_rollback(
    boundary: Boundary, monkeypatch: pytest.MonkeyPatch
) -> None:
    before = boundary.store.snapshot()
    expected = [boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE)]

    def fail_revision(conn: sa.Connection, row: dict[str, object]) -> None:
        counts = [conn.scalar(sa.select(sa.func.count()).select_from(table)) for table in TABLES]
        assert counts == [1, 5, 1, 0]
        assert boundary.lines() == expected
        raise RuntimeError("synthetic insert failure")

    monkeypatch.setattr(repository, "insert_revision", fail_revision)
    with pytest.raises(RuntimeError, match="^synthetic insert failure$"):
        boundary.commit()
    assert boundary.store.snapshot() == before
    assert boundary.lines() == expected


def test_tc_011b_exact_retry_checks_current_rights(boundary: Boundary) -> None:
    receipt, _ = boundary.commit()
    before = boundary.store.snapshot()
    assert boundary.lines() == [boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE)]
    retry, _ = boundary.commit()
    assert retry == replace(receipt, replay=True)
    assert boundary.load.call_count == 2
    assert boundary.store.snapshot() == before
    expected = [boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE, correlation=i) for i in (1, 2)]
    assert boundary.lines() == expected

    boundary.grants = (replace(GRANT, revoked=True, grant_version=8),)
    with pytest.raises(UnauthorizedError, match="^GRANT_REVOKED$"):
        boundary.commit()
    assert boundary.load.call_count == 2
    assert boundary.store.snapshot() == before
    assert boundary.lines() == [
        *expected,
        boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE, "GRANT_REVOKED", version=8, correlation=3),
    ]


@pytest.mark.parametrize("state", ["disabled", "symlinked", "unwritable-directory"])
def test_tc_011c_log_unavailable(boundary: Boundary, state: str) -> None:
    directory = boundary.path.parent
    if state == "disabled":
        boundary.sink.append.side_effect = JsonlAuditLog(boundary.root, LOG, enabled=False).append
    else:
        directory.parent.mkdir(mode=0o700)
        directory.mkdir(mode=0o700)
        if state == "symlinked":
            target = boundary.root / "synthetic-target.jsonl"
            target.touch(mode=0o600)
            boundary.path.symlink_to(target)
        else:
            directory.chmod(0o500)

    try:
        files = file_snapshot(boundary.root)
        before = boundary.store.snapshot()

        def unavailable(action: Callable[[], object]) -> None:
            with pytest.raises(
                AuditUnavailableError, match="^rights audit log unavailable$"
            ) as err:
                action()
            assert (err.value.code, err.value.exit_code) == ("AUDIT_UNAVAILABLE", 4)

        unavailable(boundary.commit)
        boundary.assert_no_access()
        assert boundary.sink.append.call_count == 1
        boundary.grants = ()
        unavailable(boundary.daily)
        boundary.assert_no_access()
        assert boundary.sink.append.call_count == 2
        boundary.sink.append.reset_mock()

        boundary.grants = (GRANT,)
        preview, preview_auth = boundary.preview()
        daily, daily_auth = boundary.daily()
        assert preview.counts == ONE_BAR
        assert daily == DailyResult((), 0, None, False)
        boundary.sink.append.assert_not_called()
        boundary.load.reset_mock()
        boundary.imports.reset_mock()
        boundary.queries.reset_mock()

        boundary.grants = (replace(GRANT, access_record_required=True),)
        unavailable(boundary.preview)
        unavailable(boundary.daily)
        assert boundary.sink.append.call_count == 2
        boundary.grants = (replace(GRANT, revoked=True, grant_version=8),)
        unavailable(lambda: boundary.rights.recheck(preview_auth))
        unavailable(lambda: boundary.rights.recheck(daily_auth))
        assert boundary.sink.append.call_count == 4
        boundary.assert_no_access()
        assert boundary.store.snapshot() == before
        assert file_snapshot(boundary.root) == files
    finally:
        if state == "unwritable-directory":
            directory.chmod(0o700)


def test_tc_011a_whole_file_rejection_is_logged(boundary: Boundary) -> None:
    boundary.load.return_value = replace(boundary.request, data=b"Date,Open\n03/04/2024,10\n")
    receipt, _ = boundary.commit()
    assert (receipt.status, receipt.counts, receipt.generation) == ("REJECTED", EMPTY, 1)
    (issue,) = receipt.issues
    assert (issue.location, issue.rule) == ("FILE", "MISSING_COLUMN")
    assert _sizes(boundary.store.snapshot()) == (1, 1, 0, 0)
    assert boundary.lines() == [boundary.event(Op.IMPORT, Dest.LOCAL_DATABASE)]
