# Relational model and historical visibility

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

Logical V1 schema for [continuous analysis](ARCHITECTURE.md). No DDL or migrations exist. [Future domains](EXTENSIBILITY.md) are outside this schema.

## Phase 1 storage boundary

The owner approved **seven physical application tables** in the [D05/D06 amendment](DECISIONS.md). P01-T01 introduces `instruments`, `session_profiles` and `series`. P01-T02 adds `data_imports`, `data_quality_issues`, `market_data` and `market_data_revisions`. P01-T03 computes weekly and monthly periods on read. P01-T04 reuses the same schema. R5 verified C3 at design level. TC-006a must compare each migration to this specification.

The remaining entities describe later V1 capabilities. Proposed allocation is analytical persistence, manifests and `reports` in P03, backtest storage in P04, `work_items` and `audit_events` in P05, `ai_reports` in P07 and scheduling/delivery in P08. Inline runs use a unique request key. Add foreign keys to later entities when introduced. See [Security](SECURITY.md) for the Phase 1 private rights log.

## Time, revisions and identity

- Event time is session_start/end (canonical timestamp = end), or the extreme/outcome bar. Publication time is vendor supplied and nullable. Imported_at is actual receipt. Recorded_at is durable visibility, sequenced by committed batch generation. Availability in strict local mode is no earlier than max(session end for final bars, publication if known, durable receipt). Capture visibility conservatively with a committed watermark. Stage rows first, record a single generation visibility instant after successful staging and require publication of that generation before readers can select it. Preserve the observed watermark on every actual decision. Never backdate receipt.
- For cutoff T pin the highest visible generation and select the newest authoritative revision **per logical bar** with availability ≤ T, then require final, accepted and end ≤ T. A withdrawal or new partial revision cannot resurrect an older final. For generated aggregates use the exact eligible children and profile, availability no earlier than their maximum and period close. Replay may derive them on demand. Distinguish source knowledge from computation time.
- Reconstruction uses one explicitly pinned input vintage and assumed bar availability. Later corrections require another vintage. Record actual receipt, modeled time and mode on all derived results. A strict historical run is isolated from live writes. Historical *stored* state requires decision publication ≤ T as well. A replay computed today has simulated decision time T and real created_at today.
- Canonical hash = SHA-256 of UTF-8 sorted-key canonical JSON, normalized decimal strings, fixed UTC microseconds, explicit nulls and ordered arrays. Hash semantic inputs, never secrets or random IDs. Preserve revision references and seed/state origin. Equivalent output tests compare semantic fields excluding runtime metadata. Snapshot integrity hashes include frozen references and payload.

## ER diagram

Core ownership paths shown. The tables below also define auxiliary and cross-reference keys.

```mermaid
erDiagram
    instruments ||--o{ series : identifies
    series ||--o{ market_data : contains
    market_data ||--|{ market_data_revisions : versions
    data_imports ||--o{ data_quality_issues : flags
    data_imports ||--o{ market_data_revisions : supplies
    market_data_revisions ||--o{ manifest_items : pins
    manifests ||--o{ manifest_items : orders
    manifests ||--o{ analysis_runs : grounds
    analysis_runs ||--o{ analysis_snapshots : issues
    analysis_snapshots ||--o{ analysis_comparisons : compares
    analysis_snapshots ||--o{ indicator_values : includes
    swing_points ||--o{ market_structure_events : explains
    swing_points |o--o{ fibonacci_setups : anchors
    fibonacci_setups ||--|{ fibonacci_levels : projects
    analysis_snapshots ||--o{ support_resistance_zones : locates
    analysis_snapshots ||--o{ scenarios : conditions
    scenarios ||--o{ price_targets : orders
    price_targets ||--o{ target_events : records
    analysis_snapshots ||--o{ reports : grounds
    reports ||--o| ai_reports : explains
    backtest_runs ||--o{ analysis_runs : replays
    backtest_runs ||--o{ backtest_results : summarizes
    scheduled_jobs |o--o{ work_items : schedules
    work_items ||--o{ notification_events : dispatches
```

## Table conventions

