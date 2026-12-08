# Requirements traceability matrix

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

Join [requirements](REQUIREMENTS.md), [tasks](DEVELOPMENT_PLAN.md) and named test/acceptance pairs in [Acceptance criteria](ACCEPTANCE_CRITERIA.md). Mapping is design coverage only.

The task is the accountable integration milestone. Cross-cutting controls apply from first exposure and at every subsequent gate. TC identifiers denote verification specifications. TC-001–003 are planning checks. TC-004 onward are planned. All 47 original primary rows map to V1, including three planning rows. Review and owner approval are additional gates.

| Requirement | Component | Task | Test | Acceptance | Product |
|---|---|---|---|---|---|
|GOV-001|Inspection|P00-T01|TC-001|AC-001|V1|
|GOV-002|Design|P00-T02|TC-002|AC-002|V1|
|GOV-003|Governance|P00-T03|TC-003|AC-003|V1|
|NFR-STACK-001|Composition|P01-T01|TC-004|AC-004|V1|
|FR-DATA-001|Registry|P01-T01|TC-005|AC-005|V1|
|NFR-DB-001|Storage|P01-T01|TC-006|AC-006|V1|
|FR-DATA-002|Importer|P01-T02|TC-007|AC-007|V1|
|FR-DATA-003|Revision store|P01-T02|TC-008|AC-008|V1|
|FR-DATA-004|Calendar|P01-T03|TC-009|AC-009|V1|
|FR-DATA-005|Providers|P01-T04|TC-010|AC-010|V1|
|NFR-RIGHTS-001|Policy|P01-T02|TC-011|AC-011|V1|
|FR-IND-001|Indicators|P02-T01|TC-012|AC-012|V1|
|FR-IND-002|Indicators|P02-T01|TC-013|AC-013|V1|
|FR-IND-003|Indicators|P02-T01|TC-014|AC-014|V1|
|FR-SWING-001|Swings|P02-T02|TC-015|AC-015|V1|
|FR-IND-004|Divergence|P02-T02|TC-016|AC-016|V1|
|FR-STRUCT-001|Structure|P02-T02|TC-017|AC-017|V1|
|FR-FIB-001|Geometry|P02-T03|TC-018|AC-018|V1|
|FR-FIB-002|Selection|P02-T03|TC-019|AC-019|V1|
|FR-ZONE-001|Zones|P02-T04|TC-020|AC-020|V1|
|FR-TREND-001|Trend|P02-T04|TC-021|AC-021|V1|
|FR-SCEN-001|Scenarios|P02-T04|TC-022|AC-022|V1|
|NFR-QUANT-001|Domain|P02-T04|TC-023|AC-023|V1|
|FR-HIST-001|History|P03-T01|TC-024|AC-024|V1|
|FR-HIST-002|Outcome ledger|P03-T02|TC-025|AC-025|V1|
|FR-HIST-003|Comparison|P03-T03|TC-026|AC-026|V1|
|NFR-PIT-001|Knowledge filter|P03-T03|TC-027|AC-027|V1|
|FR-BT-001|Replay|P04-T01|TC-028|AC-028|V1|
|FR-BT-002|Metrics|P04-T02|TC-029|AC-029|V1|
|FR-BT-003|Validation|P04-T03|TC-030|AC-030|V1|
|FR-API-001|HTTP|P05-T01|TC-031|AC-031|V1|
|FR-API-002|Jobs|P05-T02|TC-032|AC-032|V1|
|NFR-SEC-001|Access|P05-T03|TC-033|AC-033|V1|
|FR-UI-001|Dashboard|P06-T01|TC-034|AC-034|V1|
|FR-UI-002|Dashboard|P06-T02|TC-035|AC-035|V1|
|FR-AI-001|Interpretation|P07-T01|TC-036|AC-036|V1|
|FR-AI-002|AI Analyst|P07-T02|TC-037|AC-037|V1|
|FR-REPORT-001|Reporting|P08-T01|TC-038|AC-038|V1|
|FR-AUTO-001|Scheduler|P08-T02|TC-039|AC-039|V1|
|FR-BOT-001|Telegram|P08-T03|TC-040|AC-040|V1|
|FR-CLI-001|CLI|P09-T01|TC-041|AC-041|V1|
|NFR-OPS-001|Operations|P09-T01|TC-042|AC-042|V1|
|NFR-PERF-001|Operations|P09-T01|TC-043|AC-043|V1|
|NFR-QA-001|CI|P09-T02|TC-044|AC-044|V1|
|FR-RELEASE-001|Release|P09-T03|TC-045|AC-045|V1|
|NFR-DOC-001|Handoff|P09-T03|TC-046|AC-046|V1|
|NFR-SCOPE-001|Boundaries|P09-T03|TC-047|AC-047|V1|

