"""Hand-transcribed Phase 1 definitions from docs/DATA_DICTIONARY.md."""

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

MARKET_COLUMNS = {
    "data_imports": (
        "id:ID series_id:ID generation:Count request_digest:Digest checksum:Digest "
        "source_name:Text parser_version:Label authority:Object evidence:Object "
        "imported_at:Instant available_at:Instant? original:Count valid:Count rejected:Count "
        "duplicates:Count "
        "inserted:Count updated:Count unchanged:Count first_end:Instant? last_end:Instant? "
        "row_map:Object status:Label"
    ),
    "data_quality_issues": (
        "id:ID import_id:ID location:Label field:Label rule:Label "
        "severity:Label disposition:Label detail:Text"
    ),
    "market_data": (
        "id:ID series_id:ID timeframe:Label timestamp:Instant "
        "session_date:Date session_start:Instant"
    ),
    "market_data_revisions": (
        "id:ID bar_id:ID revision_no:Count previous_id:ID? import_id:ID row_number:Count? "
        "open:Decimal? high:Decimal? low:Decimal? close:Decimal? volume:Decimal? "
        "is_final:Flag withdrawn:Flag validation:Label evidence_kind:Label vintage:Label? "
        "published_at:Instant? content_hash:Digest"
    ),
}
MARKET_UNIQUES = {
    "data_imports": [["series_id", "request_digest"], ["series_id", "generation"]],
    "data_quality_issues": [["import_id", "location", "field", "rule"]],
    "market_data": [
        ["series_id", "timeframe", "timestamp"],
        ["series_id", "timeframe", "session_date"],
    ],
    "market_data_revisions": [["bar_id", "revision_no"], ["bar_id", "import_id"]],
}
# Each foreign key targets the parent's id and restricts update and delete.
MARKET_FOREIGN_KEYS = {
    "data_imports": {"series_id": "series"},
    "data_quality_issues": {"import_id": "data_imports"},
    "market_data": {"series_id": "series"},
    "market_data_revisions": {
        "bar_id": "market_data",
        "previous_id": "market_data_revisions",
        "import_id": "data_imports",
    },
}
MARKET_INDEXES = {
    "data_imports": {
        "ix_data_imports_series_id_available_at_generation": [
            "series_id",
            "available_at",
            "generation",
        ],
        "ix_data_imports_series_id_checksum": ["series_id", "checksum"],
    },
    "market_data_revisions": {
        "ix_market_data_revisions_previous_id": ["previous_id"],
        "ix_market_data_revisions_import_id": ["import_id"],
    },
}

# Expected CHECK name suffixes, after ck_<table>_.
CHECKS = {
    "instruments": (
        "public_key_length symbol_length asset_class_length venue_length base_length quote_length "
        "price_unit_length public_key_upper display_scale_range"
    ),
    "session_profiles": (
        "name_length version_length zone_length tzdata_version_length verification_length "
        "profile_hash_digest grace_seconds_min verification_enum"
    ),
    "series": (
        "provider_length provider_symbol_length quote_basis_length adjustment_length "
        "price_unit_length volume_unit_length rights_profile_length definition_hash_digest "
        "generation_min"
    ),
    "data_imports": (
        "generation_min request_digest_digest checksum_digest source_name_length "
        "parser_version_length authority_object evidence_object row_map_object status_length "
        "status_enum original_balance valid_balance end_presence valid_end_presence end_order "
        "rejected_empty original_min valid_min rejected_min duplicates_min inserted_min "
        "updated_min unchanged_min"
    ),
    "data_quality_issues": (
        "location_length field_length rule_length severity_length disposition_length detail_length "
        "severity_enum disposition_enum"
    ),
    "market_data": "timeframe_length timeframe_enum session_order",
    "market_data_revisions": (
        "revision_no_min predecessor_presence row_number_min state later_row_source "
        "validation_length evidence_kind_length vintage_length content_hash_digest"
    ),
}
SQLITE_CHECKS = {
    "instruments": "enabled_flag",
    "session_profiles": "available_at_integer",
    "data_imports": (
        "generation_integer imported_at_integer available_at_integer original_integer "
        "valid_integer rejected_integer duplicates_integer inserted_integer updated_integer "
        "unchanged_integer first_end_integer last_end_integer"
    ),
    "market_data": "timestamp_integer session_start_integer",
    "market_data_revisions": "revision_no_integer row_number_integer published_at_integer "
    "is_final_flag withdrawn_flag",
}
POSTGRES_CHECKS = {"instruments": "tick_size_positive"}