Every row has opaque UUID `id` primary key unless a composite PK is stated. Names ending in `_id` reference the named parent, with aliases clarified below. U(...) is a unique constraint. “?” denotes nullable. All other keys required. Encode absent dimensions of unique keys with explicit scope tokens or nonnullable digests. Enforce cross-series/branch consistency using composite FKs where possible and transactional checks on every adapter. Use UTC aware instants (normalized integer microseconds in SQLite), ISO dates, exact decimal text in SQLite and matching NUMERIC bounds in PostgreSQL, float64 for statistics, typed enums/checks, foreign keys enabled. Never sort decimal text numerically in SQL. Bound analytic precision by input scale and ratio limits. Use normalized identities for joins and versioned JSON for heterogeneous parameters, evidence summaries, predicates and frozen read models.

### Phase 1 glossary

| Term | Meaning |
|---|---|
| Instrument | Economic identity independent of a ticker spelling or feed |
| Session profile | Versioned expected sessions and evidence rules for one source convention |
| Series | One instrument, provider, basis, units, adjustment and session profile. A definition change creates a new series |
| Generation | Monotone committed receipt number within a series. A query watermark pins the last visible number |
| Revision | Immutable state change to one logical daily bar with a predecessor and triggering receipt |
| Vintage | Source edition or explicitly frozen reconstruction input set. Distinct from the local receipt sequence |
| Continuity segment | Maximal ordered run of eligible scheduled bars without an unexplained absence or withdrawal. Scheduled closures preserve continuity |
| Manifest | Reproducible selection description and digest at a cutoff. P01 returns evidence. P03 persists analysis manifests |
| Finality | Completion under the pinned profile. Knowledge time separately determines when a final revision can be used |

### C3 · Phase 1 columns

Use this specification for schema reflection in TC-006. Each row defines one column. A suffix `?` means nullable. All other columns are NOT NULL. PK and U1/U2 identify the primary key and distinct unique constraints **within a table**, in listed column order. FK references the target table's `id`. All foreign keys restrict update and delete. Index FK columns unless covered by the leading column of another index. Additional indexes are listed below.

| Type | SQLite | PostgreSQL | Domain |
|---|---|---|---|
| ID | TEXT | UUID | Canonical lowercase hyphenated UUID on the wire |
| Label / Text | TEXT | TEXT | Nonempty UTF-8, at most 255 / 2,048 characters |
| Digest | TEXT | TEXT | 64 lowercase hexadecimal SHA-256 characters |
| Count | INTEGER | BIGINT | Nonnegative signed 64-bit integer |
| Flag | INTEGER | BOOLEAN | SQLite 0 or 1 |
| Instant | INTEGER | TIMESTAMPTZ(6) | UTC year 1 through 9999. Integer microseconds since Unix epoch in SQLite |
| Date | TEXT | DATE | ISO session label, year 1 through 9999 |
| Decimal | TEXT | NUMERIC(30,12) | Finite normalized base-10 string. Reject excess scale or magnitude before persistence |
| Object | TEXT | JSONB | Validated schema-versioned JSON object, canonicalized before hashing |

Set values explicitly. Test domains through the shared validators and portable database constraints. SQLite decimal ordering and OHLC validation require exact application comparisons before each write. A numeric cast to floating point is unsafe. Store versioned evidence only where permitted. Keep secrets and agreement text outside all payloads.

#### instruments

| Column | Type | Key | Meaning |
|---|---|---|---|
| id | ID | PK | Permanent instrument identity |
| public_key | Label | U1 | URL-safe uppercase registry key |
| symbol | Label | – | Display symbol |
| asset_class | Label | – | Asset classification |
| venue | Label | – | Market identifier, including OTC where applicable |
| base | Label | – | Base asset |
| quote | Label | – | Quote currency |
| price_unit | Label | – | Denominator and quantity convention |
| tick_size | Decimal? | – | Positive tick when documented |
| display_scale | Count | – | Display decimals, 0–12 |
| enabled | Flag | – | Operator availability switch, initially false |

#### session_profiles