## Phase 1 contributions and PLAN §§7–8

The four P01 parent IDs remain in the matrix. [Child tasks](DEVELOPMENT_PLAN.md) bind each individual test to its implementation deliverable. The [acceptance checklist](ACCEPTANCE_CRITERIA.md) expands the test inputs and pass conditions. AC suffixes match TC suffixes. Keep each named field and variant as a separate test parameter.

| Bundle | Contributing milestones | Coverage | Tests |
|---|---|---|---|
| NFR-STACK-001 | P01-T01, P01-T02, P01-T04 | Lock, privacy, safe defaults, CI and offline workflow | TC-004a–e, TC-007i, TC-010f |
| FR-DATA-001 | P01-T01, P01-T04 | Instrument identity, exchange/session profile, spot basis, no futures fallback | TC-005a–b, TC-010d |
| NFR-DB-001 | P01-T01, P01-T02, P01-T03 | Canonical instrument_id and source via series, timeframe, timestamp, session_date, open/high/low/close, volume, is_final, imported_at and data_revision via revision and receipt | TC-006a–b, TC-008e, TC-009a |
| FR-DATA-002 | P00-T01, P01-T02 | Source inspection, aliases and date/numeric formats, K/M and NULL, sorting, all OHLC violations, conflicts, gaps, finality, counts, warnings, hash and timestamps | TC-001, TC-007a–i |
| FR-DATA-003 | P01-T02, P01-T03, P01-T04 | Overlap, incremental import, correction history, stale retries, same-price finalization and withdrawal | TC-008a–e, TC-009c–d, TC-010f |
| FR-DATA-004 | P01-T01, P01-T02, P01-T03 | Holidays vs missing labels, incomplete D/W/M, ordered inputs, intraday refusal | TC-005b, TC-007e–g, TC-009a–d |
| FR-DATA-005 | P01-T02, P01-T04 | CSV, mock, conditional API, history/latest/health, timeouts/backoff, quota, validation, logs, freshness, typed errors and offline use | TC-007i, TC-010a–f |
| NFR-RIGHTS-001 | P01-T01, P01-T02, P01-T04 | Private log path, recorded denials, writes and exports, local read exception, rollback and sink failure. Repeat at each later disclosure boundary | TC-004b, TC-011a–c, TC-010d |

Shared obligations start in P01. FR-CLI-001 uses TC-004e, TC-007i and TC-010f. NFR-SEC-001 uses TC-004b–c, TC-007b and TC-011a–c. NFR-QA-001 uses TC-004d. NFR-PIT-001 uses TC-008e and TC-009c–d. NFR-DOC-001 requires evidence at each phase gate. The primary rows above retain the later end-to-end checks.

### P01-T02 milestone evidence · 2026-12-06

| Requirement | Evidence |
|---|---|
| FR-DATA-002 | TC-007a–i cover parsing, validation, sessions, finality, receipt and offline CLI. See reviewer evidence K–M and Q and the slice 20 checks in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |
| FR-DATA-003 | TC-008a–e cover revisions, retry and recovery, pinned daily reads and prefix equivalence. See reviewer evidence N–P and R in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |
| NFR-RIGHTS-001 | TC-011a–c cover policy, audit and the guarded service. TC-007i and TC-011a/c exercise CLI denial, receipt output and audit failure. See reviewer evidence G–H and S and the slice 20 checks in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |

