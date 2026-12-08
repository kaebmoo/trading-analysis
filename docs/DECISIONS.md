# Architecture decisions and open approvals

V1 design · C2 owner record and proposals · [Documentation index](INDEX.md)

Review log for [architecture](ARCHITECTURE.md) and [risks](RISK_REGISTER.md). The [original brief](PHASE_0_BRIEF.md) supplements PLAN. The owner record below governs the scope of each decision.

## Decision records

The original design labels describe the submission to R1. P = proposed, H = on hold for evidence, R = reconciliation required by the brief/master. The dated C2 dispositions below take precedence. Reversibility describes the migration or verification cost.

| ID / status | Context and alternatives | Selected approach and reason | Consequence, risk and reversal |
|---|---|---|---|
| D01 R | PLAN §§5,22 uses gold-specific examples. §31 retains short IDs, brief illustrates prefixed IDs | Keep project trading-analysis, use package trading_analysis and neutral CLI. Preserve Pnn-Tnn as canonical, V1- alias only | No client migration yet. Update examples before first release, low reversal cost |
| D02 H | Owner identifies Investing.com. A download does not establish retention rights | Block use pending written permission. Synthetic tests for independent tasks. No scraping | May block §25. Licensed substitute needs approved acceptance change and new series |
| D03 P | Date-only input, no authoritative cutoff or holidays | Verified profile for strict mode. Explicit UTC weekday assumption for reconstruction only | May split valid windows or move boundaries. Version profiles, replay unchanged source on new branch |
| D04 P | Current-vintage replay vs actual local knowledge | Separate LIVE, STRICT_REPLAY and RECONSTRUCTION. Store receipt, publication, modeled time and immutable manifests | Less strict coverage, greater storage. Reversal would undermine evidence, preserve old reader |
| D05 P | Services vs one deployable package | Modular monolith, typed service ports, SQLite/PostgreSQL, durable work table and one scheduler | Bounded throughput and worker contention. Extract a worker only on measured need |
| D06 P | Latest-value updates vs normalized facts with sealed read models | Append revisions and events, seal payloads, carry snapshot references and atomically swap stream head | More joins and bytes. Verify digests, share unchanged inputs, migrate additively |
| D07 P | Vendor seeds and repainting vs explicit M1 detectors | Exact quote geometry, pinned float statistics, confirmed swings, persistent slots, configurable thresholds | Lag, different vendor outputs and sparse setups. New method version plus paired replay required |
| D08 P | PLAN §§14,16,20 provide different workflow orders | Score earlier obligations first on full post-availability bars. Arm on confirmation. Preserve ambiguous collisions | Delays reduce eligible outcomes. Use alternate policy only in isolated versioned study |
| D09 P | Strategy returns vs analytical outcomes | Frozen chronological splits, mature cohorts, bounds and paired baselines | Exclusion bias and low power. Publish counts, revise protocol before new holdout |
| D10 P | Free-form explanation vs bounded factual claims | Evidence paths and approved localized templates, model selects claims, deterministic fallback | Constrained chat expressiveness. Widen only after adversarial evaluation |
| D11 P | Unconditional retry vs duplicate prevention | Fenced scheduler, outbox, UNKNOWN sends require reconciliation | May lose alerts. Change only with proven external idempotency |
| D12 P | Raw slash symbols, public endpoints and broker vs scoped keys and bounded jobs | URL-safe registry IDs, permission checks at service boundary, database-backed polling | Key rotation and queue limits need operational ownership. Version breaking changes |
| D13 H | Twelve Data aggregate vs Alpha Vantage price data | Prioritize documented spot OHLC after cost, calendar and rights review. Keep CSV/mock independent | Credential or storage constraints can prevent live adapter. Swap by new series, never splice |
| D14 P | Implement future features now vs retain extension contracts | Use §31 gates plus brief's broader V2–V5 coverage. Defer scaffolding, API reference and user guide to owning phases | Potential schema change later. Preserve old contracts and test migrations |
| D15 P | Single local user, intermittent uploads, untested dependency pins and recovery budgets | Python 3.12 isolated compatibility trial, CI from P01, proposed budgets in operations docs | Hardware/version drift. Benchmark and amend before release |

## C2 · V1 operating profile

On 2026-12-05 the project owner selected **one user on their own machine, SQLite and occasional manual CSV uploads**. One upload may cover many sessions. An unattended daily feed is outside the assumed workload. The owner also authorized preserving the original brief and preparing a redacted R1 for independent confirmation. The profile supplies the design context for D05, D08, D12 and D15.

### Approved allocation by phase

The allocation below incorporates the dated D05/D06 amendment after R4. The original C2 decision table and independent reports record the earlier scope.

| Mechanism | Local V1 design | Trigger for more complexity |
|---|---|---|
| Identity and storage | One owner, isolated series, serialized SQLite writer, seven market-input tables and weekly/monthly calculations on read. See the [dictionary](DATA_DICTIONARY.md) | Test PostgreSQL portability from P01. Package the optional PostgreSQL deployment in P09 per PLAN §26 |
| Inputs and rights | Intermittent CSV, mock feed, immutable revisions, calendar exceptions, per-series allowed uses and destinations in private settings | Add an external adapter on D13 clearance. A multi-user grants service requires another approved operating profile |
| Analysis history | P03 snapshots and event ledger. Reconstruct ordered inputs from immutable revision history, generation, cutoff, pinned selection policy and digest. Verify exact membership on replay | Materialize manifest item lists only for selections that cannot be reproduced by the pinned query. Never discard referenced revisions |
| Work and concurrency | Inline CLI work. Introduce durable jobs for long API tasks in P05 and a single scheduler with deduplicated delivery in P08 | Use leases and fencing where jobs can be reclaimed or processes compete. Distributed queues require demonstrated need |
| Access and limits | Loopback API and dashboard, owner credentials, read-only grants for read clients, bounded jobs and scoped pagination | Shared deployments require separately reviewed identities, per-user quotas and isolation. Keep endpoint authorization and usage controls in both modes |
| Reporting and automation | Offline templates, bilingual reports and optional authorized LLM/bot. Check session freshness before scheduled publication | Automated data updates require an approved feed. Delayed batch behavior is an explicit D08 decision |

## C2 · Individual dispositions

On 2026-12-05 (Asia/Bangkok) the project owner accepted all 15 proposed dispositions in this table with their stated limits and deadlines. APPROVED applies only to the named scope, including the deferrals within D03 and D15. DEFERRED reserves the substantive decision for its named milestone. The owner confirmed these dispositions and the D05/D06 amendment at G0 after R5.

