"""TC-007f/g finality checks with synthetic sessions and frozen instants."""

from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest

from trading_analysis.domain import finality
from trading_analysis.domain.finality import (
    BatchEvidence,
    Candidate,
    EvidenceKind,
    FinalityDecision,
    FinalityPolicy,
    FinalityState,
    InvalidEvidenceError,
    evaluate_finality,
    policy_from_rules,
)
from trading_analysis.domain.sessions import SessionResolution

TICK = timedelta(microseconds=1)
START = datetime.fromisoformat("2024-03-11T13:00Z")
END = datetime.fromisoformat("2024-03-11T21:00Z")
BOUNDARY = datetime.fromisoformat("2024-03-11T22:00Z")
LATER_END = datetime.fromisoformat("2024-03-12T06:00Z")
LATER_BOUNDARY = datetime.fromisoformat("2024-03-12T07:00Z")
ROW = Candidate(2, SessionResolution("OPEN", date(2024, 3, 11), START, END, BOUNDARY), "export-a")
LATER = Candidate(
    3, SessionResolution("OPEN", date(2024, 3, 12), BOUNDARY, LATER_END, LATER_BOUNDARY), "export-a"
)
EXPORT = FinalityPolicy(frozenset({EvidenceKind.EXPORT}), False)
REFRESH = FinalityPolicy(frozenset({EvidenceKind.LATER_ROW}), True)
PROVIDER = FinalityPolicy(frozenset({EvidenceKind.PROVIDER}), False)
ALL = FinalityPolicy(
    frozenset({EvidenceKind.PROVIDER, EvidenceKind.EXPORT, EvidenceKind.LATER_ROW}), True
)
NONE = FinalityPolicy(frozenset(), False)


def _partial(line: int, reason: str = "NO_TRUSTED_EVIDENCE") -> FinalityDecision:
    return FinalityDecision(line, FinalityState.PARTIAL, EvidenceKind.PARTIAL, reason)


def _quarantine(line: int, reason: str) -> FinalityDecision:
    return FinalityDecision(line, FinalityState.QUARANTINE, None, reason)


BEFORE_BOUNDARY = _partial(2, "BEFORE_BOUNDARY")
EXPLICIT_PARTIAL = _partial(2, "EXPLICIT_PARTIAL")
EXPORT_FINAL = FinalityDecision(2, FinalityState.FINAL, EvidenceKind.EXPORT, "TRUSTED_CAPTURE")
PROVIDER_FINAL = FinalityDecision(2, FinalityState.FINAL, EvidenceKind.PROVIDER, "PROVIDER_FLAG")
WITNESSED = FinalityDecision(2, FinalityState.FINAL, EvidenceKind.LATER_ROW, "LATER_ROW_WITNESS", 3)
LATE_RECEIPT = BatchEvidence(LATER_BOUNDARY)
AT_BOUNDARY = BatchEvidence(BOUNDARY)
BEFORE = BatchEvidence(BOUNDARY - TICK)
FRESH_CAPTURE = BatchEvidence(LATER_BOUNDARY, BOUNDARY, True)
EXACT_CAPTURE = BatchEvidence(BOUNDARY, BOUNDARY, True)
PRECLOSE_CAPTURE = BatchEvidence(BOUNDARY + TICK, BOUNDARY - TICK, True)

BOUNDARY_CASES = {
    "before-start": (BatchEvidence(START - TICK), EXPORT, _quarantine(2, "FUTURE_SESSION")),
    "at-start": (BatchEvidence(START), EXPORT, BEFORE_BOUNDARY),
    "at-end": (BatchEvidence(END), EXPORT, BEFORE_BOUNDARY),
    "at-end-with-capture": (BatchEvidence(END, END, True), EXPORT, BEFORE_BOUNDARY),
    "before-boundary": (BEFORE, EXPORT, BEFORE_BOUNDARY),
    "before-boundary-with-capture": (
        BatchEvidence(BOUNDARY - TICK, BOUNDARY - TICK, True),
        EXPORT,
        BEFORE_BOUNDARY,
    ),
    "late-upload-of-pre-boundary-capture": (PRECLOSE_CAPTURE, EXPORT, _partial(2)),
    "trusted-capture-at-boundary": (EXACT_CAPTURE, EXPORT, EXPORT_FINAL),
    "untrusted-capture": (BatchEvidence(BOUNDARY, BOUNDARY), EXPORT, _partial(2)),
    "export-disabled": (EXACT_CAPTURE, NONE, _partial(2)),
    "late-upload-without-capture": (
        BatchEvidence(BOUNDARY + timedelta(days=4)),
        EXPORT,
        _partial(2),
    ),
}


