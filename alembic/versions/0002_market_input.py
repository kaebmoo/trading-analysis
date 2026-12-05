"""Create the four Phase 1 market input tables."""

from alembic import op

revision = "0002"
down_revision = "0001"

_SEALED_TABLES = ("data_imports", "data_quality_issues", "market_data", "market_data_revisions")


def _create_seal_triggers(sqlite: bool) -> None:
    receipt_fields = (
        "id series_id generation request_digest checksum source_name parser_version authority "
        "evidence imported_at original valid rejected duplicates inserted updated unchanged "
        "first_end last_end row_map status"
    )
    equality = "IS" if sqlite else "IS NOT DISTINCT FROM"
    marker = " AND ".join(
        ["OLD.available_at IS NULL", "NEW.available_at IS NOT NULL"]
        + [f"OLD.{name} {equality} NEW.{name}" for name in receipt_fields.split()]
    )
    if not sqlite:
        op.execute("""
            CREATE FUNCTION fn_reject_sealed_change() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                RAISE EXCEPTION 'sealed row' USING ERRCODE = 'restrict_violation';
                RETURN NULL;
            END;
            $$
        """)
        op.execute(f"""
            CREATE FUNCTION fn_data_imports_marker_only() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF {marker} THEN
                    RETURN NEW;
                END IF;
                RAISE EXCEPTION 'sealed row' USING ERRCODE = 'restrict_violation';
                RETURN NULL;
            END;
            $$
        """)

    for table in _SEALED_TABLES:
        for event in ("update", "delete") if sqlite else ("update", "delete", "truncate"):
            name = f"tr_{table}_no_{event}"
            marker_only = (table, event) == ("data_imports", "update")
            if sqlite:
                when = f"WHEN NOT ({marker})" if marker_only else ""
                op.execute(f"""
                    CREATE TRIGGER {name} BEFORE {event} ON {table}
                    FOR EACH ROW {when}
                    BEGIN SELECT RAISE(ABORT, 'sealed row'); END
                """)
            else:
                function = (
                    "fn_data_imports_marker_only" if marker_only else "fn_reject_sealed_change"
                )
                level = "STATEMENT" if event == "truncate" else "ROW"
                op.execute(f"""
                    CREATE TRIGGER {name} BEFORE {event} ON {table}
                    FOR EACH {level} EXECUTE FUNCTION {function}()
                """)


def _labels(table: str, names: str, *, nullable: bool = False) -> str:
    required = "" if nullable else " NOT NULL"
    return ",\n".join(
        f'"{name}" TEXT{required} CONSTRAINT ck_{table}_{name}_length '
        f'CHECK (length("{name}") BETWEEN 1 AND 255)'
        for name in names.split()
    )


def _checks(table: str, **expressions: str) -> str:
    return ",\n".join(
        f"CONSTRAINT ck_{table}_{name} CHECK ({expression})"
        for name, expression in expressions.items()
    )


def _foreign_key(table: str, column: str, parent: str) -> str:
    return (
        f"CONSTRAINT fk_{table}_{column}_{parent} FOREIGN KEY ({column}) "
        f"REFERENCES {parent} (id) ON UPDATE RESTRICT ON DELETE RESTRICT"
    )


