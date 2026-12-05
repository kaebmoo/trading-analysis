# Phase 1 pre-implementation baseline

V1 Phase 1 · authorized 2026-12-05 · assessed 2026-12-06 · [Documentation index](INDEX.md)

Phase 1 delivers a reproducible, offline daily history for XAU/USD spot from synthetic CSV and mock feeds. One local owner can migrate SQLite, preview and import a batch, sync again, and query what was knowable at a given cutoff. Weekly and monthly results must trace to the exact daily revisions selected. The [development plan](DEVELOPMENT_PLAN.md) governs order and status. This assessment records the design and evidence due at entry.

## Baseline and Gate 0

The implementation branch `ai/delegate-20261205-2346` starts at the Phase 0 baseline on `master`, `a2607645474141ebe7659c1443cc42c130eaa4be`. P00-T01–T03 provided the inventory, design and traceability evidence for TC-001–003. The owner approved G0 after R5. R6, the latest independent review, retained **APPROVED WITH CONDITIONS**, with 7 verified and 24 open findings, zero critical or high. The owner's separate authorization covers P01-T01 to P01-T04 and their 24 children. [Gate ledger](PROGRESS.md) · [R5 §§8–10](reviews/V1_PHASE_0_REVIEW_REPORT_R5.md) · [R6 §§1, 8–9](reviews/V1_PHASE_0_REVIEW_REPORT_R6.md)

| Condition | State and effect on this phase |
|---|---|
| C1 | Met at R2. Keep restricted material ignored and untracked at every commit. |
| C2 | Met at R3. Owner operating profile, decision dispositions and archived brief established. R5 checked the amended storage allocation. |
| C3 | Met at design level at R5. Compare migrations to the column dictionary on both stores under TC-006a. |
| C4 | Met at R5. Apply the reviewed date-only finality rule to every daily label. |
| C5 | Met at R5. The glossary, child tasks and observable TC/AC pairs specify implementation evidence. |
| C6 | Standing. Use synthetic fixtures only. Actual-data admission needs written rights and an approved session exception list. The owner excludes real data and the PLAN §25 exercise from this run. |
| C7 | Standing. Resolve and independently re-review the named method findings at each pre-P02, pre-P03 and pre-P04 gate. Phase 2 needs separate owner authorization after independent review of Phase 1. |

## Requirements and tests

The [requirement register](REQUIREMENTS.md) defines the bundles. The [matrix, Phase 1 contributions](REQUIREMENTS_TRACEABILITY.md) maps their verification across milestones. Each TC has a matching AC suffix.

| Requirement | Phase 1 obligation | Contributing tests |
|---|---|---|
| NFR-STACK-001 | Reproducible lock, privacy, offline configuration, CI and CLI | TC-004a–e, TC-007i, TC-010f |
| FR-DATA-001 | Resolve instrument, series, basis, units and versioned session calendar | TC-005a–b, TC-010d |
| NFR-DB-001 | Portable schema, constraints, rollback, daily projection and period inputs | TC-006a–b, TC-008e, TC-009a |
| FR-DATA-002 | Parse, classify and reconcile daily input | TC-007a–i. TC-001 is prior inspection evidence. |
| FR-DATA-003 | Preserve revision history through overlaps, correction, withdrawal and retry | TC-008a–e, TC-009c–d, TC-010f |
| FR-DATA-004 | Derive complete calendar periods and distinguish gaps from closures | TC-005b, TC-007e–g, TC-009a–d |
| FR-DATA-005 | Verify offline adapter parity, transport bounds and conditional admission | TC-007i, TC-010a–f |
| NFR-RIGHTS-001 | Enforce per-series rights at ingest, retention and disclosure | TC-004b, TC-011a–c, TC-010d |

Shared obligations begin at first exposure. FR-CLI-001 uses TC-004e, TC-007i and TC-010f. NFR-SEC-001 uses TC-004b–c, TC-007b and TC-011a–c. NFR-QA-001 uses TC-004d. NFR-PIT-001 uses TC-008e and TC-009c–d. NFR-DOC-001 requires evidence at the phase gate.

## Milestone and child coverage

[PLAN §§7–8](../PLAN.md) describe ingestion, timeframes and providers. The reviewed plan keeps four parent milestones and splits them into 24 independently accepted deliverables under C5. P01-T01 opens on G0, C3–C5 review and recorded authorization (TC-004–006). P01-T02 follows T01 for daily import (TC-007–008, TC-011 and repeated TC-006). P01-T03 follows T02 for periods (TC-009). P01-T04 follows T03 for providers (TC-010 and repeated TC-011).