| Column | Type | Key | Meaning |
|---|---|---|---|
| id | ID | PK | Immutable profile identity |
| name | Label | U1 | Calendar family |
| version | Label | U1 | Immutable edition |
| zone | Label | – | IANA market timezone |
| tzdata_version | Label | – | Pinned timezone rules |
| rules | Object | – | Daily bounds, period grouping, calendar coverage, exceptions and trusted finality evidence |
| grace_seconds | Count | – | Minimum delay after session close |
| verification | Label | – | VERIFIED, ASSUMED or SYNTHETIC |
| available_at | Instant | – | First local use permitted |
| profile_hash | Digest | – | Hash of versioned semantic fields |

**Profile identity and rules (N9).** `profile_hash` hashes the canonical envelope with `kind` set to `session-profile` and `version` set to 1. Its semantic fields are `name`, `profile_version` (the edition label), `zone`, `tzdata_version`, `rules`, `grace_seconds` and `verification`. The hash excludes `id` because it is an opaque row identifier and `available_at` because it records when this installation knew about the profile. Rules schema version 1 uses `version`, `weekdays`, `open`, `close`, `close_day_offset`, `coverage` (`start`, `end`), `exceptions` (date keys with `closed`, or overrides using `open`, `close`, `close_day_offset`, `open_utc_offset`, `close_utc_offset`), `week_start` and `finality` (`trusted_evidence`, `refresh_guarantee`).

#### series

| Column | Type | Key | Meaning |
|---|---|---|---|
| id | ID | PK | Single immutable input definition |
| instrument_id | ID | U1 FK instruments | Economic identity |
| profile_id | ID | FK session_profiles | Session and finality policy |
| provider | Label | – | Originating source, independent of transport |
| provider_symbol | Label | – | Provider's instrument identifier |
| quote_basis | Label | – | Bid, ask, midpoint, indicative or declared alternative |
| adjustment | Label | – | Raw or named adjustment basis |
| price_unit | Label | – | Must agree with instrument |
| volume_unit | Label? | – | Unknown or unavailable volume unit is null |
| capabilities | Object | – | Version, supported intervals, volume reliability, source scope and evidence mode |
| rights_profile | Label | – | Reference to private grants, resolved on every use |
| definition_hash | Digest | U1 | Immutable semantic profile digest |
| generation | Count | – | Last committed batch number, initially 0 |

**Series identity (N9).** `definition_hash` is the canonical hash of an object with `kind` set to `series-definition` and `version` set to 1. The nine semantic fields are `instrument_public_key`, `profile_hash`, `provider`, `provider_symbol`, `quote_basis`, `adjustment`, `price_unit`, `volume_unit` (explicit null when unknown), and `capabilities`. Exclude `id`, `instrument_id`, and `profile_id` because they are opaque row identifiers. Exclude `generation` and `enabled` because they are mutable state. Exclude `rights_profile` because it references private grants resolved on every use.

#### data_imports

| Column | Type | Key | Meaning |
|---|---|---|---|
| id | ID | PK | Receipt identity |
| series_id | ID | U1 U2 FK series | Input scope |
| generation | Count | U2 | Positive committed sequence in series |
| request_digest | Digest | U1 | Semantic import identity including evidence |
| checksum | Digest | – | SHA-256 of source bytes or canonical mock/API batch |
| source_name | Text | – | Sanitized basename, operation or adapter alias |
| parser_version | Label | – | Versioned parser and mapping |
| authority | Object | – | Operation, authority alias, grant version and correction reason code |
| evidence | Object | – | Versioned capture/confirmation, authority reference and source-vintage metadata. Holds source change percentages by line where the CSV profile keeps them |
| imported_at | Instant | – | Actual receipt instant that judged session state and finality, including for reconstruction |
| available_at | Instant? | – | First confirmed durable observation of committed batch, null while unobserved |
| original | Count | – | Input records excluding header |
| valid | Count | – | Accepted unique source records |
| rejected | Count | – | Rejected and quarantined rows |
| duplicates | Count | – | Redundant identical records |
| inserted | Count | – | First accepted revisions |
| updated | Count | – | Changed revisions including withdrawals |
| unchanged | Count | – | Matches to current revision |
| first_end | Instant? | – | Earliest accepted bar end, null when valid is zero |
| last_end | Instant? | – | Latest accepted bar end, null when valid is zero |
| row_map | Object | – | Versioned row → disposition, evidence and revision reference map |
| status | Label | – | ACCEPTED, WITH_ISSUES or REJECTED |