@pytest.mark.parametrize("case", BOUNDARY_CASES)
def test_tc_007f_boundaries(case: str) -> None:
    evidence, policy, expected = BOUNDARY_CASES[case]
    assert evaluate_finality((ROW,), policy, evidence) == (expected,)


NAIVE = BOUNDARY.replace(tzinfo=None)
OTHER_OFFSET = BOUNDARY.astimezone(timezone(timedelta(hours=1)))
BAD_EVIDENCE = {
    "future-capture": (BatchEvidence(BOUNDARY, BOUNDARY + TICK), "FUTURE_CAPTURE"),
    "naive-receipt": (BatchEvidence(NAIVE), "NON_UTC_RECEIPT"),
    "naive-capture": (BatchEvidence(BOUNDARY, NAIVE), "NON_UTC_CAPTURE"),
    "nonzero-receipt-offset": (BatchEvidence(OTHER_OFFSET), "NON_UTC_RECEIPT"),
    "nonzero-capture-offset": (BatchEvidence(BOUNDARY, OTHER_OFFSET), "NON_UTC_CAPTURE"),
    "capture-without-time": (BatchEvidence(BOUNDARY, capture_trusted=True), "CAPTURE_WITHOUT_TIME"),
}


@pytest.mark.parametrize("case", BAD_EVIDENCE)
def test_tc_007f_invalid_batch_evidence(case: str) -> None:
    evidence, rule = BAD_EVIDENCE[case]
    with pytest.raises(InvalidEvidenceError, match=r"^Invalid finality evidence\.$") as error:
        evaluate_finality((ROW,), ALL, evidence)
    assert error.value.rule == rule


@pytest.mark.parametrize(
    "duplicate",
    [
        pytest.param(replace(LATER, line=2), id="duplicate-line"),
        pytest.param(replace(ROW, line=3, export_id="export-b"), id="duplicate-label"),
    ],
)
def test_tc_007f_duplicate_candidate(duplicate: Candidate) -> None:
    with pytest.raises(InvalidEvidenceError) as error:
        evaluate_finality((ROW, duplicate), ALL, LATE_RECEIPT)
    assert error.value.rule == "DUPLICATE_CANDIDATE"


@pytest.mark.parametrize(
    "session",
    [
        pytest.param(replace(ROW.session, status="CLOSED"), id="closed"),
        pytest.param(replace(ROW.session, start=None), id="missing-start"),
        pytest.param(replace(ROW.session, end=None), id="missing-end"),
        pytest.param(replace(ROW.session, finality_boundary=None), id="missing-boundary"),
    ],
)
def test_tc_007f_candidate_requires_complete_open_session(session: SessionResolution) -> None:
    with pytest.raises(ValueError, match="requires an open session with complete bounds"):
        Candidate(2, session, "export-a")


PARTIAL_PAIR = (_partial(2), _partial(3))
NO_REFRESH = replace(REFRESH, refresh_guarantee=False)
NO_LATER_ROW = FinalityPolicy(frozenset(), True)
EARLY_SESSION = replace(LATER.session, start=BOUNDARY - TICK)
FUTURE_SESSION = replace(LATER.session, start=BOUNDARY + TICK)
LATER_CASES = {
    "starts-at-earlier-boundary": (LATER, REFRESH, LATE_RECEIPT, (WITNESSED, _partial(3))),
    "starts-at-receipt-and-capture": (
        LATER,
        REFRESH,
        BatchEvidence(BOUNDARY, BOUNDARY),
        (WITNESSED, _partial(3, "BEFORE_BOUNDARY")),
    ),
    "no-refresh-guarantee": (LATER, NO_REFRESH, LATE_RECEIPT, PARTIAL_PAIR),
    "later-row-disabled": (LATER, NO_LATER_ROW, LATE_RECEIPT, PARTIAL_PAIR),
    "future-session-precedes-future-publication": (
        replace(LATER, published_at=LATER_BOUNDARY),
        REFRESH,
        BEFORE,
        (BEFORE_BOUNDARY, _quarantine(3, "FUTURE_SESSION")),
    ),
    "future-session-cannot-witness": (
        replace(LATER, session=FUTURE_SESSION),
        REFRESH,
        AT_BOUNDARY,
        (_partial(2), _quarantine(3, "FUTURE_SESSION")),
    ),
    "starts-before-boundary": (
        replace(LATER, session=EARLY_SESSION),
        REFRESH,
        LATE_RECEIPT,
        PARTIAL_PAIR,
    ),
    "spliced-export": (
        replace(LATER, export_id="export-b"),
        REFRESH,
        LATE_RECEIPT,
        PARTIAL_PAIR,
    ),
    "starts-after-known-capture": (
        LATER,
        REFRESH,
        BatchEvidence(LATER_BOUNDARY, BOUNDARY - TICK),
        PARTIAL_PAIR,
    ),
    "explicit-partial-witness": (
        replace(LATER, provider_final=False),
        REFRESH,
        LATE_RECEIPT,
        (WITNESSED, _partial(3, "EXPLICIT_PARTIAL")),
    ),
    "future-publication-cannot-witness": (
        replace(LATER, provider_final=False, published_at=LATER_BOUNDARY + TICK),
        REFRESH,
        LATE_RECEIPT,
        (_partial(2), _quarantine(3, "FUTURE_PUBLICATION")),
    ),
}