| Child | Deliverable | Depends on | Tests |
|---|---|---|---|
| P01-T01.1 | Locked Python environment | G0, C3–C5 review, Phase 1 authorization | TC-004a |
| P01-T01.2 | Repository privacy rules | P01-T01.1 | TC-004b |
| P01-T01.3 | Offline settings | P01-T01.2 | TC-004c |
| P01-T01.4 | CI workflow | P01-T01.3 | TC-004d |
| P01-T01.5 | Registry migration | P01-T01.4 | TC-006a, TC-006b |
| P01-T01.6 | Instrument and series resolver | P01-T01.5 | TC-005a |
| P01-T01.7 | Session profile resolver | P01-T01.6 | TC-005b |
| P01-T01.8 | Local migration command | P01-T01.7 | TC-004e |
| P01-T02.1 | Rights decision and private audit boundary | P01-T01 | TC-011a, TC-011b, TC-011c |
| P01-T02.2 | Market input migration | P01-T02.1 | TC-006a, TC-006b |
| P01-T02.3 | Bounded CSV parser | P01-T02.2 | TC-007a, TC-007b |
| P01-T02.4 | Row and session validator | P01-T02.3 | TC-007c, TC-007d, TC-007e |
| P01-T02.5 | Finality evaluator | P01-T02.4 | TC-007f, TC-007g |
| P01-T02.6 | Revision writer | P01-T02.5 | TC-008a, TC-008b, TC-008c, TC-008d |
| P01-T02.7 | Import receipt | P01-T02.6 | TC-007h |
| P01-T02.8 | Point-in-time daily query | P01-T02.7 | TC-008e |
| P01-T02.9 | Local import command | P01-T02.8 | TC-007i, TC-011a |
| P01-T03.1 | Weekly and monthly period query | P01-T02 | TC-009a, TC-009b, TC-009c, TC-009d |
| P01-T04.1 | CSV provider adapter | P01-T03 | TC-010a |
| P01-T04.2 | Mock provider adapter | P01-T04.1 | TC-010a |
| P01-T04.3 | Bounded external transport | P01-T04.2 | TC-010b, TC-010c |
| P01-T04.4 | External provider admission record | P01-T04.3 | TC-010d |
| P01-T04.5 | Approved spot adapter (conditional) | P01-T04.4 and D13 admission | TC-010e |
| P01-T04.6 | Local sync command | P01-T04.5 if admitted, otherwise P01-T04.4 with hold recorded | TC-010f, TC-011a, TC-011b, TC-011c |

Repeat TC-006 after every migration. Pass TC-011 before enabling import. Exercise the composed migrate/import/mock-sync workflow at phase exit. The D13 hold leaves the mock path available. [Development plan, Phase 1 checklist](DEVELOPMENT_PLAN.md)

## Package and external dependencies

[PLAN §§3–5, 22](../PLAN.md) and [Architecture, Components and dependencies](ARCHITECTURE.md) place the modular monolith in `src/trading_analysis/` under D01. Use these Phase 1 boundaries inside that package.

| Directory | Phase 1 responsibility |
|---|---|
| `core/`, `domain/` | Settings and injected clock, typed errors, instrument/series identity, units, calendars and deterministic finality and aggregation rules |
| `data/importers/`, `data/validators/` | Bounded source mapping, validation, classifications, preview and receipt inputs |
| `data/providers/` | CSV and mock adapters for history over [start, end), latest and health. Scripted transport tests cover timeouts, retries, jitter, quota, cost cap, response validation, freshness and safe diagnostics. |
| `data/repositories/`, `database/` | Revision and query adapters, SQLAlchemy mappings and transactions. Alembic migrations live in the top-level `alembic/`. |
| `services/`, `cli/` | Shared authorization, import, sync and query services. Thin `trading-analysis` commands for `db migrate`, `data import` and `data sync`. |

D15 now pins local Homebrew CPython 3.13.9. Target Python 3.12 with Ruff `py312`, mypy `python_version = "3.12"` and `requires-python = ">=3.12,<3.14"`. Lock dependencies as consumers arrive, including SQLAlchemy 2, Alembic, a PostgreSQL driver for portability tests, Pydantic/Settings, versioned timezone data and HTTPX for transport. Verify pytest, Ruff, mypy, secret and dependency checks. Offline CSV and mocked transport require no service credentials. [D15 amendment](DECISIONS.md) · [Deployment, Environments](DEPLOYMENT.md)

## Storage and data processing