**Whole-file rejection (N9).** An input that passes the rights check and has a computable request identity but fails as a whole, for example because of an invalid header or encoding, commits one receipt with `status = REJECTED`, `valid = inserted = updated = unchanged = 0`, null `first_end` and `last_end`, and at least one issue at location `FILE`. The receipt uses one generation because `generation` is required and unique within the series. It publishes zero market facts and leaves revision history unchanged. A rights denial, a file over the byte limit or an unreadable upload prevents receipt creation and uses no generation. The private rights log records rights denials.

#### data_quality_issues

| Column | Type | Key | Meaning |
|---|---|---|---|
| id | ID | PK | Issue identity |
| import_id | ID | U1 FK data_imports | Owning receipt |
| location | Label | U1 | FILE, row number or missing session key |
| field | Label | U1 | Column or ROW for a record-level issue |
| rule | Label | U1 | Stable validation code |
| severity | Label | – | INFO, WARNING or ERROR |
| disposition | Label | – | ACCEPT, SKIP, REJECT or QUARANTINE |
| detail | Text | – | Safe diagnostic excluding raw field values |

#### market_data

| Column | Type | Key | Meaning |
|---|---|---|---|
| id | ID | PK | Stable bar identity |
| series_id | ID | U1 U2 FK series | Single input definition |
| timeframe | Label | U1 U2 | 1D only in Phase 1 |
| timestamp | Instant | U1 | Scheduled end of bar |
| session_date | Date | U2 | Provider business label |
| session_start | Instant | – | First scheduled open, strictly before end |

#### market_data_revisions

| Column | Type | Key | Meaning |
|---|---|---|---|
| id | ID | PK | Immutable bar version |
| bar_id | ID | U1 U2 FK market_data | Logical bar |
| revision_no | Count | U1 | Positive sequence within bar, canonical data_revision |
| previous_id | ID? | FK market_data_revisions | Immediate predecessor, null only for revision 1 |
| import_id | ID | U2 FK data_imports | Batch that triggered this daily revision |
| row_number | Count? | – | Original source record locator, null only for an explicit administrative action |
| open | Decimal? | – | First price |
| high | Decimal? | – | Highest price |
| low | Decimal? | – | Lowest price |
| close | Decimal? | – | Last price |
| volume | Decimal? | – | Nonnegative source quantity or null |
| is_final | Flag | – | Eligible completion state, subject to knowledge cutoff |
| withdrawn | Flag | – | Tombstone, always nonfinal |
| validation | Label | – | ACCEPTED or WITHDRAWN |
| evidence_kind | Label | – | PARTIAL, EXPORT, LATER_ROW, PROVIDER or WITHDRAWAL |
| vintage | Label? | – | External vintage when supplied |
| published_at | Instant? | – | External publication instant when supplied |
| content_hash | Digest | – | Normalized OHLCV, finality, withdrawal and validation state |

**Revision states (N9).** An accepted partial is nonfinal and unwithdrawn, with `ACCEPTED` validation, `PARTIAL` evidence, and all four prices present. An accepted final is final and unwithdrawn, with `ACCEPTED` validation, `EXPORT`, `LATER_ROW` or `PROVIDER` evidence, and all four prices present. Volume is optional for both. A withdrawal is nonfinal and withdrawn, with `WITHDRAWN` validation, `WITHDRAWAL` evidence, null OHLCV and a required predecessor. Administrative corrections use the finality evidence they carry. Use `PARTIAL` when reopening a bar or without finality evidence, `EXPORT` for a trusted capture attestation and `PROVIDER` for an explicit provider flag. `LATER_ROW` requires a source row, so a correction with null `row_number` cannot use it. The receipt's `authority` object identifies the correction.

**Sealed rows (Phase 1).** Triggers reject every UPDATE and DELETE on `data_quality_issues`, `market_data` and `market_data_revisions`. They reject every DELETE on `data_imports` and allow one update per receipt to set its `available_at` visibility marker from NULL to a value, with all other columns equal under null-safe comparison. PostgreSQL also rejects TRUNCATE on all four tables. The triggers leave inserts unrestricted.