def upgrade() -> None:
    """Create market input tables in dependency order."""
    sqlite = op.get_bind().dialect.name == "sqlite"

    def physical(sqlite_type: str, postgres_type: str) -> str:
        return sqlite_type if sqlite else postgres_type

    id_type = physical("TEXT", "UUID")
    count = physical("INTEGER", "BIGINT")
    flag = physical("INTEGER", "BOOLEAN")
    instant = physical("INTEGER", "TIMESTAMP(6) WITH TIME ZONE")
    date = physical("TEXT", "DATE")
    decimal = physical("TEXT", "NUMERIC(30,12)")
    obj = physical("TEXT", "JSONB")

    def digest(name: str) -> str:
        glob = f"{name} NOT GLOB '*[^0-9a-f]*' AND instr({name}, char(0)) = 0"
        pattern = physical(glob, f"""{name} COLLATE "C" ~ '^[0-9a-f]+$'""")
        return f"length({name}) = 64 AND {pattern}"

    def versioned_object(name: str) -> str:
        return physical(
            f"CASE WHEN json_valid({name}) THEN "
            f"json_type({name}) = 'object' AND coalesce("
            f"json_type({name}, '$.version') = 'integer' "
            f"AND json_extract({name}, '$.version') >= 1, 0) ELSE 0 END",
            f"jsonb_typeof({name}) = 'object' AND coalesce("
            f"jsonb_typeof({name} -> 'version') = 'number' "
            f"""AND ({name} ->> 'version') COLLATE "C" ~ '^[1-9][0-9]*$', FALSE)""",
        )

    def sqlite_integers(table: str, required: str = "", optional: str = "") -> str:
        if not sqlite:
            return ""
        expressions = {
            **{f"{name}_integer": f"typeof({name}) = 'integer'" for name in required.split()},
            **{
                f"{name}_integer": f"{name} IS NULL OR typeof({name}) = 'integer'"
                for name in optional.split()
            },
        }
        return _checks(table, **expressions) + ","

    receipt = "data_imports"
    counts = "original valid rejected duplicates inserted updated unchanged"
    receipt_integers = sqlite_integers(
        receipt, f"generation imported_at {counts}", "available_at first_end last_end"
    )
    receipt_checks = _checks(
        receipt,
        generation_min="generation >= 1",
        status_enum="status IN ('ACCEPTED', 'WITH_ISSUES', 'REJECTED')",
        original_balance="original = valid + rejected + duplicates",
        valid_balance="valid = inserted + updated + unchanged",
        end_presence="(first_end IS NULL) = (last_end IS NULL)",
        valid_end_presence="(valid = 0) = (first_end IS NULL)",
        end_order="first_end IS NULL OR first_end <= last_end",
        rejected_empty="status <> 'REJECTED' OR valid = 0",
        **{f"{name}_min": f"{name} >= 0" for name in counts.split()},
        **{
            f"{name}_object": versioned_object(name)
            for name in ("authority", "evidence", "row_map")
        },
    )
    op.execute(f"""
        CREATE TABLE data_imports (
            id {id_type} NOT NULL CONSTRAINT pk_data_imports PRIMARY KEY,
            series_id {id_type} NOT NULL,
            generation {count} NOT NULL,
            request_digest TEXT NOT NULL, checksum TEXT NOT NULL,
            source_name TEXT NOT NULL,
            {_labels(receipt, "parser_version")},
            authority {obj} NOT NULL, evidence {obj} NOT NULL,
            imported_at {instant} NOT NULL, available_at {instant},
            {", ".join(f"{name} {count} NOT NULL" for name in counts.split())},
            first_end {instant}, last_end {instant}, row_map {obj} NOT NULL,
            {_labels(receipt, "status")},
            CONSTRAINT uq_data_imports_series_id_request_digest UNIQUE (series_id, request_digest),
            CONSTRAINT uq_data_imports_series_id_generation UNIQUE (series_id, generation),
            {_foreign_key(receipt, "series_id", "series")},
            CONSTRAINT ck_data_imports_request_digest_digest CHECK ({digest("request_digest")}),
            CONSTRAINT ck_data_imports_checksum_digest CHECK ({digest("checksum")}),
            CONSTRAINT ck_data_imports_source_name_length
                CHECK (length(source_name) BETWEEN 1 AND 2048),
            {receipt_integers}
            {receipt_checks}
        )
    """)
    op.create_index(
        "ix_data_imports_series_id_available_at_generation",
        receipt,
        [
            "series_id",
            "available_at",
            "generation",
        ],
    )
    op.create_index("ix_data_imports_series_id_checksum", receipt, ["series_id", "checksum"])

    issue = "data_quality_issues"
    op.execute(f"""
        CREATE TABLE data_quality_issues (
            id {id_type} NOT NULL CONSTRAINT pk_data_quality_issues PRIMARY KEY,
            import_id {id_type} NOT NULL,
            {_labels(issue, "location field rule severity disposition")},
            detail TEXT NOT NULL,
            CONSTRAINT uq_data_quality_issues_import_id_location_field_rule
                UNIQUE (import_id, location, field, rule),
            {_foreign_key(issue, "import_id", receipt)},
            CONSTRAINT ck_data_quality_issues_detail_length
                CHECK (length(detail) BETWEEN 1 AND 2048),
            CONSTRAINT ck_data_quality_issues_severity_enum
                CHECK (severity IN ('INFO', 'WARNING', 'ERROR')),
            CONSTRAINT ck_data_quality_issues_disposition_enum
                CHECK (disposition IN ('ACCEPT', 'SKIP', 'REJECT', 'QUARANTINE'))
        )
    """)

    bar = "market_data"
    op.execute(f"""
        CREATE TABLE market_data (
            id {id_type} NOT NULL CONSTRAINT pk_market_data PRIMARY KEY,
            series_id {id_type} NOT NULL,
            {_labels(bar, "timeframe")},
            timestamp {instant} NOT NULL, session_date {date} NOT NULL,
            session_start {instant} NOT NULL,
            CONSTRAINT uq_market_data_series_id_timeframe_timestamp
                UNIQUE (series_id, timeframe, timestamp),
            CONSTRAINT uq_market_data_series_id_timeframe_session_date
                UNIQUE (series_id, timeframe, session_date),
            {_foreign_key(bar, "series_id", "series")},
            {sqlite_integers(bar, "timestamp session_start")}
            CONSTRAINT ck_market_data_timeframe_enum CHECK (timeframe = '1D'),
            CONSTRAINT ck_market_data_session_order CHECK (session_start < timestamp)
        )
    """)

    revisions = "market_data_revisions"
    false, true = physical("0", "FALSE"), physical("1", "TRUE")
    prices = ("open", "high", "low", "close")
    priced = " AND ".join(f"{name} IS NOT NULL" for name in prices)
    empty = " AND ".join(f"{name} IS NULL" for name in (*prices, "volume"))
    sqlite_flags = (
        _checks(revisions, is_final_flag="is_final IN (0, 1)", withdrawn_flag="withdrawn IN (0, 1)")
        + ","
        if sqlite
        else ""
    )
    op.execute(f"""
        CREATE TABLE market_data_revisions (
            id {id_type} NOT NULL CONSTRAINT pk_market_data_revisions PRIMARY KEY,
            bar_id {id_type} NOT NULL, revision_no {count} NOT NULL,
            previous_id {id_type}, import_id {id_type} NOT NULL, row_number {count},
            open {decimal}, high {decimal}, low {decimal}, close {decimal}, volume {decimal},
            is_final {flag} NOT NULL, withdrawn {flag} NOT NULL,
            {_labels(revisions, "validation evidence_kind")},
            {_labels(revisions, "vintage", nullable=True)},
            published_at {instant}, content_hash TEXT NOT NULL,
            CONSTRAINT uq_market_data_revisions_bar_id_revision_no UNIQUE (bar_id, revision_no),
            CONSTRAINT uq_market_data_revisions_bar_id_import_id UNIQUE (bar_id, import_id),
            {_foreign_key(revisions, "bar_id", bar)},
            {_foreign_key(revisions, "previous_id", revisions)},
            {_foreign_key(revisions, "import_id", receipt)},
            {sqlite_integers(revisions, "revision_no", "row_number published_at")}
            {sqlite_flags}
            CONSTRAINT ck_market_data_revisions_content_hash_digest
                CHECK ({digest("content_hash")}),
            CONSTRAINT ck_market_data_revisions_revision_no_min CHECK (revision_no >= 1),
            CONSTRAINT ck_market_data_revisions_predecessor_presence
                CHECK ((revision_no = 1) = (previous_id IS NULL)),
            CONSTRAINT ck_market_data_revisions_row_number_min
                CHECK (row_number IS NULL OR row_number >= 1),
            CONSTRAINT ck_market_data_revisions_state CHECK (
                (withdrawn = {false} AND validation = 'ACCEPTED' AND {priced} AND (
                    (is_final = {false} AND evidence_kind = 'PARTIAL')
                    OR (is_final = {true} AND evidence_kind IN ('EXPORT', 'LATER_ROW', 'PROVIDER'))
                ))
                OR (is_final = {false} AND withdrawn = {true} AND validation = 'WITHDRAWN'
                    AND evidence_kind = 'WITHDRAWAL' AND {empty} AND previous_id IS NOT NULL)
            ),
            CONSTRAINT ck_market_data_revisions_later_row_source
                CHECK (row_number IS NOT NULL OR evidence_kind <> 'LATER_ROW')
        )
    """)
    op.create_index("ix_market_data_revisions_previous_id", revisions, ["previous_id"])
    op.create_index("ix_market_data_revisions_import_id", revisions, ["import_id"])
    _create_seal_triggers(sqlite)


