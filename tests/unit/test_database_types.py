"""TC-006b storage bind and result processing without a database."""

from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, cast
from uuid import UUID

import pytest
from sqlalchemy import TypeDecorator
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.engine import Dialect

from trading_analysis.database import types as domain

SENTINEL = "synthetic-value-must-stay-private"
THAI_OFFSET = timezone(timedelta(hours=7))


def _reject(process: Callable[[Any], object], value: object) -> None:
    with pytest.raises(domain.StorageDomainError) as exc:
        process(value)
    message = str(exc.value)
    assert SENTINEL not in message
    assert (str(value) or repr(value)) not in message


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("10", "10"),
        ("10.50", "10.5"),
        ("0E-7", "0"),
        ("-0", "0"),
        ("1E+3", "1000"),
        ("-0.000000000001", "-0.000000000001"),
        ("999999999999999999.999999999999", "999999999999999999.999999999999"),
        ("1.0000000000000", "1"),
    ],
)
def test_tc_006b_canonical_decimal(value: str, expected: str) -> None:
    assert domain.canonical_decimal(Decimal(value)) == expected


@pytest.mark.parametrize(
    "value",
    [
        Decimal("1234567890123456789"),
        Decimal("0.1234567890123"),
        Decimal("NaN"),
        Decimal("sNaN"),
        Decimal("Infinity"),
        9876.5,
        9876,
        SENTINEL,
    ],
)
def test_tc_006b_invalid_decimal(value: object) -> None:
    _reject(domain.canonical_decimal, value)


@pytest.mark.parametrize(
    ("value", "micros", "expected_utc"),
    [
        (datetime(1970, 1, 1, tzinfo=UTC), 0, datetime(1970, 1, 1, tzinfo=UTC)),
        (
            datetime(1969, 12, 31, 23, 59, 59, 999999, UTC),
            -1,
            datetime(1969, 12, 31, 23, 59, 59, 999999, UTC),
        ),
        (datetime(1, 1, 1, tzinfo=UTC), -62135596800000000, datetime(1, 1, 1, tzinfo=UTC)),
        (
            datetime(9999, 12, 31, 23, 59, 59, 999999, UTC),
            253402300799999999,
            datetime(9999, 12, 31, 23, 59, 59, 999999, UTC),
        ),
        (datetime(1970, 1, 1, 7, tzinfo=THAI_OFFSET), 0, datetime(1970, 1, 1, tzinfo=UTC)),
    ],
)
def test_tc_006b_instant_conversion(value: datetime, micros: int, expected_utc: datetime) -> None:
    assert domain.instant_to_micros(value) == micros
    decoded = domain.micros_to_instant(micros)
    assert decoded == expected_utc
    assert decoded.tzinfo is UTC


def test_tc_006b_naive_instant() -> None:
    _reject(domain.instant_to_micros, datetime(2000, 1, 1))


@pytest.mark.parametrize("value", [True, -62135596800000001, 253402300800000000])
def test_tc_006b_invalid_micros(value: int) -> None:
    _reject(domain.micros_to_instant, value)


@pytest.fixture(
    params=[sqlite.dialect(), cast(type[Dialect], postgresql.dialect)()],
    ids=["sqlite", "postgresql"],
)
def dialect(request: pytest.FixtureRequest) -> Dialect:
    return cast(Dialect, request.param)


SYNTHETIC_ID = UUID("00000000-0000-0000-0000-000000000012")
OBJECT = {"version": 1, "options": {"z": "ไทย", "a": 2}}
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)