### Publication and integrity checks

1. Require current grants and the validated profile before accepting inputs. Source approval is independent of synthetic fixture approval. Profile and series definitions are immutable. Exclude mutable enabled/generation state from identity hashes. Recheck current permissions even for historical reads and exact retries.
2. Serialize writes per series with a SQLite write transaction or PostgreSQL series row lock. Validate the preview generation and request identity. For a distinct request insert exactly one receipt, any issues, logical keys and accepted revisions. Advance generation in that transaction. Reject a stale preview. Exact retries reuse the receipt. A distinct all-unchanged batch may create a receipt without changing revisions. A fatal parse, denied operation or aborted transaction publishes no market facts.
3. For a parsed batch assert original = valid + rejected + duplicates and valid = inserted + updated + unchanged. Accept only same-series bar/receipt pairs. A batch changes a given bar at most once. Require contiguous predecessor links, row references and valid receipt mappings. The source row map preserves original line numbers for accepted, rejected and duplicate rows. For a file with header, the first record is line 2. Keep optional source change percentages only in permitted private receipt evidence: `evidence.change_percent` holds `unit` `percentage_points` and `[line, value]` pairs for each parsed source line, with the sign kept and null for a blank cell. The key is absent when the CSV profile does not keep the column or the file supplies no value.
4. Accepted prices satisfy 0 < low ≤ min(open,close) ≤ max(open,close) ≤ high for V1. Unknown volume is NULL. On withdrawal require prior revision, reason, authority, WITHDRAWN validation, WITHDRAWAL evidence, withdrawn=true, is_final=false and all OHLCV NULL. Otherwise require four prices, ACCEPTED validation and withdrawn=false. A change to finality alone creates a revision. Later-row finality holds only while a row accepted in the same batch, under the same series lock, witnesses the bar. Without one the bar is stored partial. A new source edition with identical semantic state adds receipt evidence only.
5. Use first durable observation for strict replay. After the batch transaction commits, the single writer reads it back and records a monotone UTC `data_imports.available_at` once. This is a visibility marker. During the gap, withhold all unmarked batches from queries. Recover the earliest unmarked receipt before another import or retry. If the clock regresses, pause publication. The stored receipt instant is the one that judged the batch, so a marker is never earlier than the validation or the capture. Live decisions also pin the observed watermark so concurrent commits cannot change them. Failures before commit roll back all new rows. Failures after commit resume publication without reinserting revisions.
6. The canonical revision view obtains source/instrument from the series and generation, imported_at and recorded_at from its receipt (recorded_at = receipt availability marker). Strict availability is the maximum of recorded_at, profile availability, supplied publication and, for final rows, the scheduled close plus grace. Select the highest eligible revision number **before** filtering for finality or withdrawal. For ties in clock resolution retain the recorded generation watermark. Persisted revisions and issued evidence are append-only. Governed rights expiry follows the retention procedure below.

Index `data_imports(series_id,available_at,generation)` and `data_imports(series_id,checksum)`. Bar U1 supports ordered scans. Revision U1 supports predecessor selection. Explicit null example — an absent vendor vintage becomes JSON null in the canonical request body. Hash the body into the nonnullable request_digest. Two identical requests have equal keys on both databases.

Administrative corrections and withdrawals are explicit input batches. Hash their canonical records as the checksum. Count each requested bar as one input record, refer to its existing identity and require a unique authorization reference and expected predecessor. An authorized reversion to a previously seen value must carry fresh evidence. An unchanged replay cannot undo a newer revision.

For the visibility marker, serialize the recovery transaction by series as well. Update only a null marker, then expose the receipt after that transaction commits. A strict live query records the actually observed watermark. An as-of replay of a specific decision uses this recorded watermark. A timestamp-only query cannot resolve races between publication and a simultaneous read. Return the selected watermark and disclose that limitation on timestamp-only queries. Reserve RECONSTRUCTION for explicitly assumed source availability.

### Calculated weekly and monthly bars