@pytest.mark.parametrize("case", LATER_CASES)
def test_tc_007g_later_row(case: str) -> None:
    later, policy, evidence, expected = LATER_CASES[case]
    assert evaluate_finality((ROW, later), policy, evidence) == expected


def test_tc_007g_later_row_rejected_upstream() -> None:
    assert evaluate_finality((ROW,), REFRESH, LATE_RECEIPT) == (_partial(2),)


def test_tc_007g_earliest_witness_and_input_order() -> None:
    newest = Candidate(
        4,
        SessionResolution(
            "OPEN",
            date(2024, 3, 13),
            datetime.fromisoformat("2024-03-13T13:00Z"),
            datetime.fromisoformat("2024-03-13T21:00Z"),
            datetime.fromisoformat("2024-03-13T22:00Z"),
        ),
        "export-a",
    )
    evidence = BatchEvidence(datetime.fromisoformat("2024-03-13T22:00Z"))
    assert evaluate_finality((newest, ROW, LATER), REFRESH, evidence) == (
        _partial(4),
        WITNESSED,
        FinalityDecision(3, FinalityState.FINAL, EvidenceKind.LATER_ROW, "LATER_ROW_WITNESS", 4),
    )


FLAG_CASES = {
    "provider-with-publication-at-boundary": (
        True,
        BOUNDARY,
        PROVIDER,
        AT_BOUNDARY,
        PROVIDER_FINAL,
    ),
    "provider-before-boundary": (True, None, PROVIDER, BEFORE, BEFORE_BOUNDARY),
    "untrusted-provider-without-other-evidence": (True, None, NONE, LATE_RECEIPT, _partial(2)),
    "untrusted-provider-falls-through-to-later-row": (True, None, REFRESH, LATE_RECEIPT, WITNESSED),
    "future-publication-precedes-finality": (
        True,
        LATER_BOUNDARY + TICK,
        ALL,
        FRESH_CAPTURE,
        _quarantine(2, "FUTURE_PUBLICATION"),
    ),
    "explicit-partial-veto": (False, None, ALL, FRESH_CAPTURE, EXPLICIT_PARTIAL),
    "explicit-partial-precedes-boundary": (
        False,
        None,
        ALL,
        BatchEvidence(START),
        EXPLICIT_PARTIAL,
    ),
    "provider-precedes-export-and-later-row": (True, None, ALL, FRESH_CAPTURE, PROVIDER_FINAL),
    "export-precedes-later-row": (None, None, ALL, FRESH_CAPTURE, EXPORT_FINAL),
}


@pytest.mark.parametrize("case", FLAG_CASES)
def test_tc_007g_flags_and_precedence(case: str) -> None:
    flag, published, policy, evidence, expected = FLAG_CASES[case]
    row = replace(ROW, provider_final=flag, published_at=published)
    assert evaluate_finality((row, LATER), policy, evidence)[0] == expected


def test_tc_007g_policy_from_synthetic_profile() -> None:
    rules = {
        "version": 1,
        "weekdays": [1, 2, 3, 4, 5],
        "open": "09:00",
        "close": "17:00",
        "close_day_offset": 0,
        "coverage": {"start": "2024-03-07", "end": "2024-03-18"},
        "exceptions": {"2024-03-11": {"close": "13:00"}, "2024-03-12": {"closed": True}},
        "week_start": "monday",
        "finality": {"trusted_evidence": ["EXPORT"], "refresh_guarantee": False},
    }
    policy = policy_from_rules(rules)
    assert policy == FinalityPolicy(frozenset({EvidenceKind.EXPORT}), False)
    assert all(isinstance(kind, EvidenceKind) for kind in policy.trusted_evidence)


def test_tc_007g_empty() -> None:
    assert evaluate_finality((), ALL, AT_BOUNDARY) == ()


def test_tc_007g_domain_boundary() -> None:
    source = Path(finality.__file__).read_text(encoding="utf-8")
    for forbidden in (
        "trading_analysis.data",
        "trading_analysis.database",
        "trading_analysis.services",
        "datetime.now",
        "system_clock",
    ):
        assert forbidden not in source
