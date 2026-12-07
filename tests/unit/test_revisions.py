"""Synthetic revision-planning and canonical import identity cases."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta, timezone
from decimal import Decimal
from functools import partial
from hashlib import sha256
from typing import Any
from uuid import UUID

import pytest

from trading_analysis.domain.finality import EvidenceKind as Evidence
from trading_analysis.domain.revisions import (
    BarValues,
    CorrectionAuthority,
    Counts,
    CurrentRevision,
    IncomingBar,
    Outcome,
    administrative_checksum,
    content_hash,
    plan_revisions,
    request_digest,
    summarize,
)

D1, D2, D3, D4, D5, D6 = (date(2000, 1, day) for day in range(1, 7))
A = BarValues(Decimal(10), Decimal(12), Decimal(9), Decimal(11), None)
B = replace(A, close=Decimal(12))
AUTH = CorrectionAuthority("correction-1", "SOURCE_CORRECTION")


def _bar(day: date = D1, **changes: Any) -> IncomingBar:
    end = datetime(2000, 1, day.day, 22, tzinfo=UTC)
    base = IncomingBar(day, end, end - timedelta(hours=23), 2, A, True, Evidence.EXPORT)
    return replace(base, **changes)


def _witnessed(day: date = D1, **changes: Any) -> IncomingBar:
    """A LATER_ROW final that needs an accepted row starting at or after its scheduled end."""
    end = _bar(day).timestamp
    return _bar(day, evidence_kind=Evidence.LATER_ROW, witness_from=end, **changes)


def _newest(day: date, **changes: Any) -> IncomingBar:
    """The newest row of an export: partial, and able to witness earlier labels."""
    partial = dict(is_final=False, evidence_kind=Evidence.PARTIAL, may_witness=True)
    return _bar(day, **(partial | changes))


def _step(
    current: dict[date, CurrentRevision],
    bar: IncomingBar,
    outcome: Outcome,
    number: int | None = None,
    rule: str | None = None,
) -> None:
    prior = current.get(bar.session_date)
    (entry,) = plan_revisions(current, [bar])
    assert entry.incoming == bar
    assert entry.predecessor == prior
    assert (entry.outcome, entry.revision_no, entry.rule) == (outcome, number, rule)
    if entry.revision_no is not None:
        revision_id = UUID(int=entry.revision_no)
        current[bar.session_date] = CurrentRevision(
            revision_id, entry.revision_no, entry.content_hash, bar.is_final, bar.values is None
        )


def test_tc_008a_canonical_content_hash() -> None:
    final = (
        '{"close":"11","high":"12","is_final":true,"kind":"bar-state","low":"9",'
        '"open":"10","validation":"ACCEPTED","version":1,"volume":null,"withdrawn":false}'
    )
    withdrawn = (
        '{"close":null,"high":null,"is_final":false,"kind":"bar-state","low":null,'
        '"open":null,"validation":"WITHDRAWN","version":1,"volume":null,"withdrawn":true}'
    )
    expected_final = sha256(final.encode()).hexdigest()
    expected_withdrawn = sha256(withdrawn.encode()).hexdigest()
    assert content_hash(A, is_final=True, withdrawn=False) == expected_final
    assert content_hash(None, is_final=False, withdrawn=True) == expected_withdrawn
    scaled = BarValues(Decimal("10.00"), Decimal("12.0"), Decimal("9.000"), Decimal("11.0"), None)
    assert content_hash(scaled, is_final=True, withdrawn=False) == expected_final


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("open", "10.5"),
        ("high", "13"),
        ("low", "8"),
        ("close", "12"),
        ("volume", "0"),
    ],
)
def test_tc_008a_content_hash_value_fields(field: str, value: str) -> None:
    changed = replace(A, **{field: Decimal(value)})
    base = content_hash(A, is_final=True, withdrawn=False)
    assert content_hash(changed, is_final=True, withdrawn=False) != base


def test_tc_008a_content_hash_state_fields() -> None:
    partial_hash = content_hash(A, is_final=False, withdrawn=False)
    assert content_hash(A, is_final=True, withdrawn=False) != partial_hash
    # Validation is derived from withdrawal. Pin both states above and check their identities here.
    assert content_hash(None, is_final=False, withdrawn=True) != partial_hash


def test_tc_008a_partial_to_final_and_retries() -> None:
    current: dict[date, CurrentRevision] = {}
    partial_bar = _bar(is_final=False, evidence_kind=Evidence.PARTIAL)
    _step(current, partial_bar, Outcome.INSERTED, 1)
    _step(current, partial_bar, Outcome.UNCHANGED)
    _step(current, _bar(), Outcome.UPDATED, 2)
    _step(current, _bar(), Outcome.UNCHANGED)


_REQUEST = partial(
    request_digest,
    definition_hash="a" * 64,
    profile_hash="b" * 64,
    checksum="c" * 64,
    parser_version="1",
    operation="IMPORT",
    vintage=None,
    captured_at=None,
    capture_trusted=False,
    signer_reference=None,
    authorities={},
)


def test_tc_008a_request_digest_retry() -> None:
    first_receipt = (_bar().timestamp, _REQUEST())
    second_receipt = (_bar(D2).timestamp, _REQUEST())
    assert first_receipt[0] != second_receipt[0]
    assert first_receipt[1] == second_receipt[1]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("definition_hash", "d" * 64),
        ("profile_hash", "d" * 64),
        ("checksum", "d" * 64),
        ("parser_version", "2"),
        ("operation", "SYNC"),
        ("vintage", "edition-2"),
        ("captured_at", datetime(2000, 1, 2, tzinfo=UTC)),
        ("capture_trusted", True),
        ("signer_reference", "operator-1"),
        ("authorities", {D1: AUTH}),
    ],
)
def test_tc_008a_request_digest_semantic_inputs(field: str, value: Any) -> None:
    assert _REQUEST(**{field: value}) != _REQUEST()


def test_tc_008a_request_digest_canonical_envelope() -> None:
    predecessor = UUID(int=1)
    later = CorrectionAuthority("undo-1", "RESTORE", predecessor)
    captured = datetime(2000, 1, 2, 1, 0, 0, 3, tzinfo=timezone(timedelta(hours=1)))
    canonical = (
        '{"authorities":[{"expected_predecessor":null,"reason_code":"SOURCE_CORRECTION",'
        '"reference":"correction-1","session_date":"2000-01-01"},'
        '{"expected_predecessor":"00000000-0000-0000-0000-000000000001","reason_code":"RESTORE",'
        '"reference":"undo-1","session_date":"2000-01-02"}],"capture_trusted":false,'
        '"captured_at":"2000-01-02T00:00:00.000003Z",'
        f'"checksum":"{"c" * 64}","definition_hash":"{"a" * 64}",'
        '"kind":"import-request","operation":"IMPORT","parser_version":"1",'
        f'"profile_hash":"{"b" * 64}",'
        '"signer_reference":null,"version":1,"vintage":null}'
    )
    digest = _REQUEST(captured_at=captured, authorities={D2: later, D1: AUTH})
    assert digest == sha256(canonical.encode()).hexdigest()
    utc_capture = captured.astimezone(UTC)
    assert _REQUEST(captured_at=utc_capture, authorities={D1: AUTH, D2: later}) == digest


def test_tc_008b_overlap_and_authorized_reversion() -> None:
    current: dict[date, CurrentRevision] = {}
    _step(current, _bar(), Outcome.INSERTED, 1)
    _step(current, _bar(), Outcome.UNCHANGED)
    _step(current, _bar(values=B, authority=AUTH), Outcome.UPDATED, 2)
    before = current.copy()
    _step(current, _bar(), Outcome.REJECTED, rule="FINAL_VALUE_CONFLICT")
    assert current == before
    # TC-007k covers LATER_ROW, which now needs an accepted witness in its own batch.
    newer = _bar(values=B, evidence_kind=Evidence.PROVIDER, vintage="edition-2", row_number=8)
    _step(current, newer, Outcome.UNCHANGED)
    restore = CorrectionAuthority("correction-2", "RESTORE")
    _step(current, _bar(authority=restore), Outcome.UPDATED, 3)


def test_tc_008b_batch_order_and_duplicate_session() -> None:
    batch = [_bar(D3), _bar(D1), _bar(D2)]
    plan = plan_revisions({}, batch)
    assert tuple(entry.incoming.session_date for entry in plan) == (D1, D2, D3)
    with pytest.raises(ValueError, match="session date"):
        plan_revisions({}, [*batch, _bar(D1, values=B)])


def test_tc_008c_withdraw_and_restore() -> None:
    current: dict[date, CurrentRevision] = {}
    withdrawal = _bar(values=None, is_final=False, evidence_kind=Evidence.WITHDRAWAL)
    _step(current, withdrawal, Outcome.REJECTED, rule="NOTHING_TO_WITHDRAW")
    _step(current, _bar(), Outcome.INSERTED, 1)
    _step(current, withdrawal, Outcome.REJECTED, rule="AUTHORIZATION_REQUIRED")
    authorized = replace(
        withdrawal, row_number=None, authority=replace(AUTH, expected_predecessor=UUID(int=1))
    )
    _step(current, authorized, Outcome.UPDATED, 2)
    assert current[D1].content_hash == content_hash(None, is_final=False, withdrawn=True)
    _step(current, withdrawal, Outcome.UNCHANGED)
    _step(current, _bar(), Outcome.REJECTED, rule="AUTHORIZATION_REQUIRED")
    restore = CorrectionAuthority("correction-2", "RESTORE", UUID(int=2))
    _step(current, _bar(row_number=None, authority=restore), Outcome.UPDATED, 3)


@pytest.mark.parametrize("values", [A, B], ids=["same-values", "different-values"])
def test_tc_008c_reopen_and_update_partial(values: BarValues) -> None:
    current: dict[date, CurrentRevision] = {}
    _step(current, _bar(), Outcome.INSERTED, 1)
    reopening = _bar(values=values, is_final=False, evidence_kind=Evidence.PARTIAL)
    _step(current, reopening, Outcome.REJECTED, rule="STALE_PARTIAL")
    _step(current, replace(reopening, authority=AUTH), Outcome.UPDATED, 2)
    _step(current, replace(reopening, values=B if values == A else A), Outcome.UPDATED, 3)
    _step(current, _bar(), Outcome.UPDATED, 4)


_STALE = replace(AUTH, expected_predecessor=UUID(int=1))
_EXPECTED = replace(AUTH, expected_predecessor=UUID(int=2))


@pytest.mark.parametrize(
    ("values", "authority", "outcome", "number", "rule"),
    [
        (B, None, Outcome.REJECTED, None, "AUTHORIZATION_REQUIRED"),
        (B, AUTH, Outcome.REJECTED, None, "PREDECESSOR_MISMATCH"),
        (A, _STALE, Outcome.REJECTED, None, "PREDECESSOR_MISMATCH"),
        (B, _STALE, Outcome.REJECTED, None, "PREDECESSOR_MISMATCH"),
        (B, _EXPECTED, Outcome.UPDATED, 3, None),
        (A, _EXPECTED, Outcome.UNCHANGED, None, None),
    ],
)
def test_tc_008c_administrative_predecessor(
    values: BarValues,
    authority: CorrectionAuthority | None,
    outcome: Outcome,
    number: int | None,
    rule: str | None,
) -> None:
    base_hash = content_hash(A, is_final=True, withdrawn=False)
    current = {D1: CurrentRevision(UUID(int=2), 2, base_hash, True, False)}
    _step(current, _bar(row_number=None, values=values, authority=authority), outcome, number, rule)


def test_tc_008c_administrative_unknown_bar() -> None:
    _step({}, _bar(row_number=None, authority=AUTH), Outcome.REJECTED, rule="UNKNOWN_BAR")


_ADMIN = _bar(row_number=None, authority=AUTH)


def test_tc_008c_administrative_checksum_order_and_envelope() -> None:
    withdrawal = _bar(
        D2,
        row_number=None,
        values=None,
        is_final=False,
        evidence_kind=Evidence.WITHDRAWAL,
        authority=CorrectionAuthority("withdraw-1", "RETRACT", UUID(int=1)),
    )
    canonical = (
        '{"kind":"administrative-batch","records":[{"action":"CORRECT","evidence_kind":"EXPORT",'
        '"expected_predecessor":null,"is_final":true,"reason_code":"SOURCE_CORRECTION",'
        '"reference":"correction-1","session_date":"2000-01-01",'
        '"values":{"close":"11","high":"12","low":"9","open":"10","volume":null}},'
        '{"action":"WITHDRAW","evidence_kind":"WITHDRAWAL",'
        '"expected_predecessor":"00000000-0000-0000-0000-000000000001","is_final":false,'
        '"reason_code":"RETRACT","reference":"withdraw-1","session_date":"2000-01-02",'
        '"values":null}],"version":1}'
    )
    expected = sha256(canonical.encode()).hexdigest()
    assert administrative_checksum([withdrawal, _ADMIN]) == expected
    assert administrative_checksum([_ADMIN, withdrawal]) == expected


@pytest.mark.parametrize(
    "changes",
    [
        {"session_date": D2},
        {"values": B},
        {"evidence_kind": Evidence.PROVIDER},
        {"is_final": False, "evidence_kind": Evidence.PARTIAL},
        {"values": None, "is_final": False, "evidence_kind": Evidence.WITHDRAWAL},
        {"authority": replace(AUTH, reference="correction-2")},
        {"authority": replace(AUTH, reason_code="RESTATE")},
        {"authority": replace(AUTH, expected_predecessor=UUID(int=1))},
    ],
)
def test_tc_008c_administrative_checksum_fields(changes: dict[str, Any]) -> None:
    changed = replace(_ADMIN, **changes)
    assert administrative_checksum([changed]) != administrative_checksum([_ADMIN])


@pytest.mark.parametrize("changes", [{"row_number": 2}, {"authority": None}])
def test_tc_008c_administrative_checksum_invalid_record(changes: dict[str, Any]) -> None:
    with pytest.raises(ValueError, match="administrative record"):
        administrative_checksum([replace(_ADMIN, **changes)])


@pytest.mark.parametrize(
    ("base", "field", "value"),
    [
        (_bar(), "evidence_kind", Evidence.PARTIAL),
        (_bar(), "values", None),
        (_bar(), "evidence_kind", Evidence.WITHDRAWAL),
        (_bar(), "is_final", False),
        (_bar(is_final=False, evidence_kind=Evidence.PARTIAL), "values", None),
        (_bar(values=None, is_final=False, evidence_kind=Evidence.WITHDRAWAL), "is_final", True),
        (_bar(values=None, is_final=False, evidence_kind=Evidence.WITHDRAWAL), "values", A),
        (_witnessed(), "row_number", None),
        (_witnessed(), "witness_from", None),
        (_witnessed(), "witness_from", _bar().timestamp.replace(tzinfo=None)),
        (_bar(), "witness_from", _bar().timestamp),
        (_bar(), "session_start", _bar().timestamp),
        (_bar(), "session_start", _bar(D2).timestamp),
        (_bar(), "timestamp", _bar().timestamp.replace(tzinfo=None)),
        (_bar(), "session_start", _bar().session_start.replace(tzinfo=None)),
        (_bar(), "timestamp", _bar().timestamp.astimezone(timezone(timedelta(hours=7)))),
        (_bar(), "session_start", _bar().session_start.astimezone(timezone(timedelta(hours=7)))),
    ],
)
def test_tc_008c_invalid_incoming_shape(base: IncomingBar, field: str, value: Any) -> None:
    with pytest.raises(ValueError):
        replace(base, **{field: value})


@pytest.mark.parametrize(
    ("authority", "expected"),
    [
        (AUTH, Counts(8, 4, 3, 1, 2, 1, 1, _bar(D1).timestamp, _bar(D4).timestamp)),
        (None, Counts(8, 3, 4, 1, 2, 0, 1, _bar(D1).timestamp, _bar(D4).timestamp)),
    ],
)
def test_tc_008b_summarize_tc_007h(authority: CorrectionAuthority | None, expected: Counts) -> None:
    base_hash = content_hash(A, is_final=True, withdrawn=False)
    current = {
        day: CurrentRevision(UUID(int=day.day), 1, base_hash, True, False) for day in (D1, D2)
    }
    flat = BarValues(Decimal(10), Decimal(10), Decimal(10), Decimal(10), None)
    correction = _bar(D2, values=B, authority=authority)
    plan = plan_revisions(current, [_bar(D4, values=flat), _bar(D3), correction, _bar(D1)])
    assert summarize(plan, original=8, rejected_before=3, duplicates=1) == expected
    with pytest.raises(ValueError, match="Original count"):
        summarize(plan, original=9, rejected_before=3, duplicates=1)


def test_tc_008b_summarize_excludes_rejected_ends() -> None:
    unknown = _bar(D6, row_number=None, authority=AUTH)
    plan = plan_revisions({}, [unknown, _bar(D5)])
    end = _bar(D5).timestamp
    expected = Counts(2, 1, 1, 0, 1, 0, 0, end, end)
    assert summarize(plan, original=2, rejected_before=0, duplicates=0) == expected
    plan = plan_revisions({}, [unknown])
    expected = Counts(1, 0, 1, 0, 0, 0, 0, None, None)
    assert summarize(plan, original=1, rejected_before=0, duplicates=0) == expected


def test_tc_007k_later_row_needs_accepted_witness() -> None:
    """V1-G1-001: only a row accepted by this plan can confirm an earlier label."""
    stored = CurrentRevision(
        UUID(int=1), 1, content_hash(A, is_final=True, withdrawn=False), True, False
    )
    later, partial = Evidence.LATER_ROW, Evidence.PARTIAL

    def states(
        current: dict[date, CurrentRevision], *batch: IncomingBar
    ) -> list[tuple[Outcome, str | None, Evidence]]:
        plan = plan_revisions(current, batch)
        assert plan == plan_revisions(current, batch[::-1])
        assert [entry.incoming.session_date for entry in plan] == sorted(
            bar.session_date for bar in batch
        )
        for entry in plan:
            bar = entry.incoming
            assert bar.is_final == (bar.evidence_kind != partial)
            assert (bar.witness_from is not None) == (bar.evidence_kind == later)
            assert entry.content_hash == content_hash(
                bar.values, is_final=bar.is_final, withdrawn=False
            )
        return [(e.outcome, e.rule, e.incoming.evidence_kind) for e in plan]

    inserted_final, inserted_partial = (
        (Outcome.INSERTED, None, later),
        (Outcome.INSERTED, None, partial),
    )
    stale = (Outcome.REJECTED, "STALE_PARTIAL", partial)
    # An accepted newest row confirms the earlier label.
    assert states({}, _witnessed(D1), _newest(D2)) == [inserted_final, inserted_partial]
    # The only later row reopens a stored final and is rejected, so D1 stays partial.
    assert states({D2: stored}, _witnessed(D1), _newest(D2)) == [inserted_partial, stale]
    # Another accepted later row still confirms it.
    assert states({D2: stored}, _witnessed(D1), _newest(D2), _newest(D3)) == [
        inserted_final,
        stale,
        inserted_partial,
    ]
    # A row that loses its witness and then conflicts is rejected and confirms nothing itself.
    everything = {D1: stored, D2: stored, D3: stored}
    chain = (_witnessed(D1, may_witness=True), _witnessed(D2, may_witness=True), _newest(D3))
    assert states(everything, *chain) == [stale, stale, stale]
    # A row that may not witness, or that starts before the boundary, confirms nothing.
    assert states({}, _witnessed(D1), _newest(D2, may_witness=False)) == [inserted_partial] * 2
    early = _bar(D1, evidence_kind=later, witness_from=_bar(D2).timestamp)
    assert states({}, early, _newest(D2)) == [inserted_partial] * 2
    # A witnessed identical state attaches to the stored final as distinct evidence.
    assert states({D1: stored}, _witnessed(D1), _newest(D2)) == [
        (Outcome.UNCHANGED, None, later),
        inserted_partial,
    ]