- **Schema.** R3 reviewed eight physical tables. The post-R4 D05/D06 amendment requires three after T01 (`instruments`, `session_profiles`, `series`) and adds four in T02 (`data_imports`, `data_quality_issues`, `market_data`, `market_data_revisions`). Seven remain through T04, excluding Alembic metadata. `aggregate_inputs` is an ordered result field. Reflect names, types, nullability, keys and indexes, verify exact decimal and UTC bounds, constraint failures and rollback or restore. [Dictionary, C3 and publication rules](DATA_DICTIONARY.md)
- **Parse and validate (TC-007a–e).** Enforce the schema/date profile, UTF-8, aliases, quoting, grouping and suffixes. Preserve unknown volume as NULL. Validate OHLC bounds and source/session identity, preserve source locations, sort by session, reject every occurrence of a conflicting key and partition exact duplicates. Distinguish closures, shortened sessions, missing labels and unexpected rows. Leave gaps visible. [Data sources, Import contract](DATA_SOURCES.md)
- **Finality (C4, N5, TC-007f–g, TC-008a).** Quarantine unknown sessions and receipts before open. At or after close plus grace, require trusted fresh capture, a qualified later same-export witness under a refresh guarantee, or an eligible explicit final feed flag. A stale capture stays partial on late upload. An explicit partial vetoes completion. Fresh confirmation can create a same-price successor. R6 closed N11 by specifying that stored partials appear in preview/latest only and that preview writes zero market rows. [Date-only finality and retry rules](DATA_SOURCES.md)
- **Receipts, revisions and visibility (TC-007h–i, TC-008a–d).** Pin the preview generation and recheck it on commit. Reconcile original = valid + rejected + duplicates and valid = inserted + updated + unchanged. Keep basename, checksum, actual receipt time, accepted range, warnings and row dispositions. Under a per-series lock commit receipt, issues, revisions and generation together. Exact retries reuse the receipt. Require authority and predecessor evidence for corrections, withdrawals and reopening. After commit, publish a monotone `data_imports.available_at` marker once. Hide unmarked batches, recover the earliest before further writes, and pause publication on clock regression. [Dictionary, Publication and integrity checks](DATA_DICTIONARY.md)
- **Daily query (TC-008e).** At cutoff T pin a visible series watermark. Respect the receipt marker, profile availability, supplied publication and the final bar's close plus grace. Select the newest eligible revision before filtering withdrawn and partial states. R6 closed N12 by requiring all thirteen PLAN §7 projection fields by name before and after correction and specifying CLI exit 4 in TC-011c. Keep strict as-of evidence distinct from assumed reconstruction and actual live receipt. [Acceptance checklist, TC-008e projection](ACCEPTANCE_CRITERIA.md)
- **Period query (TC-009a–d).** In one consistent read, pin calendar, aggregation version, cutoff, mode, vintage and generation. Group by local session date for ISO weeks and calendar months. Use first open, maximum high, minimum low, last close and summed volume only when all volumes are reliable. Check expected edge and interior labels, completion and availability. Empty periods yield no candle. Return ordered daily revision references and a stable aggregate reference. Corrections and withdrawals affect subsequent eligible reads while pinned earlier results reproduce. Reject intraday derivation from daily bars. [Dictionary, Calculated weekly and monthly bars](DATA_DICTIONARY.md)

## Security, fixtures and gate evidence

- **Rights from the first import (N7).** Check actor, series, purpose, destination and current grant before protected access and again at commit or disclosure. The post-R5 D02 amendment exempts permitted owner reads shown privately and locally from an ALLOW event unless the grant requires one. Denials, writes and exports require a durable decision first, including redirected output. The private rights log survives transaction rollback. A working denial returns CLI exit 3. A required append failure returns `AUDIT_UNAVAILABLE`, exit 4, and blocks protected access. Verify revocation, destination changes and sink failure with mocks. [Security, Phase 1 rights enforcement and logging](SECURITY.md)
- **Private paths and uploads (TC-004b, TC-007b).** Enforce owner-only directories and a mode-0600, symlink-safe `.private/audit/rights.jsonl` with allowlisted event fields. Probe ignore coverage for raw/processed data, exports, loose CSV, reports, private notes/logs, restricted originals, databases/sidecars, secrets and environment/OS artifacts. Keep approved synthetic samples, fixtures, redacted reviews and the root placeholder eligible. New documents under `docs/` are eligible for Git and must stay free of source values. Bound uploads to the configured byte/row limits (defaults 10 MiB and 100,000 rows), validate field/precision limits, reject traversal, symlinks and archives, and use private temporary storage and parameterized SQL. [Security, Trust boundaries](SECURITY.md)
- **Acceptance evidence.** The checklist has 36 distinct child TC/AC pairs. Use independent synthetic oracles for receipt partitions (TC-007h), the daily projection and truncated-history equivalence at T (TC-008e), aggregation/correction/withdrawal (TC-009a/c) and DST, closure and shortened sessions (TC-005b/009b). Exercise exact retries, stale previews, concurrent writes, crash recovery and a pinned period read. Record each variant, expected/observed result, counts, skips and limits. Run unit, integration and regression suites, both-store migrations, Ruff lint/format, mypy, secret/dependency scans and a CI failure control. [Acceptance criteria, Independent fixtures](ACCEPTANCE_CRITERIA.md) · [Testing strategy, Gate evidence](TESTING_STRATEGY.md)

