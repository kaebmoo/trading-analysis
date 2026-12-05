"""SQLAlchemy Core definitions for the three Phase 1 registry tables."""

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

for _table in metadata.tables.values():
    for _column in _table.columns:
        _name = _column.name
        if isinstance(_column.type, domain.Label):
            _table.append_constraint(
                sa.CheckConstraint(f"length({_name}) BETWEEN 1 AND 255", name=f"{_name}_length")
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