| ID | Scope or deferral accepted by the owner | Owner disposition | Approver / date |
|---|---|---|---|
| D01 | Approve neutral names and canonical task IDs | APPROVED | Project owner · 2026-12-05 |
| D02 | Approve rights hold and synthetic-only work pending clearance | APPROVED | Project owner · 2026-12-05 |
| D03 | Approve verified profiles for strict use. Defer actual calendar and reconstruction clock to real-data admission | APPROVED | Project owner · 2026-12-05 |
| D04 | Approve knowledge-time boundaries and distinct modes | APPROVED | Project owner · 2026-12-05 |
| D05 | Approve the modular monolith and phased local allocation above | APPROVED | Project owner · 2026-12-05 |
| D06 | Approve append-only history and reproducible manifests, subject to C3 column review | APPROVED | Project owner · 2026-12-05 |
| D07 | Defer method rules to the pre-P02 review. See the [subsequent M2 owner selections](#d07-owner-selections-for-m2). | DEFERRED | Project owner · 2026-12-05 |
| D08 | Defer delayed-batch and target timing to the pre-P03 review | DEFERRED | Project owner · 2026-12-05 |
| D09 | Defer evaluation protocol to the pre-P04 review | DEFERRED | Project owner · 2026-12-05 |
| D10 | Defer interpretation policy to the pre-P07 review | DEFERRED | Project owner · 2026-12-05 |
| D11 | Defer delivery policy to the pre-P08 review | DEFERRED | Project owner · 2026-12-05 |
| D12 | Defer HTTP and job contracts to the pre-P05 review. Enforce data rights from P01 | DEFERRED | Project owner · 2026-12-05 |
| D13 | Defer provider selection to P01-T04 admission. Use CSV and mock contracts | DEFERRED | Project owner · 2026-12-05 |
| D14 | Approve the brief's roadmap boundaries and separate release gates | APPROVED | Project owner · 2026-12-05 |
| D15 | Approve Python 3.12 compatibility trial and CI. Defer operating budgets to pre-P09 | APPROVED | Project owner · 2026-12-05 |

## D05/D06 amendment after R4 · 2026-12-05

**APPROVED by the project owner** for the Phase 1 storage design. The owner first selected calculation on read, then explicitly approved seven physical application tables and ordered input references in the result. This supersedes the eight-table allocation reviewed in R3/R4. `aggregate_inputs` is now a result field. The owner decision applies to this amendment only. R5 verified the affected C2 allocation and C3–C5 at design level.

For occasional uploads, computing from a consistent daily revision set avoids a second write and stale stored periods. The tradeoff is repeated reads. Pin the calendar, aggregation version, cutoff, generation and child identities. Require exact agreement on replay. If measured workloads later justify materialized periods, reopen D05/D06 with storage costs, an invalidation policy and a migration plan. Compare both designs against the same replay fixtures before switching.

## Owner decisions after R5 · 2026-12-05

**G0 approved for Phase 0 only.** The [gate ledger](PROGRESS.md) records the owner's response, R5 evidence and remaining conditions. Phase 1 still needs explicit authorization.

**D02 local rights logging amendment.** The project owner selected “ให้อ่านในเครื่องได้ บันทึกการปฏิเสธ การเขียน และการส่งออก”. The R5 draft required a durable permission event for every operation. Under the amended [policy](SECURITY.md), successful read-only local use by the owner needs no ALLOW event. Denials, writes and exports still require logging. Reads continue through log outages only with current permission and a verified local destination. Successful local reads leave no rights-log trail. D02's source hold and D12's deferral remain in force. No schema or data migration is needed. Recheck TC-011a–c at P01-T02 and each later disclosure boundary.

## Outstanding decisions

For D07–D12 and the operating budgets in D15, a pre-phase review occurs at the preceding phase's exit gate. Record the disposition there before authorizing work in the named phase. D13 has its own P01-T04 admission checkpoint. D03's real-data decisions remain tied to source admission.

| Owner and deadline | Evidence or decision needed | Impact if absent |
|---|---|---|
| Owner, before P01-T01 | Separately authorize Phase 1 scope within C6/C7 | Satisfied 2026-12-05. See the [owner's authorization](PROGRESS.md) |
| Owner/data lead before real-data admission | D02–04 written rights, source basis/unit, session/day mapping, finality, gaps, flat bar and modeled-clock policy | Actual CSV held. Strict historical availability cannot be inferred even with permission |
| Platform lead, P01 | License choice, dependency lock, SQL portability, data retention limits | No distributable package or untested pins |
| Data lead, P01 adapter admission | D13 keyed fixture, quota, entitlement, cost cap, retention and destinations | Live integration pending, CSV/mock continue |
| Quant lead and reviewer, P02–04 | D07–09 seeds, rank, gap reset, thresholds, expiry and study protocol | No validated numerical methodology or empirical claims |
| Security/owner, P05–08 | Identity scopes, key rotation, egress/recipient permissions, provider terms, language templates and delivery policy | No external or sensitive access |
| Operations/owner, P09 | Recovery/performance budgets, capacity, production deployment and license compliance | Production gate conditional on verified targets |

No preexisting approved designs were found. Record future decisions with date, approver, affected IDs, alternatives, compatibility tests and superseding ID. Retain superseded records.

## D07 owner selections for M2

On 2026-12-07 the project owner replied **“ตามที่แนะนำ”** to the eight owner questions in the pre-P02 proposal. On 2026-12-08 the main session entered the following M2 selections from commit `67a4450` in this register. The C2 table retains the original 2026-12-05 deferral. [Owner response](PHASE_2_METHOD_DECISIONS.md#owner-response--2026-12-07) · [Gate ledger](PROGRESS.md#pre-p02-d07-owner-selections)

| ID | Owner decision |
|---|---|
| O1 | Use strict restart after a missing expected session. Start a new continuity segment. A scheduled market closure preserves continuity. |
| O2 | Select Fibonacci anchor replacement option B. Add `COMPLETED` as the sixth setup lifecycle state, refining the five states in PLAN §10.4. |
| O3 | Keep the active Fibonacci grid without an age limit. |
| O4 | Without an active Fibonacci setup, use the available zone term alone for the trend component F. Keep the documented windows and accept sparse weekly and monthly setups. |
| O5 | Require same-direction structure for a STRONG trend class. ADX qualifies the reported trend. |
| O6 | Label the 2 × ATR projection when one scenario bound is missing. Set default horizons to 20, 60 and 60 eligible scheduled daily sessions for daily, weekly and monthly origins respectively. |
| O7 | Set the default minimum target distance at confirmation to 0.5 × daily ATR14. A target exactly at that minimum meets the distance criterion. |
| O8 | Require a trend class on 100% of bars where S, A and M are available. On the reference walks, the proposed daily medium-window setup-slot bounds are at most 10% of bars empty, median age at most 60 bars and 90th-percentile age at most 180 bars. These bounds remain pending independent remeasurement and approval. Weekly and monthly measurements are reported without a pass mark. |

**Review status.** M2 is proposed for independent C7 review. The eleven technical defaults in §16 and the O8 setup-slot measurements remain with the reviewer. The 28 child TC/AC cases are registered for verification. Phase 1 exit and authorization to implement Phase 2 remain separate owner decisions. [Review tasks and proposed thresholds](PHASE_2_METHOD_DECISIONS.md#16-who-decides-what-to-recompute-what-was-not-verified)

**Owner decisions after the independent C7 review · 2026-12-08.** The owner wrote “อนุมัติเกณฑ์ O8 รายวันตามที่แนะนำ ส่วน test ข้อมูลอนาคตให้รันตอนส่งแต่ละส่วนและรันครบก่อนปิด Phase 2 แก้ AC-019a กับถ้อยคำ ZigZag B2 เติมเกณฑ์ที่ยังขาด” after reading the [independent C7 review](reviews/V1_PRE_P02_C7_M2_REVIEW.md). Recorded by the author of the M2 proposal. Only the owner can confirm it.

| Item | Owner decision |
|---|---|
| O8 daily bounds | Approved as recommended by the reviewer: on the daily medium window an empty slot on at most 10% of bars, median age at most 60 bars and 90th-percentile age at most 180 bars. Weekly and monthly stay reported without a pass mark |
| P0-TEST-001 evidence timing | The reviewed prefix-equivalence and mutation design is accepted before Phase 2. The executable test runs at the delivery of each Phase 2 task and in full before Phase 2 closes |
| Corrections | AC-019a mirror input corrected to keep every close positive. ZigZag B2 wording states that with spacing 2 the swing is the most extreme spacing-eligible bar. Remaining TC-012 to TC-023 coverage added to the acceptance register |

On 2026-12-08 the owner authorized closing pre-P02 C7 and committing after a passing independent review. The [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md) verified the corrected criteria and all eleven technical defaults. Phase 1 exit and authorization of a Phase 2 scope remain separate owner decisions.

## Owner decisions at Phase 1 start · 2026-12-05 to 2026-12-06

On 2026-12-05 the project owner authorized P01-T01 to P01-T04 and their 24 children within C6, C7 and the recorded limits. The [gate ledger](PROGRESS.md) contains the verbatim authorization, subsequent owner replies and Git record. Phase 2 requires separate owner authorization after independent review of Phase 1.

**D15 runtime amendment (owner, 2026-12-05 to 2026-12-06).** D15 previously called for an isolated Python 3.12 compatibility trial as the local runtime. The development machine lacks 3.12. The owner approved the installed Homebrew CPython 3.13.9 as the pinned local runtime. Retain Python 3.12 compatibility with Ruff target `py312`, mypy `python_version = "3.12"` and package metadata `requires-python = ">=3.12,<3.14"`. P01-T01.1 exercises the local pin. P01-T01.4 provides the remote-only 3.12 leg.

Local installs and tests establish 3.13.9 behaviour. Dependencies or runtime behaviour can still differ on 3.12 despite static checks. Repeat TC-004a on a remote Python 3.12 runner, including both clean installs, direct-version comparison and offline imports. The remote 3.12 job passed at `598d1ea`. Two clean installs on the P1-R1 reviewer’s machine remain unverified (corrected 2026-12-07). Run the applicable commands locally and record their results separately. Reversal would require provisioning 3.12 locally, rebuilding the environment, revalidating the lock and repeating TC-004a and the local suite. No data migration is involved. D15 operating budgets remain due before P09.

**PostgreSQL test boundary (owner, 2026-12-06).** Use the installed PostgreSQL 16.4 binaries for a disposable project cluster if disk use permits. Keep its data directory outside the repository, bind only to `127.0.0.1:54329`, supply `TRADING_ANALYSIS_TEST_POSTGRES_URL` to the tests and delete the cluster at the end of the work. Never contact the existing PostgreSQL 16.4 service on port 5432 or any other existing server. If the variable is absent, skip with `BLOCKED: no disposable PostgreSQL instance` and record the PostgreSQL half of TC-006 as BLOCKED until fresh/upgrade, constraint and recovery results exist on the disposable cluster.

**Commit rule (owner, 2026-12-05).** “Commit ต่อ slice + เพดาน 45”. After independent review passes, the planner may make a local commit for that slice on `ai/delegate-20261205-2346`. Stage by explicit path only. Broad staging, forced staging and pushing remain prohibited.

### Phase 1 implementation decision records

Use `P1-Dnn` for each entry. Record date, context, choice, reason, affected IDs, compatibility tests and reviewer flag.

**P1-D01 · Series definition identity · 2026-12-06.** N9 part (a) requires a stable field set for `definition_hash`. Hash the canonical `series-definition` envelope at version 1 with the nine semantic fields recorded under [Series identity (N9)](DATA_DICTIONARY.md#series). The stable instrument key and profile digest let equivalent definitions hash equally across databases. Feed, basis, unit and capability changes affect identity. Opaque IDs, mutable state and the private rights reference are excluded so operational changes preserve identity and current grants can be resolved on every use. No schema migration is needed.

- Affected IDs include P01-T01.6, TC-005a and P0-DATA-003. P0-DATA-003 stays OPEN pending P01-T02.2.
- Compatibility tests are `test_tc_005a_definition_hash_envelope_and_exclusions`, `test_tc_005a_hash_changes_for_each_semantic_field` and `test_tc_005a_duplicate_registration_writes_nothing`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D02 · Session profile identity and rules · 2026-12-06.** N9 part (a) requires stable inputs for `profile_hash`. Adopt the seven semantic fields and version 1 rules schema recorded in the data dictionary. Equivalent editions hash equally across installations. Resolve timezones exclusively from the pinned `tzdata` package and check its IANA version against the stored profile. Nonexistent and ambiguous boundaries require an explicit offset from the pinned rules for that boundary. These choices make both the identity and UTC schedule reproducible across hosts. [Profile identity and rules (N9)](DATA_DICTIONARY.md#session_profiles)

- Affected IDs include P01-T01.7, TC-005b and P0-DATA-003. P0-DATA-003 stays OPEN pending P01-T02.2. N10 remains with D03 at source admission.
- Compatibility tests are `test_tc_005b_hash_envelope_and_exclusions`, `test_tc_005b_hash_changes_for_each_field`, `test_tc_005b_boundary_offsets`, `test_tc_005b_tzdata_mismatch` and `test_tc_005b_registration_and_resolution`.
- Independent reviewer to confirm at the Phase 1 gate.
- Known limitation: an exception can close or reshape a scheduled session but cannot open a session on a weekday that is not scheduled. A calendar that needs this is decided with D03 at source admission.

**P1-D03 · Exact retry and the rights log · 2026-12-06 · owner decision.** The source contract requires checking rights first and returning the prior receipt with zero new market facts on an exact retry. The security contract requires a durable ALLOW before imports. Conflict 3 in the baseline identified the ambiguity for retries. An exact retry is an import request and appends one durable ALLOW or DENY to the private rights log. ALLOW precedes return of the prior receipt. The retry adds zero market rows and creates no new receipt. This logs every write request and preserves market idempotency. The owner approved on 2026-12-06 with “ได้ ใช้แบบนี้”. No schema change. [Source contract](DATA_SOURCES.md) · [Security contract](SECURITY.md) · [Baseline](PHASE_1_BASELINE.md)

- Affected IDs are P01-T02.1, P01-T02.6, P01-T02.7, TC-011a, TC-008d and TC-007h. Compatibility tests will be named in the import slices.

**P1-D04 · Rights policy inputs and private grants file · 2026-12-06.** Use operations `query`, `receipt_read`, `preview`, `import`, `replay`, `sync`, `backup`, `report`, `api`, `llm` and `telegram`. Use destination classes `local_session`, `local_database`, `local_file` (including redirects and pipes), `backup`, `api_response`, `llm`, `telegram` and `unknown`. Stable reasons are `PERMITTED`, `GRANT_MISSING`, `GRANT_AMBIGUOUS`, `GRANT_EXPIRED`, `GRANT_REVOKED`, `OPERATION_NOT_GRANTED`, `DESTINATION_NOT_GRANTED` and `DESTINATION_UNKNOWN`.

- Evaluate only the highest grant version for the actor and rights profile. Ties at that version deny access. Expiry takes effect at the specified instant. Ignore a caller-supplied local flag and use the destination class. Require a record for every denial and every allowance except queries, receipt reads and memory-only previews in the private local session under grants that waive the access record.
- Read the version 1 JSON grants file from inside `.private/rights/` on every authorization. Default to `.private/rights/grants.json`. A missing file supplies no grants and denies all access. Expiry timestamps use UTC (`Z` or `+00:00`). Explicit identifiers and UTC rules make decisions reproducible, and reloading applies grant changes on the next request. No schema change.
- Affected IDs are P01-T02.1, TC-011a to TC-011c and NFR-RIGHTS-001. Compatibility tests include `test_tc_011a_policy_denies_invalid_grant`, `test_tc_011a_access_record_matrix`, `test_tc_011a_spoofed_local_and_redirected_reads`, `test_tc_011a_current_grant_precedence`, `test_tc_011a_expiry_boundary_and_naive_clock`, `test_tc_011a_service_records_denial_before_access`, `test_tc_011a_service_records_allow_before_access`, `test_tc_011a_file_round_trip_and_reload` and `test_tc_011a_missing_grants_file_denies`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D05 · Private rights log file · 2026-12-06.** Record required decisions outside the market transaction so a rollback leaves the audit history intact. Write compact UTF-8 JSON Lines with sorted keys and exactly nine fields. `occurred_at` uses UTC `YYYY-MM-DDTHH:MM:SS.ffffffZ`. The other fields are `correlation_id`, `actor`, `series_id` (canonical UUID), `operation`, `destination`, `grant_version` (integer or null), `outcome` and `reason`.

- Create directories below the project root with mode 0700 and the log with mode 0600. Require current-user ownership and owner-only permissions. Refuse invalid existing entries. Use directory descriptors to reject symlinks throughout the log path and accept only a regular file with one hard link.
- Hold an exclusive file lock across a single write and file fsync. Sync the containing directory and its ancestors up to the project root so the entry is durable even if another writer opened it during creation. On a write or fsync failure, try to remove only the failed append's bytes while holding the lock.
- Return `AUDIT_UNAVAILABLE` with the fixed message `rights audit log unavailable` on a failed required append. Access stays denied when the failed record is a DENY. There is no fallback log.
- Recheck current grants and time before publication, reusing the initial correlation ID. Record a new ALLOW only when the current decision requires a record and either the original decision waived it or the grant version changed.
- The existing TC-004b ignore test covers `.private/audit/rights.jsonl`. The audit sink makes no runtime Git call. The file grows in Phase 1. Rotation and retention are deferred to the audit policy before P05.
- Affected IDs are P01-T02.1, TC-011b, TC-011c, NFR-RIGHTS-001 and NFR-SEC-001. Compatibility tests include `test_tc_004b_private_paths_ignored`, `test_tc_004c_example_contains_only_documented_defaults`, `test_tc_011a_file_round_trip_and_reload`, `test_tc_011a_required_sink_failure_blocks_access`, `test_tc_011b_exact_bytes_and_private_modes`, `test_tc_011b_recheck_denial_survives_market_rollback`, `test_tc_011b_tc_011c_revoke_before_publish` and the TC-011c allow and deny cases.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D06 · Market input states and constraints · 2026-12-06.** Revision `0002` records the two remaining N9 choices. An administrative correction records the finality evidence it actually carries and is identified by the receipt's `authority` object. This preserves the reason for finality and avoids creating a second evidence vocabulary. A whole-file rejection after rights clearance and request identification commits one `REJECTED` receipt and consumes one generation. Its `FILE` issue makes the outcome inspectable, and the request digest gives exact retries a stable receipt without publishing market facts. A refusal before receipt formation uses no generation. Rights denials go to the private rights log. [Data dictionary](DATA_DICTIONARY.md)

- Receipt CHECKs cover positive generation, allowed status, nonnegative counts, both count balances, paired bounds, empty versus present bounds, chronological bounds and zero accepted rows on rejection.
- Issue CHECKs cover severity and disposition. Bar CHECKs require daily timeframe and start before end. Revision CHECKs cover positive revision and source row numbers when present, first revision versus predecessor presence, the three allowed state shapes and the source-row requirement for `LATER_ROW`.
- Domain CHECKs cover label and text lengths, digest form, positive-version receipt objects, and integer storage for SQLite counts and instants and 0/1 SQLite flags. Decimal columns are never compared in SQL for market inputs. Price order, same-series bar and receipt pairs, and contiguous predecessor links are transactional checks of the writer in slices 14 to 17. Slice 26 adds append-only triggers and constraint probes.
- Affected IDs are P01-T02.2, TC-006a, TC-006b, P0-DATA-003 and N9. Compatibility tests are `test_tc_006a_registry_migration`, `test_tc_006a_market_input_fresh`, `test_tc_006a_market_input_upgrade`, `test_tc_006a_market_input_metadata` and `test_tc_006a_market_input_downgrade`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D07 · Append-only enforcement in the database · 2026-12-06.** Unreleased revision `0002` creates the four market input tables and seals them in the same migration.

- Triggers reject UPDATE and DELETE on `data_quality_issues`, `market_data` and `market_data_revisions`. On `data_imports` they reject DELETE and allow a single UPDATE from NULL to a non-NULL `available_at` when every other column is unchanged under null-safe equality. Inserts remain unrestricted by the triggers. PostgreSQL also rejects TRUNCATE on all four tables.
- SQLite aborts the statement with `sealed row`. PostgreSQL raises `sealed row` with SQLSTATE `23001` (`restrict_violation`). Downgrade removes the triggers and PostgreSQL functions. SQLite defers foreign-key checks within that downgrade transaction so the self-referencing revision table can be dropped with rows present.
- SQLite has no database roles and the approved local profile uses one owner role. Review role separation at deployment review before P05. Governed purge after rights expiry requires an explicit, separately authorized migration or procedure.
- Affected IDs are P01-T02.2, TC-006b, TC-008b to TC-008d, P0-DATA-003 and NFR-PIT-001. Compatibility tests include `test_tc_006b_market_sealed_rows`, `test_tc_006b_market_marker_once`, `test_tc_006b_market_trigger_catalog_and_truncate`, `test_tc_006b_aborted_market_upgrade` and `test_tc_006a_market_seal_downgrade`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D08 · CSV parser boundary · 2026-12-06.** Accept bytes and an explicit versioned profile. Enforce byte and record limits before parsing values, and hash the original bytes including any UTF-8 BOM. Strict single-line CSV records preserve physical line numbers. Match trimmed headers case-sensitively and reject ambiguous aliases. Fatal file errors return no rows. Each bad record yields one rejection for its first invalid field, with a fixed safe detail.

- Sort source rows by date and physical line. Leave sign, price order, duplicates, sessions and finality to later slices. The synthetic daily profile uses month/day/year with explicit decimal and grouping separators. A real source profile requires D02/D03 admission.
- The local reader rejects traversal, final symlinks and unreadable or nonregular files. It checks the opened file size before reading, caps the read at the byte limit plus one and sanitizes the basename. Classify a UTF-16 BOM as an encoding error and other inputs containing NUL as unsupported.
- Affected IDs are P01-T02.3, TC-007a, TC-007b and NFR-SEC-001. Compatibility tests include `test_tc_007a_descending_export`, `test_tc_007a_row_issue`, `test_tc_007b_file_errors`, `test_tc_007b_row_limit` and `test_tc_007b_read_cap`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D09 · Row and session validation order · 2026-12-06.** Reject every occurrence of a conflicting session key with `CONFLICTING_KEY` before checking values. Then apply value rules in order and partition only valid occurrences into the earliest source line and identical duplicates. The TC-007h fixture preserves all conflicting lines for disposition and keeps the identical copy in the receipt count. Duplicates carry no issue.

- Apply `NONPOSITIVE_PRICE`, `NEGATIVE_VOLUME`, `HIGH_BELOW_OPEN`, `HIGH_BELOW_CLOSE`, `HIGH_BELOW_LOW`, `LOW_ABOVE_OPEN` and `LOW_ABOVE_CLOSE` in that order. Accept `ZERO_RANGE` with one warning on the kept line only when the caller's source options permit it. Otherwise quarantine each occurrence.
- Schedule rows on open sessions that have started, with `SHORTENED_SESSION` informational and accepted. Classify rows received before the completion boundary as current partial. Quarantine closed labels with `UNEXPECTED_SESSION`, uncovered or unknown labels with `UNKNOWN_SESSION` and future rows with `FUTURE_SESSION`. The latter implements the C4 rule 1 quarantine. The finality evaluator repeats that predicate for direct calls.
- Report interior gaps with `MISSING_SESSION` and break continuity there. Scheduled closures preserve continuity. Bound the trailing scan by profile coverage and classify it relative to the receipt instant. Report `LATE_SESSION` at or after the completion boundary and pending from session start until that boundary. Missing and late issues are warnings with `ACCEPT` disposition. Pending carries no issue.
- “A different source never updates that key” (TC-007d) is enforced by series scoping in the revision writer and tested there.
- Affected IDs are P01-T02.4, TC-007c, TC-007d and TC-007e. Compatibility tests include `test_tc_007c_single_cell_mutation`, `test_tc_007c_zero_range`, `test_tc_007d_duplicates`, `test_tc_007d_rejected_groups`, `test_tc_007d_receipt_fixture_partition`, `test_tc_007e_scheduled`, `test_tc_007e_quarantined`, `test_tc_007e_partial`, `test_tc_007e_continuity` and `test_tc_007e_trailing`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D10 · Finality evaluation order · 2026-12-06.** Apply the first matching rule to each scheduled row. Quarantine `FUTURE_SESSION` before `FUTURE_PUBLICATION`. An explicit provider partial flag gives `EXPLICIT_PARTIAL` and vetoes every inference. A receipt before the finality boundary gives `BEFORE_BOUNDARY`. At or after the boundary, try `PROVIDER` (`PROVIDER_FLAG`), `EXPORT` (`TRUSTED_CAPTURE`) and `LATER_ROW` (`LATER_ROW_WITNESS`) in that order. The fixed order gives the most direct evidence precedence and keeps the result deterministic. With no qualifying evidence, return `NO_TRUSTED_EVIDENCE`. Qualifying alternatives all establish the same outcome under Phase 1 inputs. The explicit partial flag is already a veto, so no separate disagreeing-alternatives case exists. [C4](DATA_SOURCES.md#c4--date-only-finality-proposal)

- Reject the whole batch for a non-UTC receipt or capture (`NON_UTC_RECEIPT`, `NON_UTC_CAPTURE`), a capture after receipt (`FUTURE_CAPTURE`), trusted capture with no instant (`CAPTURE_WITHOUT_TIME`) or a repeated line or session label (`DUPLICATE_CANDIDATE`).
- Trusted capture must fall between the boundary and receipt, inclusive. For a later-row witness choose the earliest eligible start in the same export, using the lowest source line to break equal starts. The start must fall between the boundary and receipt, inclusive, and by the capture instant if supplied. Exclude the row itself and quarantined rows. A partial later row can witness only under the trusted refresh guarantee.
- The evaluator takes a policy without inspecting profile verification. Series and profile identity keep evidence classes separate. The point-in-time daily query enforces strict cutoff eligibility so a later-row witness or fresh attestation is never usable at an earlier strict cutoff. The daily-query tests in P01-T02.8 will verify “No partial in a completed-bar query” from TC-007f and preservation of the earlier partial view in TC-008a.
- Affected IDs are P01-T02.5, TC-007f, TC-007g and TC-008a. Compatibility tests include `test_tc_007f_boundaries`, `test_tc_007f_invalid_batch_evidence`, `test_tc_007f_duplicate_candidate`, `test_tc_007g_later_row`, `test_tc_007g_later_row_rejected_upstream`, `test_tc_007g_earliest_witness_and_input_order`, `test_tc_007g_flags_and_precedence` and `test_tc_007g_policy_from_synthetic_profile`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D11 · Revision planning, content hash and request identity · 2026-12-06.** The version 1 `bar-state` envelope contains OHLCV as canonical decimal text, `is_final`, `withdrawn` and `validation` (`ACCEPTED` or `WITHDRAWN`). Volume can be null. A withdrawal has five null values. Evidence kind, vintage, source row and times are excluded, so the same state can attach new evidence to the current revision. An accepted change always appends a successor. [Data dictionary](DATA_DICTIONARY.md#publication-and-integrity-checks)

Apply the first matching rule per session, in ascending session-date order. Repeated session dates raise `ValueError`.

| Condition | Outcome | Rule |
|---|---|---|
| No current revision, withdrawal | REJECTED | `NOTHING_TO_WITHDRAW` |
| No current revision, administrative correction | REJECTED | `UNKNOWN_BAR` |
| No current revision, source row with values | INSERTED as revision 1 | |
| Existing revision, administrative action missing authority | REJECTED | `AUTHORIZATION_REQUIRED` |
| Existing revision, administrative action expecting a different or unspecified predecessor | REJECTED | `PREDECESSOR_MISMATCH` |
| Incoming content hash equals current content hash | UNCHANGED | |
| Changed state withdraws or restores a bar without authority | REJECTED | `AUTHORIZATION_REQUIRED` |
| Changed final state replaces a final without authority | REJECTED | `FINAL_VALUE_CONFLICT` |
| Partial reopens a final without authority | REJECTED | `STALE_PARTIAL` |
| Other change, including partial to partial or partial to final | UPDATED with current predecessor and next revision number | |

- Phase 1 requires explicit correction authority for changed finalized values, reopening, withdrawal and restoration. The authoritative newer vintage alternative is deferred until a provider with ordered vintages is admitted under D13. [Import contract](DATA_SOURCES.md#import-contract)
- Each administrative record counts as one input, points to an existing bar and carries a unique authorization reference, reason and expected predecessor. Its source row number is null. The version 1 `administrative-batch` checksum uses session-date-sorted records with ISO session date, `CORRECT` or `WITHDRAW`, canonical OHLCV or null, finality, evidence kind and the three authority fields.
- The version 1 `import-request` identity includes definition and profile hashes, checksum, parser version, operation, vintage, capture instant, capture trust, signer reference and authority records sorted by session date. Encode instants in UTC with microseconds and absent values as explicit nulls. Exclude receipt time, wall clock, transport retry IDs, grant version and correlation ID. This recognizes an exact retry after a grant renewal. P1-D03 still requires the current rights check and durable log entry for the retry.
- Affected IDs are P01-T02.6, TC-008a, TC-008b, TC-008c and TC-007h. Compatibility tests in `tests/unit/test_revisions.py` include `test_tc_008a_canonical_content_hash`, `test_tc_008a_request_digest_canonical_envelope`, `test_tc_008a_partial_to_final_and_retries`, `test_tc_008b_overlap_and_authorized_reversion`, `test_tc_008c_withdraw_and_restore`, `test_tc_008c_reopen_and_update_partial`, `test_tc_008c_administrative_predecessor`, `test_tc_008c_administrative_checksum_order_and_envelope` and `test_tc_008b_summarize_tc_007h`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D12 · Transactional write path · 2026-12-06.** Lock the series before reading its generation or revisions. SQLite first issues a no-op generation update to acquire the write lock. PostgreSQL uses a row-level `SELECT FOR UPDATE`. This gives planning a consistent generation and predecessor set. Recognize exact retries before checking preview staleness so an already committed request returns its original receipt.

- Every distinct request commits one receipt, its issues and revisions, and the next generation atomically. A batch whose records are all rejected during planning consumes a generation, has status `WITH_ISSUES` and publishes no revision.
- Each object has `version: 1`. `authority` contains `operation`, `actor`, `grant_version` and date-sorted `corrections` with `session_date`, `reference`, `reason_code` and `expected_predecessor`. `evidence` contains `captured_at` in UTC or null, `capture_trusted`, `signer_reference` and `vintage`. `row_map` contains `rows` with `line`, `session_date`, `disposition`, `rule`, `revision_id` and `evidence_kind`. Source lines sort numerically, followed by administrative records in session-date order.
- Set the visibility marker once in a second transaction after the batch commits. Slice 17 adds marker recovery, monotone markers, concurrency verification and unique administrative references. Slice 18 adds whole-file rejection receipts, preview and rights enforcement, including the P1-D03 retry audit.
- Affected IDs are P01-T02.6, TC-008a, TC-008b, TC-008c, TC-007d and TC-007h. Compatibility tests are `test_tc_008a_partial_final_exact_retries`, `test_tc_008b_overlap_correction_reversion`, `test_tc_008c_withdraw_reopen_restore_and_admin`, `test_tc_007d_same_label_in_distinct_series`, `test_tc_008b_mixed_tc_007h`, `test_tc_008a_stale_preview`, `test_tc_008b_atomic_rollback` and `test_tc_008b_invalid_requests_leave_no_rows`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D13 · Visibility marker, recovery and writer serialization · 2026-12-06.** Recover pending receipts under the series lock before the write transaction and again after it commits. In each recovery transaction, set each NULL `available_at` once in generation order using one clock reading. The instant may equal the last marker and must be at least as late as every pending receipt's `imported_at`. `visible_generation` is the highest generation before the first unmarked receipt, or the latest generation when all are marked. An empty visible prefix has watermark zero.

- A regressing clock rolls back publication and raises `PUBLICATION_PAUSED` (exit 4). Correct the clock and rerun the import or recovery. A failed post-commit recovery leaves the batch durable and unpublished until recovery succeeds. An exact retry returns the original receipt and its persisted marker.
- SQLite acquires a database write lock using a no-op series update and waits up to the driver's busy timeout. PostgreSQL locks the series row with `SELECT FOR UPDATE`. A wait exceeding the applicable timeout fails with a database error and rolls back that transaction. PostgreSQL's lock wait is unbounded by default.
- Administrative batches require parser version `administrative-v1` and one shared authorization reference across all bars. Store the reference in `data_imports.source_name` and in the receipt's correction evidence. An exact retry reuses the receipt. Any distinct request reusing the same reference and parser version for the series fails with `AUTHORIZATION_REUSED`. An inconsistent administrative request fails with `INVALID_ADMINISTRATIVE_REQUEST`.
- Affected IDs are P01-T02.6, TC-008d and NFR-PIT-001. Compatibility tests in `tests/integration/test_revision_recovery.py` are `test_tc_008d_two_writers_same_request`, `test_tc_008d_retry_marks_before_original_writer`, `test_tc_008d_same_series_lock`, `test_tc_008d_two_writers_distinct_series`, `test_tc_008d_crash_before_commit`, `test_tc_008d_crash_before_marker_commit`, `test_tc_008d_markers_allow_equal_instants`, `test_tc_008d_clock_regression_pauses_publication`, `test_tc_008d_watermark_stops_at_first_unmarked` and `test_tc_008d_administrative_authorization`. The existing `test_tc_008c_withdraw_reopen_restore_and_admin` exercises administrative predecessor checks.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D14 · CSV import pipeline, preview and whole-file rejection · 2026-12-06.** Check the byte limit and series first, then hash the exact bytes and parse with the versioned CSV profile. Validate rows, classify accepted rows with the pinned session profile at one receipt instant, then evaluate C4 finality under the same instant. Use the checksum as export identity. Apply corrections only to rows that reach revision planning and carry request evidence through to the writer. For the TC-007h fixture the receipt carries the four required source-line issues at locations 2, 3, 4 and 5 and two file-level `LATE_SESSION` warnings at the session dates of D5 and D6, whose rows were rejected; the planner ruled on 2026-12-06 that the criterion's four locations refer to source lines and that the session warnings stay. Independent reviewer to confirm at the Phase 1 gate.

- A fatal CSV error after the byte check produces one `REJECTED` receipt with a single FILE issue, zero counts, no accepted range or rows, and one generation. Oversized bytes, an unknown series, invalid finality evidence on parsed input and unmatched corrections fail before a new receipt. A parsed file with row-level rejections produces a `WITH_ISSUES` receipt. Each rejected or quarantined line keeps its rule in the row map. An identical duplicate has one map entry and no issue. Accepted-line warnings and session gap warnings are issues without separate row-map entries.
- The version 1 `csv-import-request` envelope wraps the P1-D11 digest and includes `allow_zero_range`. The receipt evidence records the option. Prepared batches without CSV options keep their existing identity. Exact retries reuse the committed receipt. Reserve `administrative-v1` for administrative operations.
- Preview uses the writer's shared planning logic in one read-only snapshot at the current generation. PostgreSQL uses repeatable read. Inserts and updates have no revision ID until commit. Unchanged rows retain their revision ID. A replay shows the committed receipt data at the current generation. Commit checks that generation after checking for an exact retry.
- Slice 28 adds rights enforcement around the service. Slice 20 adds the CLI. Affected IDs are P01-T02.7 and TC-007h. Compatibility tests are the `tc_007h` cases in `test_import_receipt.py` and the existing `test_revision_writer.py` and `test_revision_recovery.py` suites.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D15 · Point-in-time daily query · 2026-12-06.** Use the selection rules in the [data dictionary](DATA_DICTIONARY.md#publication-and-integrity-checks) to reproduce the knowledge available to a reader.

1. Read one snapshot for one series. Use repeatable read and read-only mode on the PostgreSQL connection. Reject an unknown series, a cutoff without a UTC offset of zero, an inverted date range or a watermark outside zero through the visible generation.
2. Use the supplied watermark when present. With only a cutoff use the greatest generation in the prefix with every receipt marked at or before the cutoff, or zero for an empty prefix. With neither use the visible generation. Omit unmarked receipts and receipts above the chosen watermark. Return that watermark and set `timestamp_only` for cutoff queries without a supplied watermark because the timestamp alone cannot resolve simultaneous publication and reads.
3. With a cutoff require strict availability at or before it. Strict availability is the latest of the receipt marker, session-profile availability, revision publication when present and scheduled session end plus grace for final revisions. Without a cutoff apply the watermark alone to knowledge eligibility.
4. Select the highest eligible revision number per bar, then omit withdrawals in both query modes and omit nonfinal revisions in completed queries. Partial-inclusive queries return a selected nonfinal bar with `is_final=False`.
5. Apply inclusive session-date bounds and return bars in ascending session-date order. Every returned bar carries the thirteen PLAN fields and revision provenance.

- The query writes nothing. Slice 28 supplies rights enforcement around the query and the CLI calls through that boundary.
- Affected IDs are P01-T02.8, TC-008e, TC-007f, TC-008a, TC-008c and NFR-PIT-001. Compatibility tests are `test_tc_008e_fields_and_pinned_watermark`, `test_tc_008e_unmarked_batch`, `test_tc_008e_tc_007f_tc_008a_partial_then_final`, `test_tc_008e_availability_boundary`, `test_tc_008e_tc_008c_withdraw_reopen_restore`, `test_tc_008e_bounds_errors_and_zero_writes` and `test_tc_008e_daily_prefix_equivalence_and_date_only_mutant`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D16 · Guarded access to preview, import and daily query · 2026-12-06.** `GuardedMarketData` is the single service entry point for callers. It resolves the rights profile from registry metadata and delegates all decisions and required durable records to `RightsService`.

- Preview authorizes `PREVIEW` at the requested destination before loading input. Daily authorizes `QUERY` at the requested destination before reading market data. SQLite preview opens an explicit read transaction for its planning snapshot, matching the daily query.
- Commit authorizes `IMPORT` at `LOCAL_DATABASE` and, when output is requested, `RECEIPT_READ` at that destination before loading input. Preview and commit require the loaded request to match the authorized series. Commit rechecks the import authorization immediately before calling the import service. The receipt records the actor and grant version from the initial import authorization.
- Callers recheck the returned preview, query or receipt-read authorization immediately before displaying or releasing results. Exact import retries follow P1-D03 and append a new required decision before returning the prior receipt. An authorized whole-file rejection still creates its `REJECTED` receipt.
- Initial denial (exit 3) or failure to append a required audit record (exit 4) stops input loading, protected reads and market writes. A failed commit recheck stops market writes after loading. A failed display recheck blocks output. Required records survive market rollback.
- `REPLAY`, `SYNC` and the other operations outside this boundary have no real adapter in this slice. Affected IDs are P01-T02.9, TC-011a, TC-011b, TC-011c and NFR-SEC. Compatibility tests are the `tc_011a`, `tc_011b` and `tc_011c` cases in `test_import_rights.py`, the `tc_007h` preview and receipt tests, and the `tc_008e` daily query tests.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D17 · Local import command · 2026-12-06.** Derive the output destination from stdout. A terminal is `LOCAL_SESSION`. A pipe or redirect is `LOCAL_FILE`. The guarded service authorizes both `IMPORT` at `LOCAL_DATABASE` and `RECEIPT_READ` at the output destination before opening the CSV for a commit. Preview authorizes `PREVIEW`. The CLI rechecks the returned authorization immediately before displaying the summary.

- The command checks the database revision against Alembic's current head before resolving the series. A mismatch returns `SCHEMA_NOT_READY` and points to `db migrate`.
- Stdout shows status and generation, the commit receipt ID, source basename and hash, counts, UTC range and issue codes. Prices and volumes stay out of the summary. `REJECTED` prints the authorized summary and exits 2 with the FILE rule on stderr.
- The default actor alias is `owner`. The actor option selects a grant alias in a local single-user tool whose grants file is controlled by the same user.
- Affected IDs are P01-T02.9, TC-007i, TC-011a and FR-CLI-001. Compatibility tests are the `tc_007i`, `tc_011a` and `tc_011c` cases in `test_cli_data_import.py`, the `tc_004e` cases in `test_cli_db_migrate.py` and the `tc_007h` receipt and preview cases.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D18 · Weekly and monthly bars computed on read, part 1 · 2026-12-06.** Group session dates by ISO Monday week or calendar month. Widen both query edges to full periods and select daily children with one pinned daily query that includes partial bars. Return its watermark, cutoff and timestamp-only flag. Daily inputs support only `1W` and `1M` through this service.

- Use only open sessions from the verified profile. Closed labels never count as missing. Labels outside coverage or without a profile resolution block finality. Report selected bars on non-open dates as anomalies and exclude them from the candle. Suppress periods with zero eligible children.
- In scheduled close order, use the first child's open, greatest high, least low and last child's close. Sum exact volumes only for reliable series with volume on every child. Otherwise return NULL volume. Return the ordered child revision references and bound each candle by the first scheduled start and last scheduled close, including missing edges.
- A period is final when the missing list is empty. List `MISSING` for absent open sessions, `PARTIAL` for provisional children, and `OUTSIDE_COVERAGE` or `NO_PROFILE` for uncertifiable labels. Keep previews only when requested. Calendar expansion beyond the resolver's per-call limit resolves disjoint ranges from the same profile, with one daily selection.
- Slice 22 adds `aggregate_ref`, knowledge time, withdrawal gap evidence and replay under an old watermark. Affected IDs are P01-T03.1, TC-009a, TC-009b and FR-DATA-004. Compatibility tests are the `tc_009a` and `tc_009b` cases in `test_periods.py` and `test_period_query.py`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D19 · Period references, knowledge time and replay · 2026-12-06.** Hash canonical JSON to lowercase SHA-256 for `aggregate_ref`. The reference contains exactly `kind` (`period-aggregate`), `version` (1), `aggregation` (`ohlcv-first-max-min-last-sum@1`), `series_id`, `timeframe`, `period_start`, `period_end`, `profile_hash`, `children` (ordered [session_date, bar_id, revision_id]), `missing` (ordered [session_date, reason]), `withdrawals` (ordered [session_date, revision_id]) and `is_final`. Watermark, cutoff, generation, wall clock, knowledge time, values and query bounds are excluded.

- Daily results expose each returned bar's strict `available_at` from P1-D15 and the selected `withdrawn` tuples (session_date, bar_id, revision_id) in session-date order. A withdrawn expected session is a `WITHDRAWN` gap with its withdrawal revision ID and blocks period finality. A period with no surviving child yields no bar.
- A final period's knowledge time is the latest of the last scheduled close, profile availability and all child availability instants. An incomplete period has no knowledge time.
- One daily read uses one snapshot and one watermark. A concurrent batch yields all-old or all-new children from that batch. SQLite's writer waits for the reader's snapshot to finish. PostgreSQL can commit while the read snapshot is open. Unmarked batches stay invisible. Replaying an old cutoff and watermark reproduces the complete result for that selection.
- The guarded `periods` method authorizes `QUERY` for the destination before reading and returns the authorization for release. An unconfigured period service raises `InvalidInputError` before a rights decision.
- Affected IDs are P01-T03.1, TC-009c, TC-009d, NFR-PIT-001, FR-DATA-003 and FR-DATA-004. Compatibility tests are in `test_daily_query.py`, `test_prefix_equivalence_daily.py`, `test_periods.py`, `test_period_query.py` and `test_import_rights.py`. New checks are in `test_period_query_revisions.py` and `test_prefix_equivalence_periods.py`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D20 · Provider contract, CSV and mock adapters · 2026-12-06.** `fetch_history` returns ascending daily bars for the half-open session label range `[start, end)`. `fetch_latest` returns the bar with the greatest label, and `health_check` reports availability with `OK` or `SOURCE_UNAVAILABLE`. Opaque continuation tokens bind the symbol, interval, range, page size and eligible labels. A change to those labels requires restarting pagination.

- Each bar carries `session_date`, Decimal OHLC, nullable Decimal volume, nullable UTC `published_at` and `provider_final`. The flag is `True` for source-declared final, `False` for source-declared or calendar-determined partial, and `None` when the source is silent. The CSV adapter reloads through an injected loader and uses the calendar and injected clock to report partial before the finality boundary. At or after the boundary its flag is `None`. Its publication time is always absent. Passage of time supplies no finality evidence under [C4](DATA_SOURCES.md#c4--date-only-finality-proposal).
- Fetches validate the entire CSV before returning any bars. File, row, session and conflicting-key errors reject the file. Identical duplicates collapse. Health probes loading and the byte and row limits. The existing parser treats an empty or header-only file as invalid data. Mock construction rejects invalid scripts and keeps explicitly scripted finality and publication evidence.
- Exit 2 errors are `UnknownProviderSymbolError` (`UNKNOWN_PROVIDER_SYMBOL`), `UnsupportedIntervalError` (`UNSUPPORTED_INTERVAL`) and `InvalidProviderRequestError` (`INVALID_PROVIDER_REQUEST`). Exit 4 errors are `ProviderUnavailableError` (`PROVIDER_UNAVAILABLE`), `InvalidProviderDataError` (`PROVIDER_DATA_INVALID`) and `NoProviderDataError` (`PROVIDER_NO_DATA`). Messages omit input values.
- The adapters run without credentials, network or a database. D13 stays DEFERRED and no external adapter is admitted.
- Affected IDs are P01-T04.1, P01-T04.2, TC-010a and FR-DATA-005. Compatibility tests include `test_tc_010a_typed_parity`, `test_tc_010a_range_and_tokens`, `test_tc_010a_latest_finality`, `test_tc_010a_invalid_market`, `test_tc_010a_unavailable` and `test_tc_010a_offline_imports` in `test_provider_contract.py`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D21 · Bounded transport and provider admission hold · 2026-12-06.** The transport accepts allowlisted HTTPS GETs, declines redirects and uses the existing settings' `external_connections_allowed` as its injected enable switch. Disabled calls stop before processing the request. Pin `httpx==0.29.0`. Inject an `httpx.BaseTransport` and call its public `handle_request` method. Avoid `Client.send` because it logs the full URL and runs client hooks and authentication.

- Use connect and pool limits of 5 seconds and read and write limits of 20 seconds by default. Allow at most three attempts for connect/read timeouts, connection failures, HTTP 429 and HTTP 5xx. Retry number `n` waits `min(cap, base * 2 ** (n - 1)) * (1 + jitter * u)` with defaults 8 s, 0.5 s and 0.25. A longer Retry-After takes precedence. For HTTP dates use the response's Date as the reference. Stop before a wait or dispatch would exhaust the call deadline, 60 seconds by default. Check elapsed time during body handling. An in-flight synchronous operation relies on the transport's phase timeouts.
- Charge each attempted send its weight after checking the rolling 60-second and 86,400-second quotas and the instance's cumulative cost cap. Reject 401/403, other 4xx and 3xx on the first attempt. Emit one sanitized event per call with provider label, outcome, attempts, latency, last status and credits.
- Exit 2 codes are `EXTERNAL_PROVIDERS_DISABLED`, `INVALID_PROVIDER_REQUEST` and `INVALID_CONFIGURATION` for invalid policy. Exit 4 codes are `PROVIDER_QUOTA_EXHAUSTED`, `PROVIDER_COST_CAP`, `PROVIDER_RATE_LIMITED`, `PROVIDER_UNAVAILABLE`, `PROVIDER_REJECTED`, `PROVIDER_AUTH_FAILED` and `PROVIDER_DATA_INVALID`.
- Require bounded UTF-8 JSON with a JSON media type and identity encoding. Response helpers check the echoed symbol and basis, shared bar validity, ascending half-open labels, page and bar limits, repeated tokens and UTC lag past close plus grace. CSV row-limit overflow returns `PROVIDER_UNAVAILABLE` on both fetch paths.
- Verification uses a scripted in-process transport exclusively. TC-010d is a documented review. Missing evidence blocks both candidates and D13 stays DEFERRED. TC-010e is BLOCKED and has no test result. Live admission must verify TLS configuration and confirm that the injected transport emits no wire logs. [Admission record](DATA_SOURCES.md#d13-admission-record--2026-12-06)
- Affected IDs are P01-T04.3, P01-T04.4, P01-T04.5, TC-010b, TC-010c, TC-010d, TC-010e, FR-DATA-005 and NFR-SEC-001. Compatibility tests include TC-010a in `test_provider_contract.py`, TC-007i in `test_cli_data_import.py` and TC-004a in `test_environment.py`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D22 · Local sync command and provider batches · 2026-12-06.** Bind the registered series to its own adapter, returning `PROVIDER_NOT_CONFIGURED` (4) for an absent adapter or `PROVIDER_MISMATCH` (2) for a different adapter identifier. Resolve the series, fetch and validate bounded pages, then hash a canonical version 1 `provider-batch` object with provider, symbol, timeframe, start, end and all ordered bar fields. Use `provider-v1` and ascending one-based positions as row numbers. Classify sessions and evaluate C4 at one receipt instant with provider finality flags and publication times. Silence supplies no finality evidence. Commit through the revision writer. Exact retries reuse the receipt and any changed bar creates a distinct batch.
- Authorize sync and receipt output before fetching. Recheck sync before commit and receipt access before display. Require explicit `--start` and `--end` to keep the range policy simple. Incremental defaults await provider admission. No external adapter exists.
- Affected IDs are P01-T04.6, TC-010f, TC-011a, TC-011b, TC-011c, TC-004e, FR-DATA-005 and FR-CLI-001. Compatibility tests cover TC-007i in `test_cli_data_import.py`, TC-010a in `test_provider_contract.py`, TC-008e in `test_prefix_equivalence_daily.py` and the composed offline smoke. Independent reviewer to confirm at the Phase 1 gate.

**P1-D23 · CI runner image pinned to ubuntu-24.04 · 2026-12-06.** Reviewer evidence Y records that `ubuntu-latest` resolved to Ubuntu 26.04, where setup failed because CPython 3.13.9 is unpublished for that image. Pin Ubuntu 24.04 and keep the interpreter matrix unchanged. A floating `3.13` would drop the verified pin that matches the local runtime. Revisit the image pin when 24.04 retires or the interpreter pin moves. The remote 3.13.9 job passed at `598d1ea` (corrected 2026-12-07). Affected IDs are P01-T01.4 and TC-004d. Independent reviewer to confirm at the Phase 1 gate. [P1-R1 evidence](PROGRESS.md#p1-r1-remote-ci-evidence)

**P1-D24 · Phase 1 review remediation scope and change record · 2026-12-07.** The owner approved A1–A7 with the plan on 2026-12-07. A1 places the five review tasks within P01-T01 through P01-T04. The original 23 Phase 1 decisions stand as the submission record. This remediation adds five decisions. The changes use existing services and require no schema change, migration or new dependency. [Owner decisions and assumptions](PROGRESS.md#review-p1-r1-and-remediation--2026-12-07)

| Task and finding | Old behaviour | Planned behaviour | Version, migration and regression impact |
|---|---|---|---|
| P01-RW1 · P1R-001, P1R-003 | Only the first error line is printed. A non-private audit directory reports that the rights audit log is unavailable. | Append a fixed stderr hint for unknown symbol, inactive instrument or non-private audit path. | Preserve first line and exit code. Update exact stderr expectations for the affected cases. TC-011d. |
| P01-RW2 · P1R-001 | The CLI cannot register profiles, instruments or series. | Add the six registry commands in P1-D25. | Additive CLI change using existing tables and exit codes. TC-004f. |
| P01-RW3 · P1R-002 | The CLI cannot read bars. | Add guarded `data show` with `--symbol`, `--timeframe` (1D, 1W or 1M), and optional `--start`, `--end`, `--as-of`, `--watermark` and `--include-partial`. | Additive CLI change using existing query rights, finality and revision semantics. TC-009e. |
| P01-RW4 · P1R-004, P1R-005 | ISO dates in the sample are rejected row by row. Summaries print every late session. | Correct sample dates, warn on zero valid rows and cap the late-session display under P1-D28. | Stored issues and validation rules stay intact. The cap preserves existing output for five or fewer late sessions. TC-007j. |
| P01-RW5 · P1R-001, P1R-006 | README lacks registry and grants instructions. Push and CI records are stale. | Document first import, the grants format and `mkdir -m 700`. Correct the records using the reviewer's CI read. | Documentation and one regression test of the walkthrough. TC-004g. |

- After remediation, submit the changes and evidence for independent re-review by a different reviewer. Phase 2 requires separate owner authorization.

**P1-D25 · Registry commands · 2026-12-07.** Under A2, expose `registry profile-add`, `registry instrument-add`, `registry instrument-enable`, `registry instrument-disable`, `registry series-add` and `registry list` as thin wrappers over the existing registry and profile services.

- The commands carry no market data. Writes affect only the three registry tables. The commands use no rights gate and create no audit record. P01-RW2, TC-004f / AC-004f.

**P1-D26 · Guarded bar display · 2026-12-07.** Under A3, use `GuardedMarketData.daily` for 1D and `GuardedMarketData.periods` for 1W and 1M. Authorize operation `query` for `local_session` at a terminal or `local_file` for a pipe or redirect.

- Recheck the authorization before writing market output. Preserve as-of and watermark selection, revision numbers and finality. P01-RW3, TC-009e / AC-009e.

**P1-D27 · Fixed error hints · 2026-12-07.** For unknown symbol, inactive instrument and a non-private audit path, append a fixed second stderr line beginning with `hint:`. The audit hint gives the remedy `chmod 700`.

- Preserve the first error line and exit codes. Hints contain no path, symbol, grant value or secret. P01-RW1, TC-011d / AC-011d.

**P1-D28 · Sample dates and summary display · 2026-12-07.** Use `MM/DD/YYYY` in the sample to match the only CSV profile. A commit or preview with zero valid rows keeps exit 0 and adds the fixed line `warning: no valid rows`.

- Show at most five individual `LATE_SESSION` lines. When there are more than five, follow them with one line giving the full count and the first and last label. Preserve stored issues, P1-D09 and TC-007h. P01-RW4, TC-007j / AC-007j.

**P1-D29 · Exit audit remediation scope and change record · 2026-12-07.** The independent Phase 1 exit audit at `7cc500d` reported V1-G1-001 to V1-G1-005. The owner authorized their correction inside Phase 1 on 2026-12-07, without Phase 2, real data, a real provider, a commit or a push. Each change restores behaviour that C4, the dictionary's publication rules or the import contract already require. None alters a table, a column, a hash envelope or a formula, so no migration exists. [Owner record](PROGRESS.md#phase-1-exit-audit-and-remediation-of-v1-g1-001-to-v1-g1-005--2026-12-07) · [Audit](reviews/V1_GATE_1_AUDIT_REPORT.md)

| Task and finding | Old behaviour | New behaviour | Version, migration and regression impact |
|---|---|---|---|
| P01-RW6 · V1-G1-001 | The evaluator picked a later-row witness before revision planning. A witness that planning then rejected still finalized the earlier bar. | Planning keeps LATER_ROW only while a row it accepts may witness the bar. Otherwise the bar is planned as PARTIAL. Preview and commit share the plan (P1-D30). | New receipts can store PARTIAL where the audited code stored LATER_ROW. Request identity and content hash are unchanged. One unit fixture changed its evidence kind, with its assertion intact. TC-007k. |
| P01-RW7 · V1-G1-002 | Validation and storage read the clock separately. A lower second reading backdated the receipt and its marker before the capture. | The batch carries its validation instant and the writer stores it as `imported_at`. Publication waits until the clock reaches it (P1-D31). | `imported_at` is the instant that judged the batch, slightly earlier than the commit. A retry still replays. TC-008f. |
| P01-RW8 · V1-G1-003 | A continuation token bound the request and the session labels. Pages of two file editions with equal labels combined. | The token binds every field of every bar the source currently holds. A continuation after any change fails before a batch exists (P1-D32). | Tokens are transient and never stored. Sync checksum and request identity are unchanged. TC-010g. |
| P01-RW9 · V1-G1-004 | The parser read the signed percentage where the CSV profile keeps it. The import dropped it. | The receipt evidence keeps it per parsed source line where the profile keeps the column (P1-D33). | Additive optional key in version 1 evidence. Earlier receipts replay unchanged. TC-007m. |
| P01-RW10 · V1-G1-005 | The acceptance checklist called the five P1-R1 additions unimplemented. | The sentence states their definition, delivery and re-review. Criteria and dated history are intact. | Documentation only. |

- Earlier sealed receipts and revisions stay as written. The [remediation handoff](PHASE_1_AUDIT_REMEDIATION_HANDOFF.md) gives the read-only rules that identify affected ones.
- Submit the changes and evidence for independent re-review by a different reviewer. Phase 2 requires separate owner authorization.

**P1-D30 · Later-row confirmation is settled in revision planning · 2026-12-07.** C4 requires an accepted later session of the same export. Acceptance is known only when a row meets the stored revisions under the series lock. The evaluator's LATER_ROW decision is therefore provisional.

- An incoming LATER_ROW bar carries its finality boundary as `witness_from`. Every incoming row carries `may_witness`, true when the profile trusts LATER_ROW under the refresh guarantee, the row is not quarantined and its session started by the capture instant when one is known. A LATER_ROW bar without a boundary cannot be constructed.
- `plan_revisions` plans the latest session start first. A LATER_ROW bar stays final only if a row already planned with an outcome other than REJECTED has `may_witness` and starts at or after the boundary. Otherwise the bar is planned as PARTIAL and takes the ordinary rules. A stored final then rejects it as `STALE_PARTIAL`, and a rejected row confirms nothing earlier. The plan is returned in session-date order as before.
- Any accepted outcome counts, including UNCHANGED and an accepted partial under the refresh guarantee. A second accepted later row still confirms the bar when the nearest one is rejected. Rows rejected before planning were already excluded.
- Preview and commit use the same plan at the same generation. Sync uses the same planner. No stored field records the witness line, as before.
- Affected IDs are P01-T02.5 to P01-T02.7, P01-T03.1, TC-007g, TC-009b, FR-DATA-002 to FR-DATA-004 and NFR-PIT-001. Compatibility tests are `test_tc_007k_later_row_needs_accepted_witness` in `test_revisions.py` and the `tc_007k` cases in `tests/regression/test_gate1_audit.py`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D31 · One receipt instant from validation to publication · 2026-12-07.** C4 judges session state, capture and finality at the receipt instant R. The dictionary forbids backdating receipt and pauses publication on clock regression.

- CSV import and sync read the clock once for R and pass it to the writer as `received_at`. The writer stores it as `imported_at` without reading the clock again. A request without one, such as an administrative batch, is stamped at the writer's clock.
- The existing recovery rule publishes a receipt only when the clock is at least its `imported_at` and the last marker. With R stored, a marker is never earlier than the validation, the capture or a provider publication. While the clock is behind, the batch stays committed and unpublished, every read withholds it and the call raises `PUBLICATION_PAUSED` (exit 4). After the clock recovers, the same request replays its one receipt and receives its marker.
- The writer rejects a capture later than the stored receipt instant with `FUTURE_CAPTURE` before writing. This covers callers that prepare batches themselves.
- No fixed offset is added and the regression check is unchanged.
- Affected IDs are P01-T02.5, P01-T02.6, P01-T02.8, P01-T04.6, TC-007f, TC-008d, TC-008e, FR-DATA-003 and NFR-PIT-001. Compatibility tests are the `tc_008f` cases in `tests/regression/test_gate1_audit.py` and the existing `tc_008d` recovery cases.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D32 · Continuation tokens bind one source edition · 2026-12-07.** This amends the token scope in P1-D20. The scope hash now covers symbol, interval, range, page size and every field of every bar the source currently yields, inside and outside the requested range. Equal session labels no longer suffice.

- The bound content is the adapter's validated bars. That includes the CSV adapter's calendar partial flag, which the file bytes do not carry, and treats a reload that differs only by an identical duplicate row as the same edition, as P1-D20 already does.
- A continuation against changed content fails with `INVALID_PROVIDER_REQUEST` (exit 2), the error a label shift already produced. It is raised while the sync is still fetching, so no receipt, bar or revision exists. Running the sync again reads every page from the current edition.
- An unchanged source pages as before and an exact retry replays its receipt. The whole source is hashed on each paged request, which costs about as much as the reload it follows.
- The shared helper applies the rule to the CSV and mock adapters. An external adapter must bind its own edition or vintage before admission under D13. The sync service does not compare editions itself.
- Affected IDs are P01-T04.1, P01-T04.2, P01-T04.6, TC-010a, TC-010f and FR-DATA-005. Compatibility tests are `test_tc_010g_continuation_needs_the_same_edition` in `test_provider_contract.py` and the `tc_010g` cases in `tests/regression/test_gate1_audit.py`.
- Independent reviewer to confirm at the Phase 1 gate.

**P1-D33 · Source change percentage in private receipt evidence · 2026-12-07.** The import contract preserves the raw change for audit only and the dictionary keeps it only in permitted private receipt evidence. The existing permission is the CSV profile's `keep_change_percent`, the switch TC-007a already calls “when permitted”. The parser reads the column only when it is set. The grants file controls operations and destinations and has no field-level rule. No right is widened: the value stays in the same database row class as the prices it describes.

- When the profile keeps the column and at least one parsed row supplies a value, `data_imports.evidence` gains `change_percent` with `unit` set to `percentage_points` and `rows` as `[line, value]` pairs in line order for every parsed source line. Values are canonical decimal text with their sign. A blank cell is null. Rows that fail parsing have no entry.
- Without the permission, or when the file supplies no value, the key is absent. The values never enter a receipt or preview object, the row map, CLI output or the rights log.
- The key is optional in evidence version 1, as `allow_zero_range` is. Request identity is unchanged, so importing identical bytes again replays the earlier receipt and cannot add percentages to it.
- The owner confirmed P1-D33 on 2026-12-07 for synthetic Phase 1 imports under C6. Once import and storage are permitted, `keep_change_percent` controls retention in private receipt evidence. A real source requires separate written rights at D02/D03 admission. [Owner decision](PROGRESS.md#v1-g1-004-owner-decision-on-change-percent)
- Affected IDs are P01-T02.3, P01-T02.7, TC-007a, TC-007h and FR-DATA-002. Compatibility tests are the `tc_007m` cases in `tests/regression/test_gate1_audit.py`.
- Independent reviewer to confirm at the Phase 1 gate.
