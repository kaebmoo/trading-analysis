"""Compare daily replay with separately stored receipt prefixes."""

from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager
from dataclasses import replace
from datetime import UTC, datetime
from itertools import count
from uuid import UUID

import sqlalchemy as sa

from trading_analysis.database.engine import create_engine_for_url
from trading_analysis.domain.finality import EvidenceKind as Evidence
from trading_analysis.services.importing import RevisionWriter
from trading_analysis.services.market_query import DailyQuery, MarketQueryService

from ..integration.conftest import database_url as database_url
from ..integration.conftest import insert_registry
from ..integration.conftest import migrated_url as migrated_url
from ..integration.conftest import prefix_url as prefix_url
from ..integration.conftest import registry_rows as registry_rows
from ..integration.test_revision_writer import AUTH, D1, D2, D3, D4, B, FrozenClock, Store, _bar
from ..integration.test_revision_writer import store as store


def _instant(day: int, hour: int = 0) -> datetime:
    return datetime(2000, 1, day, hour, tzinfo=UTC)


SCRIPT = (
    (_instant(8), (_bar(D1), _bar(D2, row_number=3))),
    (_instant(9), (_bar(D1),)),
    (
        _instant(10),
        (_bar(D3, is_final=False, evidence_kind=Evidence.PARTIAL), _bar(D4, row_number=3)),
    ),
    (_instant(11), (_bar(D2, values=B, authority=AUTH),)),
    (_instant(12), (_bar(D3, vintage="fresh", published_at=_instant(12)),)),
    (
        _instant(13),
        (
            _bar(
                D4,
                is_final=False,
                values=None,
                evidence_kind=Evidence.WITHDRAWAL,
                authority=replace(AUTH, reference="withdraw-4"),
            ),
        ),
    ),
)
CUTOFFS = (
    (_instant(7, 12), 0),
    (_instant(8), 1),
    (_instant(8, 12), 1),
    (_instant(9), 2),
    (_instant(9, 12), 2),
    (_instant(10), 3),
    (_instant(10, 12), 3),
    (_instant(11), 4),
    (_instant(11, 12), 4),
    (_instant(12), 5),
    (_instant(12, 12), 5),
    (_instant(13), 6),
    (_instant(13, 12), 6),
)


def _replay(store: Store, through: datetime) -> None:
    for index, (marker, bars) in enumerate(SCRIPT, 1):
        if marker > through:
            break
        store.clock.now = marker
        receipt = store.write(index, *bars)
        assert (receipt.generation, receipt.imported_at, receipt.available_at) == (
            index,
            marker,
            marker,
        )
        assert receipt.counts.valid == len(bars)
        assert receipt.counts.unchanged == (1 if index == 2 else 0)


def _date_only(store: Store, query: DailyQuery) -> tuple[tuple[object, ...], ...]:
    """Deliberately ignore the watermark and cutoff when selecting revisions."""
    _, _, _, bars, revisions = store.snapshot()
    result = []
    for bar in sorted(bars, key=lambda row: row["session_date"]):
        day = bar["session_date"]
        if bar["series_id"] != query.series_id or (query.first is not None and day < query.first):
            continue
        if query.last is not None and day > query.last:
            continue
        latest = max(
            (r for r in revisions if r["bar_id"] == bar["id"]), key=lambda r: r["revision_no"]
        )
        if not latest["withdrawn"] and (query.include_partial or latest["is_final"]):
            result.append(
                (
                    day,
                    bar["id"],
                    *(
                        latest[k]
                        for k in (
                            "id",
                            "is_final",
                            "open",
                            "high",
                            "low",
                            "close",
                            "volume",
                            "revision_no",
                        )
                    ),
                )
            )
    return tuple(result)


def test_tc_008e_daily_prefix_equivalence_and_date_only_mutant(
    store: Store,
    prefix_url: Callable[[int], AbstractContextManager[str]],
    registry_rows: dict[sa.Table, dict[str, object]],
    record_property: Callable[[str, object], None],
) -> None:
    _replay(store, CUTOFFS[-1][0])
    full_daily = MarketQueryService(store.engine).daily
    first_mutant_failure = None
    for index, (cutoff, expected_watermark) in enumerate(CUTOFFS):
        with prefix_url(index) as url:
            engine = create_engine_for_url(url)
            try:
                insert_registry(engine, registry_rows)
                clock, ids = FrozenClock(), count(1)

                def next_id(sequence: Iterator[int] = ids) -> UUID:
                    return UUID(int=next(sequence))

                writer = RevisionWriter(engine, clock=clock, id_factory=next_id)
                prefix = Store(engine, store.series_id, clock, writer)
                _replay(prefix, cutoff)
                prefix_daily = MarketQueryService(engine).daily
                latest = prefix_daily(DailyQuery(store.series_id))
                for include_partial in (False, True):
                    query = DailyQuery(
                        store.series_id,
                        first=D1,
                        last=D4,
                        as_of=cutoff,
                        include_partial=include_partial,
                    )
                    timestamp_only = full_daily(query)
                    assert timestamp_only.timestamp_only
                    assert timestamp_only.watermark == latest.watermark == expected_watermark, (
                        cutoff
                    )
                    pinned = replace(query, watermark=timestamp_only.watermark)
                    prefix_query = replace(query, watermark=latest.watermark)
                    full = full_daily(pinned)
                    assert full == prefix_daily(prefix_query), (
                        cutoff,
                        include_partial,
                    )
                    assert full == replace(timestamp_only, timestamp_only=False)
                    if _date_only(store, pinned) != _date_only(prefix, prefix_query):
                        if first_mutant_failure is None:
                            first_mutant_failure = cutoff
            finally:
                engine.dispose()
    assert first_mutant_failure == _instant(7, 12), f"First mutant mismatch: {first_mutant_failure}"
    record_property("first_mutant_cutoff", first_mutant_failure.isoformat())