### P01-T03 milestone evidence · 2026-12-06

| Requirement | Evidence |
|---|---|
| FR-DATA-004 | TC-009a and TC-009b verify session bounds, OHLCV, completeness, calendar edges and intraday rejection. TC-009c verifies withdrawal gaps and references. See reviewer evidence U and slice 22 in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |
| FR-DATA-003 | TC-009c verifies correction, withdrawal and historical reproduction for both timeframes. TC-009d checks marker failure, recovery and concurrent publication. See slice 22 in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |
| NFR-DB-001 | TC-009a and TC-009b verify the daily-backed period projection and read-only SQL. TC-009c checks unchanged table counts through replay. See reviewer evidence U and slice 22 in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |
| NFR-PIT-001 | TC-009c verifies pinned results against independently replayed prefixes of a six-batch history at thirteen cutoffs. TC-009d exercises one snapshot, strict availability and crash visibility. See slice 22 in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |

### P01-T04 milestone evidence · 2026-12-06

| Requirement | Evidence |
|---|---|
| FR-DATA-005 | TC-010a covers CSV and mock adapters. TC-010b and TC-010c cover in-process scripted transport. TC-010d records that D13 blocks both candidates, and TC-010e is BLOCKED. TC-010f verifies local sync with an injected adapter. See reviewer evidence W, X and Z in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |
| NFR-STACK-001 | TC-004e, TC-007i and TC-010f cover migration, offline import and sync in the composed smoke. Reviewer evidence Z covers local checks on both engines. Evidence Y covers the remote Python 3.12 job and CI PostgreSQL service at b7b63b6 only. Corrected 2026-12-07. Both remote legs passed at `598d1ea`. [P1-R1 evidence](PROGRESS.md#p1-r1-remote-ci-evidence) · [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log) |
| NFR-RIGHTS-001 | TC-011a–c cover grants, audit decisions and fail-closed behaviour at the sync boundary. TC-010d documents missing written rights under D13. See reviewer evidence X and Z in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |
| FR-DATA-003 | TC-010f covers replay with no duplicate market writes and a new batch when data changes. See reviewer evidence Z in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |
| FR-CLI-001 | TC-010f covers the local sync command, adapter injection, replay and typed errors. See reviewer evidence Z in the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log). |

### Phase 1 review remediation · 2026-12-07

Five supplementary rows map the new acceptance pairs to existing requirements. The 47 primary V1 rows above retain their original scope.

| Requirements | Deliverable | Task | Test | Criterion | Status |
|---|---|---|---|---|---|
| FR-CLI-001, FR-DATA-001 | Register and list profiles, instruments and series | P01-RW2 | TC-004f | AC-004f | Implemented in `tests/integration/test_cli_registry.py`. Independent re-review pending. |
| NFR-DOC-001, FR-CLI-001, FR-DATA-005 | First import from an empty directory through all three bar displays | P01-RW5 | TC-004g | AC-004g | Implemented in `tests/regression/test_readme_walkthrough.py`. Independent re-review pending. |
| FR-DATA-002, FR-DATA-005, FR-CLI-001 | Synthetic sample, zero-valid warning and late-session display | P01-RW4 | TC-007j | AC-007j | Implemented in `tests/integration/test_cli_summary_display.py`. Independent re-review pending. |
| FR-CLI-001, FR-DATA-003, FR-DATA-004, NFR-PIT-001, NFR-RIGHTS-001 | Guarded point-in-time daily and period output | P01-RW3 | TC-009e | AC-009e | Implemented in `tests/integration/test_cli_data_show.py`. Independent re-review pending. |
| FR-CLI-001, NFR-RIGHTS-001, NFR-SEC-001 | Fixed error hints, private audit path and zero market writes on failure | P01-RW1 | TC-011d | AC-011d | Implemented in `tests/unit/test_error_hints.py`, `tests/integration/test_cli_error_hints.py`. Independent re-review pending. |