@pytest.mark.parametrize(
    ("storage", "value", "sqlite_value", "postgres_value", "expected"),
    [
        pytest.param(
            domain.ID(),
            SYNTHETIC_ID,
            "00000000-0000-0000-0000-000000000012",
            SYNTHETIC_ID,
            SYNTHETIC_ID,
            id="id",
        ),
        pytest.param(domain.Label(), "x", "x", "x", "x", id="label-min"),
        pytest.param(domain.Label(), *(["x" * 255] * 4), id="label-max"),
        pytest.param(domain.Text(), *(["x" * 2048] * 4), id="text-max"),
        pytest.param(domain.Digest(), *(["a" * 64] * 4), id="digest"),
        pytest.param(domain.Count(), 0, 0, 0, 0, id="count-min"),
        pytest.param(domain.Count(), *([2**63 - 1] * 4), id="count-max"),
        pytest.param(domain.Flag(), True, 1, True, True, id="flag-true"),
        pytest.param(domain.Flag(), False, 0, False, False, id="flag-false"),
        pytest.param(
            domain.Date(),
            date(2024, 2, 29),
            "2024-02-29",
            date(2024, 2, 29),
            date(2024, 2, 29),
            id="date",
        ),
        pytest.param(
            domain.Instant(),
            datetime(1970, 1, 1, 7, tzinfo=THAI_OFFSET),
            0,
            EPOCH,
            EPOCH,
            id="instant",
        ),
        pytest.param(
            domain.DecimalType(positive=True),
            Decimal("10.50"),
            "10.5",
            Decimal("10.5"),
            Decimal("10.5"),
            id="decimal",
        ),
        pytest.param(
            domain.Object(),
            OBJECT,
            '{"options":{"a":2,"z":"ไทย"},"version":1}',
            OBJECT,
            OBJECT,
            id="object",
        ),
    ],
)
def test_tc_006b_storage_processors(
    dialect: Dialect,
    storage: TypeDecorator[Any],
    value: object,
    sqlite_value: object,
    postgres_value: object,
    expected: object,
) -> None:
    encoded = sqlite_value if dialect.name == "sqlite" else postgres_value
    bound = storage.process_bind_param(value, dialect)
    assert type(bound) is type(encoded) and bound == encoded
    if isinstance(encoded, Decimal) and isinstance(bound, Decimal):
        assert bound.as_tuple() == encoded.as_tuple()
    result = storage.process_result_value(encoded, dialect)
    assert type(result) is type(expected) and result == expected
    if isinstance(result, datetime):
        assert result.tzinfo is UTC


@pytest.mark.parametrize(
    ("storage", "value"),
    [
        pytest.param(domain.ID(), SENTINEL, id="id"),
        pytest.param(domain.Label(), "", id="empty-label"),
        pytest.param(domain.Label(), "x" * 256, id="long-label"),
        pytest.param(domain.Label(), SENTINEL + "\0", id="nul-label"),
        pytest.param(domain.Text(), "x" * 2049, id="long-text"),
        pytest.param(domain.Digest(), "A" * 64, id="uppercase-digest"),
        pytest.param(domain.Digest(), "a" * 63, id="short-digest"),
        pytest.param(domain.Digest(), "a" * 65, id="long-digest"),
        pytest.param(domain.Digest(), "a" * 63 + "g", id="nonhex-digest"),
        pytest.param(domain.Count(), -1, id="negative-count"),
        pytest.param(domain.Count(), 2**63, id="overflowing-count"),
        pytest.param(domain.Count(), True, id="boolean-count"),
        pytest.param(domain.Flag(), 1, id="integer-flag"),
        pytest.param(domain.Date(), EPOCH, id="datetime-date"),
        pytest.param(domain.Instant(), datetime(2000, 1, 1), id="naive-instant"),
        pytest.param(domain.DecimalType(positive=True), Decimal("0"), id="zero-decimal"),
        pytest.param(domain.DecimalType(positive=True), Decimal("-2.5"), id="negative-decimal"),
        pytest.param(domain.Object(), {"value": SENTINEL}, id="missing-version"),
        pytest.param(domain.Object(), {"version": 0, "value": SENTINEL}, id="zero-version"),
        pytest.param(domain.Object(), {"version": True, "value": SENTINEL}, id="bool-version"),
        pytest.param(domain.Object(), [SENTINEL], id="list"),
        pytest.param(domain.Object(), {"version": 1, "nested": {42: SENTINEL}}, id="nonstring-key"),
        pytest.param(domain.Object(), {"version": 1, SENTINEL: float("nan")}, id="nan"),
    ],
)
def test_tc_006b_storage_rejection(
    dialect: Dialect, storage: TypeDecorator[Any], value: object
) -> None:
    _reject(lambda item: storage.process_bind_param(item, dialect), value)