1. Open one consistent read snapshot. Pin series, calendar and aggregation versions, mode, cutoff, vintage and watermark. Select eligible daily revisions across the entire requested period. Check each expected session, including missing edge sessions. Apply the [period rules](DATA_SOURCES.md). An incomplete preview carries missing labels/reasons. An empty period yields no candle.
2. Return period key, scheduled bounds, source, OHLCV, quality, finality, knowledge time, watermark, selection context and `aggregate_inputs` ordered by daily end. Each item is (session_date, bar_id, revision_id). Return a stable `aggregate_ref` from the hash of series, timeframe, period, profile, aggregation version, ordered child IDs, missing labels and finality. Exclude poll time and unrelated generations from that identity.
3. Use the latest eligible state per child. A withdrawn child creates a gap at the new cutoff. Include the withdrawal ID in the gap evidence. A replacement changes the child list and reference. A completed period's knowledge time is the maximum of its scheduled end, profile availability and constituent availability. The next read uses one consistent watermark. Older children can come from earlier batches. An old cutoff and watermark reproduce the prior result. No Phase 1 aggregation cache or aggregate write.
4. Later snapshot/evidence pointers to weekly or monthly bars carry the computed reference and selection context in the sealed payload. Resolve its inputs through the manifest to daily revision FKs. A computed reference is never inserted into a daily revision FK. Before P03 detail the typed references for swing, event and indicator rows.

### Later analysis inputs

| Table | Required content and keys |
|---|---|
| manifests / manifest_items | Manifest U(digest), series_id, profile hash, mode, generation, cutoff, continuity origin, selection policy/version, parameters and ordered membership hash. Optional explicit items have PK(manifest_id,ordinal), revision_id, U(manifest_id,revision_id). Include warm-up, other timeframe inputs and outcome evidence |

For reproducible local selections, pin the query version, all filters, ordering and visibility watermark. Replay the query and compare the ordered membership hash before using its output. Fail closed on a mismatch. When these inputs cannot identify the exact revision set, record explicit membership at creation. Test replay after corrections and withdrawals against a fully enumerated oracle.

Canonical OHLCV view joins series and selected revision. Dedupe against the current revision, permitting authorized A→B→A corrections. Unchanged overlaps retain first availability. Keep overlapping file row provenance in a versioned receipt payload mapping row numbers to canonical keys, revision IDs and dispositions. Denormalized references must pass a transaction-time integrity check. A different source never updates this series.

### Calculation and event state

| Table | Required content and keys |
|---|---|
| streams | series_id, mode, experiment or owner scope, methodology/config hash, generation, head_run_id? → analysis_runs. U(stream_key). Mutable pointer, never a historical fact |
| analysis_runs | stream_id, manifest_id, predecessor_run_id?, backtest_id?, work_id?, branch key, decision/as_of and publication times, methodology, engine, dependencies, config and hash, state origin, status. U(stream_id,request_key) |
| analysis_snapshots | run_id, timeframe, horizon, latest final end/price?, analysis timestamp, manifest_id, trend/components?, quality, sealed payload, schema and digest. U(run_id,timeframe,horizon). Include indicators, anchors/levels, zones, cards, targets, predicates and version refs as issued |
| run_members | PK(run_id,timeframe,horizon), snapshot_id. Allows an unchanged completed timeframe to be carried forward |
| analysis_comparisons | previous_id and current_id → snapshots, previous_run_id and current_run_id for outcome cutoff, ordered diff, reasons and version. U(run pair,snapshot pair,diff version) |
| indicator_values | snapshot_id, revision_id, indicator/field, parameter hash, value?, status. U(snapshot_id,revision_id,indicator,field,parameter_hash) |
| swing_points | origin_run_id, extreme_revision_id, type, price, extreme timestamp, detector/parameters/version, lineage. U(lineage,detector_key,extreme_revision_id,type) |
| swing_events | swing_id, run_id, revision_id, state, knowledge time, reason. U(swing_id,state). Confirmation event supplies confirmation time |
| market_structure_events | run_id, swing_id (reference), revision_id, prior_event_id?, kind, direction, level, regime, knowledge time. U(event_key) |
| fibonacci_setups | origin_run_id, slot, direction, A/B/C swing FKs (C optional), predecessor_id?, orientations, rationale, algorithm, created_at. Manual slot may instead use immutable user anchor records in a validated payload. U(slot,selection_event_key) |
| setup_events / fibonacci_levels | Event setup_id, run_id, state, reason, confirmation/effective time, U(setup_id,state). Level setup_id, kind, ratio, exact price, eligibility, U(setup_id,kind,ratio) |
| snapshot_swings / snapshot_setups | PK(snapshot_id,swing_id) or PK(snapshot_id,setup_id), state event FK as issued, role/slot. Enforce one active per snapshot slot |
| support_resistance_zones | snapshot_id, ordinal, bounds, center, classification, distances, reactions, strength. U(snapshot_id,ordinal) |
| zone_members | zone_id, family, evidence key, exactly one level_id, swing_id, indicator_id or revision_id, derived formula/inputs where needed. U(zone_id,evidence_key) |
| scenarios | snapshot_id, kind, H sessions, structure, evidence, confidence, predicates and references to support/resistance zone IDs where available. U(snapshot_id,kind,H) |
| scenario_events | scenario_id, run_id, revision_id, kind, decision time, reason, evaluation branch. U(event_key) |
| price_targets | scenario_id, ordinal, price, level_id? or zone_id? or explicit projection with bound references via scenario. U(scenario_id,ordinal). Exactly one derivation |
| target_events | target_id, run_id, scenario_event_id?, revision_id, status, decision time, evaluation branch, gap/reason. U(event_key) |