### Phase 1 exit audit remediation · 2026-12-07

Four supplementary rows map the audit findings' acceptance pairs to existing requirements. V1-G1-005 is a documentary correction under NFR-DOC-001 with no automated case. [Finding detail and evidence](PHASE_1_AUDIT_REMEDIATION_HANDOFF.md)

| Requirements | Finding and deliverable | Task | Test | Criterion | Status |
|---|---|---|---|---|---|
| FR-DATA-002, FR-DATA-003, FR-DATA-004, NFR-PIT-001 | V1-G1-001 · later-row finality only with a witness accepted at the same generation | P01-RW6 | TC-007k | AC-007k | Implemented in `tests/regression/test_gate1_audit.py`, `tests/unit/test_revisions.py`. Independent re-review pending. |
| FR-DATA-003, NFR-PIT-001 | V1-G1-002 · one receipt instant through validation, storage and publication | P01-RW7 | TC-008f | AC-008f | Implemented in `tests/regression/test_gate1_audit.py`. Independent re-review pending. |
| FR-DATA-005, FR-DATA-003 | V1-G1-003 · paginated provider read bound to one source edition | P01-RW8 | TC-010g | AC-010g | Implemented in `tests/regression/test_gate1_audit.py`, `tests/unit/test_provider_contract.py`. Independent re-review pending. |
| FR-DATA-002, NFR-RIGHTS-001 | V1-G1-004 · permitted source change percentage in private receipt evidence | P01-RW9 | TC-007m | AC-007m | Implemented in `tests/regression/test_gate1_audit.py`. Independent re-review pending. |
| NFR-DOC-001 | V1-G1-005 · current status of the P1-R1 additions | P01-RW10 | TC-003 recheck | AC-003 | Corrected in `ACCEPTANCE_CRITERIA.md`. Independent re-review pending. |

## Phase 2 method fixtures · C7 slice · 2026-12-07

The twelve P02 parent rows above keep their scope. The children below were defined on 2026-12-07 for the findings due before Phase 2, under the owner's instruction recorded in the [method decision package](PHASE_2_METHOD_DECISIONS.md). The [acceptance checklist](ACCEPTANCE_CRITERIA.md) holds their inputs and pass conditions. They are defined and not implemented. The remaining coverage appears in the next table under P0-REQ-001.

| Requirement | Findings and rule | Task | Tests | Status |
|---|---|---|---|---|
| FR-IND-001 | P0-QUANT-006 crossing rule. Gap rule | P02-T01 | TC-012a–b | Defined. Pre-P02 design verified in R3 |
| FR-IND-002 | P0-QUANT-004 RSI and MACD fixtures with wrong variants | P02-T01 | TC-013a–c | Defined. Pre-P02 design verified in R3 |
| FR-IND-003 | P0-QUANT-004 ATR, DI and ADX fixture with wrong variants | P02-T01 | TC-014a–b | Defined. Pre-P02 design verified in R3 |
| FR-SWING-001 | P0-QUANT-003 ZigZag search. P0-QUANT-008 fixed pivots. Gap rule | P02-T02 | TC-015a–d | Defined. Pre-P02 design verified in R3 |
| FR-FIB-001 | P0-QUANT-004 exact decimals | P02-T03 | TC-018a | Defined. Pre-P02 design verified in R3 |
| FR-FIB-002 | P0-QUANT-002 anchor lifecycle. Gap rule | P02-T03 | TC-019a–c | Defined. Recomputed in the [independent C7 review](reviews/V1_PRE_P02_C7_M2_REVIEW.md). TC-019a mirror corrected and TC-019c daily bounds approved by the owner on 2026-12-08 |
| FR-ZONE-001 | P0-DOC-001 reaction seed and reaction count | P02-T04 | TC-020a–b | Defined. Pre-P02 design verified in R3 |
| FR-TREND-001 | P0-QUANT-001 trend without a setup. P0-QUANT-007 STRONG cap and ADX qualifier | P02-T04 | TC-021a–c | Defined. Pre-P02 design verified in R3 |
| FR-SCEN-001 | P0-QUANT-005 projected bound and horizons. P0-BACKTEST-001 minimum target distance | P02-T04 | TC-022a–c | Defined. Pre-P02 design verified in R3 |
| NFR-QUANT-001 | P0-DOC-001 decimal conversion. Determinism of the bundle | P02-T04 | TC-023a | Defined. Pre-P02 design verified in R3 |
| NFR-PIT-001 | P0-TEST-001 pipeline prefix equivalence with injected look-ahead | P02-T01 to P02-T04 | TC-023b–e and the prefix clauses of TC-015a–b | Defined. Pre-P02 design verified in R3 |

