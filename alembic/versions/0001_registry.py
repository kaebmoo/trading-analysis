"""Create the initial three-table registry."""

from alembic import op

revision = "0001"
down_revision = None


def _labels(table: str, names: str, *, nullable: bool = False) -> str:
    required = "" if nullable else " NOT NULL"
    return ",\n".join(
        f'"{name}" TEXT{required} CONSTRAINT ck_{table}_{name}_length '
        f'CHECK (length("{name}") BETWEEN 1 AND 255)'
        for name in names.split()
    )


def upgrade() -> None:
    """Create the registry tables in dependency order."""
    sqlite = op.get_bind().dialect.name == "sqlite"

    def physical(sqlite_type: str, postgres_type: str) -> str:
        return sqlite_type if sqlite else postgres_type

    id_type = physical("TEXT", "UUID")
    count = physical("INTEGER", "BIGINT")
    flag = physical("INTEGER", "BOOLEAN")
    instant = physical("INTEGER", "TIMESTAMP(6) WITH TIME ZONE")
    decimal = physical("TEXT", "NUMERIC(30,12)")
    obj = physical("TEXT", "JSONB")
    # SQLite relies on the application validator for tick_size positivity.
    instrument_check = physical(
        "CONSTRAINT ck_instruments_enabled_flag CHECK (enabled IN (0, 1))",
        "CONSTRAINT ck_instruments_tick_size_positive CHECK (tick_size > 0)",
    )
    instant_check = (
        "CONSTRAINT ck_session_profiles_available_at_integer "
        "CHECK (typeof(available_at) = 'integer'),"
        if sqlite
        else ""
    )

    def digest(name: str) -> str:
        # SQLite uses GLOB. PostgreSQL uses a regex with ASCII collation.
        glob = f"{name} NOT GLOB '*[^0-9a-f]*' AND instr({name}, char(0)) = 0"
        pattern = physical(glob, f"""{name} COLLATE "C" ~ '^[0-9a-f]+$'""")
        return f"length({name}) = 64 AND {pattern}"

    op.execute(f"""
        CREATE TABLE instruments (
            id {id_type} NOT NULL CONSTRAINT pk_instruments PRIMARY KEY,
            {_labels("instruments", "public_key symbol asset_class venue base quote price_unit")},
            tick_size {decimal}, display_scale {count} NOT NULL,
            enabled {flag} NOT NULL,
            CONSTRAINT uq_instruments_public_key UNIQUE (public_key),
            CONSTRAINT ck_instruments_public_key_upper CHECK (public_key = upper(public_key)),
            CONSTRAINT ck_instruments_display_scale_range CHECK (display_scale BETWEEN 0 AND 12),
            {instrument_check}
        )
    """)
    op.execute(f"""
        CREATE TABLE session_profiles (
            id {id_type} NOT NULL CONSTRAINT pk_session_profiles PRIMARY KEY,
            {_labels("session_profiles", "name version zone tzdata_version")},
            rules {obj} NOT NULL, grace_seconds {count} NOT NULL,
            {_labels("session_profiles", "verification")},
            available_at {instant} NOT NULL, profile_hash TEXT NOT NULL,
            CONSTRAINT uq_session_profiles_name_version UNIQUE (name, version),
            CONSTRAINT ck_session_profiles_verification_enum
                CHECK (verification IN ('VERIFIED', 'ASSUMED', 'SYNTHETIC')),
            CONSTRAINT ck_session_profiles_grace_seconds_min CHECK (grace_seconds >= 0),
            {instant_check}
            CONSTRAINT ck_session_profiles_profile_hash_digest CHECK ({digest("profile_hash")})
        )
    """)
    op.execute(f"""
        CREATE TABLE series (
            id {id_type} NOT NULL CONSTRAINT pk_series PRIMARY KEY,
            instrument_id {id_type} NOT NULL, profile_id {id_type} NOT NULL,
            {_labels("series", "provider provider_symbol quote_basis adjustment price_unit")},
            {_labels("series", "volume_unit", nullable=True)},
            capabilities {obj} NOT NULL,
            {_labels("series", "rights_profile")},
            definition_hash TEXT NOT NULL, generation {count} NOT NULL,
            CONSTRAINT uq_series_instrument_id_definition_hash
                UNIQUE (instrument_id, definition_hash),
            CONSTRAINT fk_series_instrument_id_instruments FOREIGN KEY (instrument_id)
                REFERENCES instruments (id) ON UPDATE RESTRICT ON DELETE RESTRICT,
            CONSTRAINT fk_series_profile_id_session_profiles FOREIGN KEY (profile_id)
                REFERENCES session_profiles (id) ON UPDATE RESTRICT ON DELETE RESTRICT,
            CONSTRAINT ck_series_generation_min CHECK (generation >= 0),
            CONSTRAINT ck_series_definition_hash_digest CHECK ({digest("definition_hash")})
        )
    """)
    op.create_index("ix_series_profile_id", "series", ["profile_id"])


def downgrade() -> None:
    """Drop the registry tables in reverse dependency order."""
    op.drop_table("series")
    op.drop_table("session_profiles")
    op.drop_table("instruments")