def downgrade() -> None:
    """Drop market input indexes and tables in reverse dependency order."""
    sqlite = op.get_bind().dialect.name == "sqlite"
    for table in _SEALED_TABLES:
        for event in ("update", "delete") if sqlite else ("update", "delete", "truncate"):
            name = f"tr_{table}_no_{event}"
            op.execute(f"DROP TRIGGER {name}" if sqlite else f"DROP TRIGGER {name} ON {table}")
    op.drop_index("ix_market_data_revisions_import_id", table_name="market_data_revisions")
    op.drop_index("ix_market_data_revisions_previous_id", table_name="market_data_revisions")
    if sqlite:
        # DROP TABLE implicitly deletes rows, including SQLite's self-referenced predecessors.
        op.execute("PRAGMA defer_foreign_keys = ON")
    op.drop_table("market_data_revisions")
    op.drop_table("market_data")
    op.drop_table("data_quality_issues")
    op.drop_index("ix_data_imports_series_id_checksum", table_name="data_imports")
    op.drop_index("ix_data_imports_series_id_available_at_generation", table_name="data_imports")
    op.drop_table("data_imports")
    if not sqlite:
        op.execute("DROP FUNCTION fn_data_imports_marker_only()")
        op.execute("DROP FUNCTION fn_reject_sealed_change()")