NFR-PIT-001 therefore has Phase 2 cases beside TC-008e and TC-009c–d in Phase 1 and TC-027 at P03-T03. Its primary row retains the end-to-end check. By the owner's decision of 2026-12-08 the design of TC-023b–e is accepted before Phase 2 and its executable evidence is due at each delivered task and at Phase 2 exit.

### Remaining Phase 2 coverage · 2026-12-08

Children added on the owner's instruction for the enumerated items outside the C7 slice. Pre-P02 design verified in the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md). Execution is due at task delivery.

| Requirement | Coverage | Task | Tests |
|---|---|---|---|
| FR-IND-001 | SMA and EMA seeds, diagnostics, golden and death cross | P02-T01 | TC-012c–d |
| FR-IND-002 | RSI zero cases, MACD seed and defaults, stochastic, ROC, short series | P02-T01 | TC-013d–g |
| FR-IND-003 | ATR%, DI and ADX zero cases, Bollinger, rolling volatility, optional volume | P02-T01 | TC-014c–f |
| FR-SWING-001 | Raw fixed pivots, ZigZag candidate vectors and edge inputs | P02-T02 | TC-015e–g |
| FR-IND-004 | Bullish and bearish divergence, negative cases | P02-T02 | TC-016a–c |
| FR-STRUCT-001 | Labels, break confirmation, failed breakout, CHoCH, range breakout, buffer, gap | P02-T02 | TC-017a–f |
| FR-FIB-001 | Hand tables, invalid and optional geometry | P02-T03 | TC-018b–c |
| FR-FIB-002 | Replacement by a larger leg, manual anchors | P02-T03 | TC-019d–e |
| FR-ZONE-001 | Clustering, families, prior periods, empty input | P02-T04 | TC-020c–d |
| FR-TREND-001 | Independent timeframes, short history, boundaries | P02-T04 | TC-021d |
| FR-SCEN-001 | Card content and unavailable cases | P02-T04 | TC-022d |
| NFR-QUANT-001 | Output metadata and dependency handling | P02-T04 | TC-023f |

## Future gates only

| Requirement | Component | Verification and acceptance | Product |
|---|---|---|---|
|V2-ASSET-001|[Multi-asset analysis](MULTI_ASSET_DESIGN.md)|[G2](PRODUCT_ROADMAP.md)|V2|
|V3-VINTAGE-001|[Macro and fundamentals](MACRO_FUNDAMENTAL_DESIGN.md)|[G3](PRODUCT_ROADMAP.md)|V3|
|V4-MODEL-001|[AI market intelligence](AI_INTELLIGENCE_DESIGN.md)|[G4](PRODUCT_ROADMAP.md)|V4|
|V5-AGENT-001|[Agentic investment research](MCP_ARCHITECTURE.md)|[G5](PRODUCT_ROADMAP.md)|V5|

Assign task/test IDs only after separate planning approval. Changes to bundled requirements need a matrix update, an acceptance delta and review.
