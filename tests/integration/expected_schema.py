"""Hand-transcribed registry definitions from docs/DATA_DICTIONARY.md."""

# Ordered name:type pairs, with '?' for nullable columns.
COLUMNS = {
    "instruments": (
        "id:ID public_key:Label symbol:Label asset_class:Label venue:Label base:Label "
        "quote:Label price_unit:Label tick_size:Decimal? display_scale:Count enabled:Flag"
    ),
    "session_profiles": (
        "id:ID name:Label version:Label zone:Label tzdata_version:Label rules:Object "
        "grace_seconds:Count verification:Label available_at:Instant profile_hash:Digest"
    ),
    "series": (
        "id:ID instrument_id:ID profile_id:ID provider:Label provider_symbol:Label "
        "quote_basis:Label adjustment:Label price_unit:Label volume_unit:Label? "
        "capabilities:Object rights_profile:Label definition_hash:Digest generation:Count"
    ),
}
PRIMARY_KEY = ["id"]
UNIQUES = {
    "instruments": ["public_key"],
    "session_profiles": ["name", "version"],
    "series": ["instrument_id", "definition_hash"],
}
# Both series foreign keys target id and restrict update and delete.
FOREIGN_KEYS = {"instrument_id": "instruments", "profile_id": "session_profiles"}
INDEXES = {"ix_series_profile_id": ["profile_id"]}
PHYSICAL_TYPES = {
    **dict.fromkeys(("Label", "Text", "Digest"), ("TEXT", "TEXT")),
    "ID": ("TEXT", "UUID"),
    "Count": ("INTEGER", "BIGINT"),
    "Flag": ("INTEGER", "BOOLEAN"),
    "Instant": ("INTEGER", "TIMESTAMP(6) WITH TIME ZONE"),
    "Date": ("TEXT", "DATE"),
    "Decimal": ("TEXT", "NUMERIC(30, 12)"),
    "Object": ("TEXT", "JSONB"),
}