## Open findings, risks and limits

| Finding or note | Owner, checkpoint and evidence due |
|---|---|
| P0-REQ-004 | Platform, P01-T01.1. Demonstrate passing interpreter/lock, two repeatable clean installs and zero unused direct dependencies under TC-004a. |
| P0-SEC-002 | Security, P01-T01.2. Demonstrate private-path coverage and eligibility exceptions with TC-004b. |
| P0-DATA-003 | Data, P01-T01.5 and P01-T02.2, rechecked at Phase 1 exit. Supply dual-store TC-006a reflection against C3. The snapshot portion has a later deadline. |
| N9 (P0-DATA-003) | Data, P01-T01.5–.7 and P01-T02.2. Specify profile/series hash inputs, allowed revision-state combinations and administrative correction evidence, plus receipt and generation treatment on whole-file rejection. Verify with migrations and at phase exit. |

Outside Phase 1, N8 belongs to pre-P03 (computed-bar references, series-before-stream lock order and lineage keys), and N10 to D03 real-data admission (calendar editions, series forks and re-import). C7 reserves P0-QUANT-001–005 and P0-TEST-001 for pre-P02, P0-TEMPORAL-001 for pre-P03 and P0-BACKTEST-001–002 for pre-P04. Phase 2 and later and releases V2–V5 require their own gates. [Finding register](REVIEW_REPORT.md) · [R5 §7](reviews/V1_PHASE_0_REVIEW_REPORT_R5.md)

The [risk register](RISK_REGISTER.md) assigns R01 rights to the owner, R02 source/calendar reliability and R03 provider suitability/cost to Data, R05 look-ahead to QA, R09 hostile inputs and secrets to Security, R11 units/schema compatibility to Architecture and R13 dependency/platform drift to Platform. Use the mapped admission, prefix, privacy and portability tests for evidence.

- **PostgreSQL.** The PostgreSQL half of TC-006 depends on a disk-feasible disposable PostgreSQL 16.4 cluster outside the repository, bound only to `127.0.0.1:54329`. Use `TRADING_ANALYSIS_TEST_POSTGRES_URL` only for this cluster. When absent skip with `BLOCKED: no disposable PostgreSQL instance`, record BLOCKED and retain the fresh/upgrade and recovery evidence requirement. Port 5432 serves existing databases and must never be contacted. Remove the disposable cluster at the end of the work.
- **CI.** Run the applicable commands locally. Remote CI, including TC-004a on Python 3.12, is NOT VERIFIED until a remote run exists. The owner prohibits a push in this work.
- **Provider.** P01-T04.5 is BLOCKED under D13. The owner and data lead need dated admission evidence for spot identity, basis/unit, daily OHLC, calendar, history, access, quota/cost and retention/destination rights, plus owner clearance for live work. No credentialed or live calls are authorized. Use CSV and mock sync for the composed regression. [Provider admission](DATA_SOURCES.md)

## Conflicts for change control

- **Local runtime.** `docs/DEPLOYMENT.md:9` still describes a clean Python 3.12 environment for Phase 1. The owner amended D15 for local 3.13.9 and remote-only 3.12 (`docs/DECISIONS.md:100`). TC-004a still requires compatibility evidence (`docs/ACCEPTANCE_CRITERIA.md:80`). The deployment wording is outstanding for a separately authorized edit.
- **Actual-file inspection.** `PLAN.md:250` asks for actual-file inspection before implementing the importer. C6 and the explicit scope in `docs/PROGRESS.md:167` prohibit that inspection in this run. TC-001 records the earlier Phase 0 check. The owner retains the real-data admission decision.
- **Retry write count.** `docs/DATA_SOURCES.md:47` says an identical retry makes zero additional writes. Line 76 qualifies that guarantee as zero new market facts. `docs/SECURITY.md:32` and line 36 require a separate durable event before a permitted import. Reviewer and owner should confirm which writes the retry assertion counts at P01-T02.1/.6. Both contracts are preserved for review.
