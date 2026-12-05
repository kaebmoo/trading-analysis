"""SQLAlchemy Core definitions for the seven Phase 1 tables."""

import sqlalchemy as sa

from trading_analysis.database import types as domain

metadata = sa.MetaData(
    naming_convention={
        "pk": "pk_%(table_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "uq": "uq_%(table_name)s_%(column_0_N_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    }
)


def _labels(*names: str) -> list[sa.Column[str]]:
    return [sa.Column(name, domain.Label(), nullable=False) for name in names]


_verification = "verification IN ('VERIFIED', 'ASSUMED', 'SYNTHETIC')"


def _foreign_key(target: str) -> sa.ForeignKey:
    return sa.ForeignKey(f"{target}.id", onupdate="RESTRICT", ondelete="RESTRICT")


instruments = sa.Table(
    "instruments",
    metadata,
    sa.Column("id", domain.ID(), primary_key=True),
    sa.Column("public_key", domain.Label(), nullable=False, unique=True),
    *_labels("symbol", "asset_class", "venue", "base", "quote", "price_unit"),
    sa.Column("tick_size", domain.DecimalType(positive=True), nullable=True),
    sa.Column("display_scale", domain.Count(), nullable=False),
    sa.Column("enabled", domain.Flag(), nullable=False),
    sa.CheckConstraint("public_key = upper(public_key)", name="public_key_upper"),
    sa.CheckConstraint("display_scale BETWEEN 0 AND 12", name="display_scale_range"),
    sa.CheckConstraint("enabled IN (0, 1)", name="enabled_flag").ddl_if(dialect="sqlite"),
    # SQLite stores decimal text and relies on the application validator for positivity.
    sa.CheckConstraint("tick_size > 0", name="tick_size_positive").ddl_if(dialect="postgresql"),
)
session_profiles = sa.Table(
    "session_profiles",
    metadata,
    sa.Column("id", domain.ID(), primary_key=True),
    *_labels("name", "version", "zone", "tzdata_version"),
    sa.Column("rules", domain.Object(), nullable=False),
    sa.Column("grace_seconds", domain.Count(), nullable=False),
    sa.Column("verification", domain.Label(), nullable=False),
    sa.Column("available_at", domain.Instant(), nullable=False),
    sa.Column("profile_hash", domain.Digest(), nullable=False),
    sa.UniqueConstraint("name", "version"),
    sa.CheckConstraint("grace_seconds >= 0", name="grace_seconds_min"),
    sa.CheckConstraint(_verification, name="verification_enum"),
    sa.CheckConstraint("typeof(available_at) = 'integer'", name="available_at_integer").ddl_if(
        dialect="sqlite"
    ),
)
series = sa.Table(
    "series",
    metadata,
    sa.Column("id", domain.ID(), primary_key=True),
    sa.Column("instrument_id", domain.ID(), _foreign_key("instruments"), nullable=False),
    sa.Column("profile_id", domain.ID(), _foreign_key("session_profiles"), nullable=False),
    sa.Index(None, "profile_id"),
    *_labels("provider", "provider_symbol", "quote_basis", "adjustment", "price_unit"),
    sa.Column("volume_unit", domain.Label(), nullable=True),
    sa.Column("capabilities", domain.Object(), nullable=False),
    sa.Column("rights_profile", domain.Label(), nullable=False),
    sa.Column("definition_hash", domain.Digest(), nullable=False),
    sa.Column("generation", domain.Count(), nullable=False),
    sa.UniqueConstraint("instrument_id", "definition_hash"),
    sa.CheckConstraint("generation >= 0", name="generation_min"),
)


def _sqlite_integers(required: str, optional: str = "") -> list[sa.CheckConstraint]:
    checks = []
    for names, nullable in ((required, False), (optional, True)):
        for name in names.split():
            prefix = f"{name} IS NULL OR " if nullable else ""
            check = sa.CheckConstraint(
                f"{prefix}typeof({name}) = 'integer'", name=f"{name}_integer"
            )
            checks.append(check.ddl_if(dialect="sqlite"))
    return checks


_receipt_counts = (
    "original",
    "valid",
    "rejected",
    "duplicates",
    "inserted",
    "updated",
    "unchanged",
)

data_imports = sa.Table(
    "data_imports",
    metadata,
    sa.Column("id", domain.ID(), primary_key=True),
    sa.Column("series_id", domain.ID(), _foreign_key("series"), nullable=False),
    sa.Column("generation", domain.Count(), nullable=False),
    sa.Column("request_digest", domain.Digest(), nullable=False),
    sa.Column("checksum", domain.Digest(), nullable=False),
    sa.Column("source_name", domain.Text(), nullable=False),
    *_labels("parser_version"),
    sa.Column("authority", domain.Object(), nullable=False),
    sa.Column("evidence", domain.Object(), nullable=False),
    sa.Column("imported_at", domain.Instant(), nullable=False),
    sa.Column("available_at", domain.Instant(), nullable=True),
    *(sa.Column(name, domain.Count(), nullable=False) for name in _receipt_counts),
    sa.Column("first_end", domain.Instant(), nullable=True),
    sa.Column("last_end", domain.Instant(), nullable=True),
    sa.Column("row_map", domain.Object(), nullable=False),
    *_labels("status"),
    sa.UniqueConstraint("series_id", "request_digest"),
    sa.UniqueConstraint("series_id", "generation"),
    sa.Index(None, "series_id", "available_at", "generation"),
    sa.Index(None, "series_id", "checksum"),
    sa.CheckConstraint("generation >= 1", name="generation_min"),
    sa.CheckConstraint("status IN ('ACCEPTED', 'WITH_ISSUES', 'REJECTED')", name="status_enum"),
    sa.CheckConstraint("original = valid + rejected + duplicates", name="original_balance"),
    sa.CheckConstraint("valid = inserted + updated + unchanged", name="valid_balance"),
    sa.CheckConstraint("(first_end IS NULL) = (last_end IS NULL)", name="end_presence"),
    sa.CheckConstraint("(valid = 0) = (first_end IS NULL)", name="valid_end_presence"),
    sa.CheckConstraint("first_end IS NULL OR first_end <= last_end", name="end_order"),
    sa.CheckConstraint("status <> 'REJECTED' OR valid = 0", name="rejected_empty"),
    *(sa.CheckConstraint(f"{name} >= 0", name=f"{name}_min") for name in _receipt_counts),
    *_sqlite_integers(
        "generation imported_at " + " ".join(_receipt_counts), "available_at first_end last_end"
    ),
)

for _name in ("authority", "evidence", "row_map"):
    data_imports.append_constraint(
        sa.CheckConstraint(
            f"CASE WHEN json_valid({_name}) THEN "
            f"json_type({_name}) = 'object' AND coalesce("
            f"json_type({_name}, '$.version') = 'integer' "
            f"AND json_extract({_name}, '$.version') >= 1, 0) ELSE 0 END",
            name=f"{_name}_object",
        ).ddl_if(dialect="sqlite")
    )
    data_imports.append_constraint(
        sa.CheckConstraint(
            f"jsonb_typeof({_name}) = 'object' AND coalesce("
            f"jsonb_typeof({_name} -> 'version') = 'number' "
            f"""AND ({_name} ->> 'version') COLLATE "C" ~ '^[1-9][0-9]*$', FALSE)""",
            name=f"{_name}_object",
        ).ddl_if(dialect="postgresql")
    )

data_quality_issues = sa.Table(
    "data_quality_issues",
    metadata,
    sa.Column("id", domain.ID(), primary_key=True),
    sa.Column("import_id", domain.ID(), _foreign_key("data_imports"), nullable=False),
    *_labels("location", "field", "rule", "severity", "disposition"),
    sa.Column("detail", domain.Text(), nullable=False),
    sa.UniqueConstraint("import_id", "location", "field", "rule"),
    sa.CheckConstraint("severity IN ('INFO', 'WARNING', 'ERROR')", name="severity_enum"),
    sa.CheckConstraint(
        "disposition IN ('ACCEPT', 'SKIP', 'REJECT', 'QUARANTINE')", name="disposition_enum"
    ),
)

market_data = sa.Table(
    "market_data",
    metadata,
    sa.Column("id", domain.ID(), primary_key=True),
    sa.Column("series_id", domain.ID(), _foreign_key("series"), nullable=False),
    *_labels("timeframe"),
    sa.Column("timestamp", domain.Instant(), nullable=False),
    sa.Column("session_date", domain.Date(), nullable=False),
    sa.Column("session_start", domain.Instant(), nullable=False),
    sa.UniqueConstraint("series_id", "timeframe", "timestamp"),
    sa.UniqueConstraint("series_id", "timeframe", "session_date"),
    sa.CheckConstraint("timeframe = '1D'", name="timeframe_enum"),
    sa.CheckConstraint("session_start < timestamp", name="session_order"),
    *_sqlite_integers("timestamp session_start"),
)

_prices = ("open", "high", "low", "close")
_priced = " AND ".join(f"{name} IS NOT NULL" for name in _prices)
_empty = " AND ".join(f"{name} IS NULL" for name in (*_prices, "volume"))
_revision_state = (
    "(withdrawn = {false} AND validation = 'ACCEPTED' AND " + _priced + " AND ("
    "(is_final = {false} AND evidence_kind = 'PARTIAL') OR "
    "(is_final = {true} AND evidence_kind IN ('EXPORT', 'LATER_ROW', 'PROVIDER')))) OR "
    "(is_final = {false} AND withdrawn = {true} AND validation = 'WITHDRAWN' AND "
    "evidence_kind = 'WITHDRAWAL' AND " + _empty + " AND previous_id IS NOT NULL)"
)

market_data_revisions = sa.Table(
    "market_data_revisions",
    metadata,
    sa.Column("id", domain.ID(), primary_key=True),
    sa.Column("bar_id", domain.ID(), _foreign_key("market_data"), nullable=False),
    sa.Column("revision_no", domain.Count(), nullable=False),
    sa.Column("previous_id", domain.ID(), _foreign_key("market_data_revisions"), nullable=True),
    sa.Column("import_id", domain.ID(), _foreign_key("data_imports"), nullable=False),
    sa.Column("row_number", domain.Count(), nullable=True),
    *(sa.Column(name, domain.DecimalType(), nullable=True) for name in (*_prices, "volume")),
    sa.Column("is_final", domain.Flag(), nullable=False),
    sa.Column("withdrawn", domain.Flag(), nullable=False),
    *_labels("validation", "evidence_kind"),
    sa.Column("vintage", domain.Label(), nullable=True),
    sa.Column("published_at", domain.Instant(), nullable=True),
    sa.Column("content_hash", domain.Digest(), nullable=False),
    sa.UniqueConstraint("bar_id", "revision_no"),
    sa.UniqueConstraint("bar_id", "import_id"),
    sa.Index(None, "previous_id"),
    sa.Index(None, "import_id"),
    sa.CheckConstraint("revision_no >= 1", name="revision_no_min"),
    sa.CheckConstraint("(revision_no = 1) = (previous_id IS NULL)", name="predecessor_presence"),
    sa.CheckConstraint("row_number IS NULL OR row_number >= 1", name="row_number_min"),
    sa.CheckConstraint(
        "row_number IS NOT NULL OR evidence_kind <> 'LATER_ROW'", name="later_row_source"
    ),
    *_sqlite_integers("revision_no", "row_number published_at"),
    sa.CheckConstraint("is_final IN (0, 1)", name="is_final_flag").ddl_if(dialect="sqlite"),
    sa.CheckConstraint("withdrawn IN (0, 1)", name="withdrawn_flag").ddl_if(dialect="sqlite"),
    sa.CheckConstraint(_revision_state.format(false="0", true="1"), name="state").ddl_if(
        dialect="sqlite"
    ),
    sa.CheckConstraint(_revision_state.format(false="FALSE", true="TRUE"), name="state").ddl_if(
        dialect="postgresql"
    ),
)

for _table in metadata.tables.values():
    for _column in _table.columns:
        _name = _column.name
        if isinstance(_column.type, domain.Label):
            _limit = 2048 if isinstance(_column.type, domain.Text) else 255
            _table.append_constraint(
                sa.CheckConstraint(
                    f"length({_name}) BETWEEN 1 AND {_limit}", name=f"{_name}_length"
                )
            )
        if isinstance(_column.type, domain.Digest):
            # SQLite uses GLOB. PostgreSQL uses a regex with ASCII collation.
            for _dialect, _hex in (
                ("sqlite", f"{_name} NOT GLOB '*[^0-9a-f]*' AND instr({_name}, char(0)) = 0"),
                ("postgresql", f"""{_name} COLLATE "C" ~ '^[0-9a-f]+$'"""),
            ):
                _check = sa.CheckConstraint(
                    f"length({_name}) = 64 AND {_hex}", name=f"{_name}_digest"
                )
                _table.append_constraint(_check.ddl_if(dialect=_dialect))
