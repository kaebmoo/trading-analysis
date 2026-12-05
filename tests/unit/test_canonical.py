"""Independent TC-005a canonical JSON and series identity vectors."""

import hashlib
from dataclasses import asdict, replace
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from trading_analysis.core.canonical import CanonicalValueError, canonical_hash, canonical_json
from trading_analysis.domain.registry import Series, SeriesDefinition, series_definition_hash

CAPABILITIES = {"version": 1, "intervals": ["1D"], "volume": "none"}
DEFINITION = SeriesDefinition("synthetic", "GOLD", "midpoint", "raw", "USD/ozt", None, CAPABILITIES)
KEY, PROFILE_HASH = "XAU-USD", "a" * 64
THAI_OFFSET = timezone(timedelta(hours=7))
EXAMPLE_ID = UUID("ABCDEF00-0000-0000-0000-000000000001")


@pytest.mark.parametrize(
    ("value", "literal"),
    [
        (
            {"z": None, "a": {"y": "ไทย", "x": Decimal("10.50")}},
            '{"a":{"x":"10.5","y":"ไทย"},"z":null}',
        ),
        ((True, 1, False, 0, Decimal("1E+3"), Decimal("-0.000")), '[true,1,false,0,"1000","0"]'),
        (
            [datetime(2024, 2, 29, 7, tzinfo=THAI_OFFSET), date(2024, 2, 29), EXAMPLE_ID],
            '["2024-02-29T00:00:00.000000Z","2024-02-29","abcdef00-0000-0000-0000-000000000001"]',
        ),
        (Decimal("0.1234567890123"), '"0.1234567890123"'),
    ],
)
def test_tc_005a_canonical_json_and_hash(value: object, literal: str) -> None:
    assert canonical_json(value) == literal
    assert canonical_hash(value) == hashlib.sha256(literal.encode("utf-8")).hexdigest()


@pytest.mark.parametrize(
    "value",
    [
        1.25,
        float("nan"),
        datetime(2024, 2, 29),
        {"nested": {42: "private"}},
        {"private"},
        b"private",
        bytearray(b"private"),
        Decimal("NaN"),
        Decimal("sNaN"),
        Decimal("Infinity"),
        object(),
        "\ud800",
    ],
)
def test_tc_005a_rejects_noncanonical_values(value: object) -> None:
    for encode in (canonical_json, canonical_hash):
        with pytest.raises(CanonicalValueError) as error:
            encode(value)
        assert "private" not in str(error.value)


def test_tc_005a_semantic_hash_equality() -> None:
    assert canonical_hash({"b": 2, "a": {"z": False, "x": Decimal("1.0")}}) == canonical_hash(
        {"a": {"x": Decimal("1"), "z": False}, "b": 2}
    )
    assert canonical_hash([1, 2]) != canonical_hash([2, 1])
    assert canonical_hash(True) != canonical_hash(1)


@pytest.mark.parametrize(
    ("key", "profile_hash", "definition"),
    [
        ("OTHER", PROFILE_HASH, DEFINITION),
        (KEY, "b" * 64, DEFINITION),
        (KEY, PROFILE_HASH, replace(DEFINITION, provider="other")),
        (KEY, PROFILE_HASH, replace(DEFINITION, provider_symbol="OTHER")),
        (KEY, PROFILE_HASH, replace(DEFINITION, quote_basis="bid")),
        (KEY, PROFILE_HASH, replace(DEFINITION, adjustment="alternate")),
        (KEY, PROFILE_HASH, replace(DEFINITION, price_unit="USD/g")),
        (KEY, PROFILE_HASH, replace(DEFINITION, volume_unit="ozt")),
        (
            KEY,
            PROFILE_HASH,
            replace(DEFINITION, capabilities=DEFINITION.capabilities | {"version": 2}),
        ),
    ],
)
def test_tc_005a_hash_changes_for_each_semantic_field(
    key: str, profile_hash: str, definition: SeriesDefinition
) -> None:
    assert series_definition_hash(key, profile_hash, definition) != series_definition_hash(
        KEY, PROFILE_HASH, DEFINITION
    )


def test_tc_005a_definition_hash_envelope_and_exclusions() -> None:
    literal = (
        '{"adjustment":"raw","capabilities":{"intervals":["1D"],"version":1,"volume":"none"},'
        '"instrument_public_key":"XAU-USD","kind":"series-definition","price_unit":"USD/ozt",'
        f'"profile_hash":"{"a" * 64}","provider":"synthetic","provider_symbol":"GOLD",'
        '"quote_basis":"midpoint","version":1,"volume_unit":null}'
    )
    expected = hashlib.sha256(literal.encode("utf-8")).hexdigest()
    row = Series(
        **asdict(DEFINITION),
        id=uuid4(),
        instrument_id=uuid4(),
        profile_id=uuid4(),
        rights_profile="synthetic-a",
        definition_hash=expected,
        generation=0,
    )
    other_grant = replace(row, rights_profile="synthetic-b")
    for definition in (DEFINITION, replace(DEFINITION), row, other_grant):
        assert series_definition_hash(KEY, PROFILE_HASH, definition) == expected