Event keys hash stream/branch, subject, transition, evidence revision and rule. Confirmed/terminal transitions are validated under the stream lock. Enforce references via FK plus scope checks. Freeze child rows in the same transaction as a snapshot. AI report references are a reverse lookup through reports so later generation cannot mutate the snapshot.

### Experiments and operations

| Table | Required content and keys |
|---|---|
| backtest_runs | work_id?, series_id, request_key, vintage manifest_id, experiment digest, cohort mode, folds, baselines, config, versions, seed, bounds and status. U(series_id,request_key), U(work_id) when present |
| backtest_results | backtest_id, cohort, metric, numerator/denominator, value?, bounds?, censored counts and evidence query. U(backtest_id,cohort,metric) |
| reports | snapshot_id, run_id for bundle, comparison_id?, backtest_id?, language, kind, evidence hash, template/version, stored content/format digests and created_at. U(render_key) |
| ai_reports | U(report_id), provider/model, prompt/schema versions, context hash, validated claims, validation status/fallback reason and usage |
| scheduled_jobs | U(schedule_key), scope, timezone, cadence, finality dependency, enabled, next_at |
| work_items | schedule_id?, principal, kind, U(scope,idempotency_key), request digest, status, result reference, attempts, due_at, lease token/expiry, sanitized error. Includes transactional outbox |
| notification_events | work_id, source event key, recipient alias, channel, rule version, state, cooldown, delivery reference?. U(channel,recipient,event_key) |
| delivery_attempts | notification_id, attempt, timestamps, outcome, safe code. U(notification_id,attempt) |
| audit_events | actor alias, action, scope, resource, outcome, correlation key and time. Append only |

## Indexes, lifetime and migration

Index FKs, revisions (bar_id,revision_no) joined to receipt visibility, runs (stream,decision time), snapshots (timeframe,horizon,run), events (subject,knowledge time), work (status,due_at), imports (series,checksum), delivery (recipient,time). Join instrument→series→timeframe/end for range scans. Test plans on realistic replay volumes. Share immutable manifest prefixes or checkpoints if measured storage requires it. Never truncate a seed to save space.

Retain accepted lineage, snapshots and referenced artifacts for project lifetime where licensed. Restrict parent deletion. Rights expiry blocks reads and triggers governed purge across backups and derived outputs, with permitted tombstones marking unreplayable results. Proposed ephemeral upload TTL 24 h, sanitized operational logs 30 d, security audit 1 year. Do not purge idempotency keys while events can replay. Use Alembic expand/backfill/verify/contract with backups, dual-engine constraints, rollback or tested restore and archived readers. Deny update/delete of sealed facts with restricted roles and triggers. Test direct SQL attempts as well as service calls.
