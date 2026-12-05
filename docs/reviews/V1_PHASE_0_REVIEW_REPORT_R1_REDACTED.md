# V1 · Phase 0 independent design review · R1 redacted copy

Independent review · 2026-12-05 (Asia/Bangkok) · [Review index](../REVIEW_REPORT.md) · [Documentation index](../INDEX.md)

Reviewer: independent AI reviewer (Claude), acting as architecture, quantitative, data, backtesting, security, QA and governance reviewer. The reviewer did not author any reviewed document. This report is a recommendation to the project owner. It does not approve the G0 gate and does not authorize Phase 1.

**Author-prepared copy for independent confirmation · 2026-12-05.** The project owner authorized this copy. Lines 1 and 7 identify the edition. Lines 200, 201, 210, 211 and 363 omit source values and percentages derived from individual records. The original line numbering, historical verdict and synthetic fixtures are preserved. See the [register](../REVIEW_REPORT.md) for the private original’s digest and the current findings.

## 1. Executive summary

**Verdict: APPROVED WITH CONDITIONS.** No CRITICAL or HIGH finding was identified. 17 MEDIUM, 9 LOW and 3 INFORMATIONAL findings are recorded.

- The package is complete against PLAN §§6, 30 and 31.1. All 13 required Phase 0 deliverables exist, 47 requirement bundles join to 30 tasks and 47 test/acceptance pairs with no orphan identifiers, and all 199 relative links resolve.
- Every documented numerical fixture was recomputed independently and is correct: both Fibonacci tables, all indicator examples, the trend example, the confluence, structure, scenario and backtest ledger examples.
- The data-quality report is accurate. Every figure in it was reproduced from the raw bytes by a separate stdlib parser.
- The temporal design is the strongest part of the package. Event time, availability, receipt, confirmation, decision and cutoff are distinct, snapshots are sealed, and the mandatory truncated-versus-as-of test (TC-027) is specified with a mutation check.
- The weakest part is the set of proposed heuristics that sit on top of the correct formulas. Simulation on synthetic data shows that the default monthly anchor windows leave the Fibonacci slot empty about 90–100% of the time, which makes the monthly trend class `INSUFFICIENT_DATA` by rule. The anchor replacement rule is ambiguous, and its two plausible readings give very different behaviour. The default ZigZag spacing rule can omit an entire price leg.
- The design is heavier than PLAN requires for a single-instrument V1: 39 tables against 22 in PLAN §15, three evaluation modes, four roles with per-principal scoping, and a rights-enforcement subsystem. The V1 operating profile was never declared, so proportionality cannot be judged. This is an owner decision to take before Phase 1 lays the schema foundation.
- No rights-cleared real data source exists for V1. Phase 1 can proceed on synthetic fixtures, but the V1 release gate (PLAN §25) cannot close on current evidence.

Phase 1 (historical data engine) does not depend on the methodology defects. They must be resolved before Phase 2, 3 or 4 as marked on each finding. Seven conditions are attached to the verdict (section 20).

## 2. Review scope

In scope: Phase 0 of V1.0, reviewed against PLAN.md as master specification. Activities performed: full reading of PLAN.md, AGENTS.md, README.md, prompt.md, reviewer.md and all 32 documents under `docs/`, read-only repository and Git inspection, independent parsing of the supplied CSV, independent recomputation of documented fixtures in exact rational arithmetic, a reviewer-written implementation of the documented swing and anchor rules run on synthetic data, and a spot check of the cited third-party terms pages.

Out of scope and not done: implementation, Phase 1 work, changes to any reviewed document, commits or pushes, credentialed or paid provider checks, legal advice, running derived analysis (swings, levels, backtests) on the supplied CSV. The last item respects the project's own rights hold (DATA_SOURCES.md:16).

Files written by this review: this report and `docs/REVIEW_REPORT.md`. Verification scripts were temporary and are not in the repository. Their inputs and outputs are reproduced in section 6 and Appendices A and B so that every result can be re-derived by hand.

Evidence revision: Git `master` has no commits, so the reviewed state is pinned by hash. SHA-256 of the sorted `shasum -a 256` listing of AGENTS.md, README.md and `docs/*.md` (34 files, before this review added files) is `7baded7498142967291f02c21bd3d627fe38bb4f4032e494f452e6f78acb676a`.

## 3. Repository and documentation inventory

| Check | Result |
|---|---|
| Git state | Branch `master`, zero commits, everything untracked. No `.gitignore` |
| Original files | PLAN.md, prompt.md, reviewer.md and the CSV. All four SHA-256 values match PHASE_0_SUMMARY.md:19–24 |
| Phase 0 package | AGENTS.md, README.md and 32 files under `docs/`. Matches the stated count of 34 |
| Source code, tests, migrations, configs | None. Consistent with Phase 0 scope |
| Relative links | 199 found, 0 broken |
| Mermaid blocks | 9 found, as claimed. Inspected by reading. Rendering was **NOT_VERIFIED** by execution |
| PLAN §6 deliverables | Charter, FR, NFR, architecture, development plan, ER diagram, data-flow diagram, methodology, testing strategy, deployment strategy, AGENTS.md, PROGRESS.md, DECISIONS.md all present |
| Deferred by design | API_REFERENCE.md, USER_GUIDE.md, LICENSE, `.gitignore`, `.env.example` (INDEX.md:59, SECURITY.md:18) |

Documents listed in the review brief under other names are covered by equivalents: API reference by API_DESIGN.md, observability and deployment by OBSERVABILITY.md and DEPLOYMENT.md. No missing-filename defect is raised.

One input cited by the package is absent. "The brief" is referenced nine times as a source of scope (for example ACCEPTANCE_CRITERIA.md:9, 12, 27 and PRODUCT_ROADMAP.md:5, 13) but is not in the repository. See P0-REQ-002.

## 4. Requirements coverage

Method: every numbered PLAN section (§§1–31) was walked against REQUIREMENTS.md, the method and design documents, the traceability matrix and the acceptance register.

Verified:

- 47 requirement IDs, all unique. The matrix has the same 47. Each row carries Requirement → Component → Task → Test → Acceptance → Product, which is the required chain.
- 30 task IDs (3 DONE in P00, 27 TODO). The TC ranges in DEVELOPMENT_PLAN.md equal the task/TC joins in the matrix. No task lacks a test. No test lacks a requirement.
- All 22 entities of PLAN §15 are present in the data dictionary. All 26 routes of PLAN §17, all 13 Telegram commands and 12 notification events of §20, all 12 metrics of §16, all seven dashboard pages of §18, and all state enumerations (§9.4, §10.4, §12, §14) are covered.
- PLAN deviations are surfaced as decision records rather than hidden: package and CLI rename (D01), rights hold (D02), workflow order (D08), template-bound AI output (D10), no automatic resend (D11), URL-safe symbol keys (D12).

Weaknesses:

- Requirements are bundles, each inheriting "the enumerated fields, cases and controls of its cited sections" (REQUIREMENTS.md:5). The matrix is a strict one-to-one-to-one mapping. Item-level orphans cannot be detected from it (P0-REQ-001).
- Cross-cutting requirements are mapped to a single late task although they are realized earlier: FR-CLI-001 → P09-T01, NFR-SEC-001 → P05-T03, NFR-QA-001 → P09-T02, NFR-PIT-001 → P03-T03.
- No orphan PLAN item was found by manual walk. No duplicate or conflicting requirement was found. Scope beyond PLAN exists in NFR-RIGHTS-001 (per-destination grants, revocation and purge) and in the multi-principal access model (P0-ARCH-001).
- Several acceptance results are not measurable as written (P0-TEST-002).

## 5. Architecture assessment

A modular monolith with typed service ports, SQLite locally and PostgreSQL in production, is the right shape for V1 (D05). The layering is sound: pure domain calculations with no clock, SQL or network access, application services that own transactions and authorization, and thin HTTP, CLI, dashboard, scheduler and bot adapters (ARCHITECTURE.md:35). Streamlit calls HTTP only. CLI and workers call the same services in process. A future MCP adapter can reuse the query services without a second calculation engine (MCP_ARCHITECTURE.md:16). EXTENSIBILITY.md:27 explicitly forbids empty future schemas and agent runtimes, which is the correct stance.

| Area | Assessment |
|---|---|
| Domain boundaries, service layer, infrastructure separation | Adequate |
| Provider interface, instrument registry, calendar abstraction | Adequate. `series` separates instrument identity from source, basis and session profile, so a different feed never updates an existing series |
| Analysis engines and historical state | Adequate in structure. Heuristic defects in section 6 |
| REST, CLI, dashboard contracts | Adequate. Paging limit conflicts with chart needs (P0-ARCH-002) |
| Scheduler, jobs, notifications | Correct but heavy for V1: leases, fencing tokens, outbox, UNKNOWN delivery state |
| Complexity | **Not proportionate to any declared workload** (P0-ARCH-001) |
| Readability for implementers | Terse telegraphic prose, no glossary, several undefined terms (P0-DOC-001) |

Storage growth is a concrete feasibility concern. `manifest_items` pins every input revision per manifest, including warm-up (DATA_DICTIONARY.md:64). A daily walk-forward over the supplied history that pins its full prefix at each step creates 2,587 × 2,588 / 2 = 3,347,578 item rows per configuration, before weekly and monthly inputs and before the sensitivity grid in BACKTESTING_METHODOLOGY.md:31. The design acknowledges the risk (R10, DATA_DICTIONARY.md:109) but leaves the mitigation unspecified. Because the store is append-only and revision selection is deterministic, a manifest can be defined by series, generation watermark and cutoff plus a digest, without enumerating items.

## 6. Quantitative methodology assessment

### 6.1 Established formulas — verified correct

All values below were recomputed with a reviewer-written scalar implementation in exact rational arithmetic, derived from the prose definitions and not from any project code.

| Method | Document claim | Reviewer result |
|---|---|---|
| Retracement UP 100→150 | 150, 130.90, 119.10, 100 at r = 0, .382, .618, 1 | Exact match |
| Retracement DOWN 150→100 | 100, 119.10, 130.90, 150 | Exact match |
| Extension C + r(B−A) | 170, 200.90 (bullish). 80, 49.10 (bearish) | Exact match |
| Orientation | `B + r(A−B)` equals PLAN §10.1 for both directions at all eight ratios | Confirmed |
| SMA, EMA | SMA3(2,4,6) = 4. EMA3 after appending 10 = 7 | Match |
| Wilder RSI | RSI2(10,12,11) = 66⅔. All gains 100, all losses 0, flat 50 | Match |
| MACD 2/3/2 on 1,2,3,4 | Line 0.5 at bars 3 and 4, signal 0.5, histogram 0. Defaults first valid at 26 and 34 | Match |
| Stochastic, ROC | Raw 75. First valid 14/16/18. ROC 10% | Match |
| ATR | TR = 4, ATR2 = 3, ATR% = 25 | Match |
| +DI, −DI, ADX | DI+ = 100, DI− = 0 at bar 3. ADX = 100 at bar 4 (= 2n) | Match |
| Bollinger, rolling volatility | 1, 3, 5. ln 2 / √2 | Match |
| Trend example | S=1, A=1, M=0, F=−1 → 40, BULLISH | Match |
| Confluence example | Zones [100,102] and [103,103], distance −3, strength 2 | Match |
| Structure examples | UP, penetration, BOS on second close, failed breakout, CHoCH, buffered level 117 | Match |
| Scenario ledger example | Arm, touch, ambiguous, invalidated, sideways midpoint hit | Match |
| Backtest example | 50%, bounds 40–60%, 20%, 20%, mean and median 2, MFE 8, MAE 3, cut points ±0.5 and ±1.5 | Match |
| Aggregation example | (10,15,9,14,NULL) | Match |

The RSI definition was also run on a widely published 14-period teaching series, using closes and expected values recalled by the reviewer. Nineteen consecutive values agreed within 0.07 RSI points. The residual is consistent with rounding in the recalled inputs. This corroborates the seed convention. It is not offered as a formal fixture.

First-valid indices are consistent with the common library convention: ATR and DI at n+1, ADX at 2n, MACD signal at slow + signal − 1.

### 6.2 Proposed heuristics — defects and ambiguities

The documents label these as unvalidated proposals, correctly. None is presented as optimized or statistically validated. The findings concern internal behaviour, not predictive value.

**ZigZag (reviewer implementation, synthetic data).** Both documented acceptance vectors reproduce. Fixed-pivot vectors reproduce. Running the detector on 212 prefixes of a 1,500-bar synthetic series produced zero differences against the full-history run filtered by confirmation index. Swings alternate strictly. No swing is confirmed on or before its extreme bar. Median confirmation lag was 3 bars, maximum 11. The detector is causal and does not repaint.

Two defects follow from the search-start rule `j ≥ max(t, i+m)` (SWING_DETECTION_METHODOLOGY.md:22). See P0-QUANT-003 and Appendix B.

**Anchor policy and trend dependency (reviewer implementation, synthetic data).** 10,000 synthetic daily bars built from 24 intraday steps, aggregated to weekly (5) and monthly (21) bars, driftless and with +0.05% daily drift. Detector ATR14, k=2, m=2. Selection per FIBONACCI_METHODOLOGY.md:29. An incumbent survives window aging and is invalidated by a close at or through A.

| Timeframe and horizon window | Slot empty, amplitude-only replacement | Slot empty, amplitude-or-opposite replacement |
|---|---:|---:|
| 1D short (20) | 8–9% | 53–57% |
| 1D medium (60), default | 1–2% | 31% |
| 1D long (200) | 1% | 25–26% |
| 1W short (13) | 9–32% | 74% |
| 1W medium (26), default | 4–12% | 44–53% |
| 1W long (52) | 0–6% | 38–39% |
| 1M short (6) | 99–100% | 99–100% |
| 1M medium (12), default | 90–94% | 90–94% |
| 1M long (36) | 0–3% | 41–66% |

Under the amplitude-only reading the daily slot is rarely empty, but the incumbent is old: median age since B of 230–600 daily bars, 90th percentile 1,500–2,500 bars, with the close more than one full leg beyond B on 44–68% of active bars. Under the more generous reading the incumbent is fresh (median 9–19 bars) but the slot is empty a quarter to half of the time. The clause that separates the two readings is one sentence (FIBONACCI_METHODOLOGY.md:46). See P0-QUANT-001 and P0-QUANT-002.

These figures come from a random walk and from the reviewer's reading of ambiguous prose. They show how the rules behave. They say nothing about gold.

**Trend score lattice.** S takes three values and A, M, F five each, giving 375 combinations: 26 STRONG_BULLISH, 100 BULLISH, 123 SIDEWAYS, 100 BEARISH, 26 STRONG_BEARISH. With S = 0 (RANGE or TRANSITION) the score reaches 65, so a STRONG class is reachable without a structural trend. With S = −1 the score still reaches +20 in three combinations. ADX is published but does not enter any class or strength value (P0-QUANT-007).

**Crossing rule.** "Previous spread ≤ 0 and current > 0" (ANALYSIS_METHODOLOGY.md:23) emits two UP events with no DOWN between them on spreads −1, 1, 0, 1, and an UP event on 1, 0, 1 although the spread was never negative (P0-QUANT-006).

**Scenario availability.** Cards require a strict resistance zone above the close (MARKET_STRUCTURE_METHODOLOGY.md:29). At a record close the only possible source is an extension level from an active ABC setup. In the supplied file 95 of 2,337 sessions after the first 250 bars close above every earlier High in the file, including 23 of 259 in 2024 and 33 of 259 in 2025 (P0-QUANT-005).

### 6.3 Coverage of the 24 review items

| Items | Status |
|---|---|
| 1–2 Retracement and extension formulas | Verified correct |
| 3 Anchor selection | Defined. Defects P0-QUANT-001, 002 |
| 4–7 Swing detection, confirmation time, ATR ZigZag, candidate vs confirmed | Causal and non-repainting. Defects P0-QUANT-003, 008 |
| 8–10 Structure, HH/HL/LH/LL, BOS/CHoCH | Defined with explicit predicates. Examples verified |
| 11–12 Support/resistance, confluence | Defined. Family-based strength prevents correlated inflation. Several undefined terms (P0-DOC-001) |
| 13–19 SMA, EMA, RSI, MACD, ATR, ADX/DI, Bollinger, momentum, volatility | Verified correct. Fixtures too weak to catch wrong recursion (P0-QUANT-004) |
| 20–21 Multi-timeframe, trend score | Defined. Defects P0-QUANT-001, 007 |
| 22–24 Scenarios, targets, invalidation | Defined conservatively. Defects P0-QUANT-005, P0-BACKTEST-001, P0-TEMPORAL-001 |

## 7. Temporal integrity assessment

| Required distinction | Where defined | Assessment |
|---|---|---|
| Market observation time | `session_start` / `session_end` (DATA_DICTIONARY.md:9) | Adequate |
| Session close | Session profile close rule, canonical UTC end (DATA_SOURCES.md:50) | Adequate. Actual close for the CSV unknown (D03) |
| Data availability | `available_at` = max(session end, publication, durable receipt) | Adequate and conservative |
| Ingestion | `imported_at`, `recorded_at`, generation watermark | Adequate |
| Swing occurrence vs confirmation | Extreme bar vs confirmation bar and knowledge time (SWING_DETECTION_METHODOLOGY.md:9) | Adequate. Verified causal by simulation |
| Analysis time vs data cutoff | Run decision and publication times, manifest cutoff | Adequate |
| Data revision | Append-only revisions with `revision_no` and availability | Adequate |

Controls present: completed bars only, partial periods excluded from weekly and monthly aggregates, confirmed swings never retracted, break levels frozen at bar open, targets scored only on bars that start after the decision is available, same-bar target and invalidation marked AMBIGUOUS, sealed snapshots with digests, corrections on a new branch without rewriting prior forecasts, three separately labeled cohorts (live, strict replay, reconstruction).

As-of reconstruction is honest about its limit. A file received today cannot prove what was known earlier, so strict replay before first receipt returns nothing and dated history is available only as labeled reconstruction (BACKTESTING_METHODOLOGY.md:23).

No look-ahead path was found in the documented rules.

Two issues:

- The rule that a delayed batch may arm a target "no earlier than publication of the batch decision" (ARCHITECTURE.md:90, 113) treats system processing time as market time for predicates that were frozen and published earlier. With manual CSV uploads this leaves live-mode outcomes almost empty (P0-TEMPORAL-001).
- The finality rule for the last row of a date-only file is not stated (P0-DATA-002).

## 8. Market data and database assessment

### 8.1 Independent dataset inspection

Parsed with the Python standard library only (`csv`, `decimal`), strict mode, `utf-8-sig`, without pandas.

| Documented item | Reviewer result |
|---|---|
| Size 177,158 bytes, SHA-256 `7f58fe19…d0a243` | Match |
| UTF-8 BOM, quoted comma-separated, no trailing newline | Match. LF line endings |
| Header `Date, Price, Open, High, Low, Vol., Change %` | Match |
| 2,587 data rows, seven fields each | Match |
| Strictly descending, 2026-12-04 to 2016-12-01, unique dates | Match |
| Number format (comma groups, two decimals), percent format | Match, zero malformed |
| Volume empty in all rows | Match |
| OHLC ordering violations | 0. Match |
| Zero-range rows | 1, file line 177, 2026-04-03. Match |
| Minimum Low, maximum High, latest row | Match the private report |
| Largest reported change | [Value withheld.] Match |
| Change % recomputation | 2,586 comparisons, 40 above 0.005 pp, none above 0.01 pp. [Maximum discrepancy withheld.] Match |
| Weekday labels 2,612, absent 25, weekend rows 0 | Match |
| Calendar-day strides 1/2/3/4 | 2,059 / 5 / 502 / 20. Match |
| Rows per year | Match for all 11 years |
| Calendar months represented | 121. Match |

Additional reviewer observations:

- All 25 absent weekdays fall on New Year's Day, Good Friday or Christmas Day, or their weekday observance. None is unexplained.
- Four holiday-dated rows are present: 2018-12-25, 2025-12-25, 2026-01-01 and 2026-04-03. [Range percentages withheld.] The zero-range row is Good Friday 2026. The source is inconsistent about holiday rows.
- Open equals the previous close at the median. [Opening-gap statistics withheld.]
- 523 ISO weeks are represented.
- If the 25 absences are not approved as closed sessions, the continuity rule (ANALYSIS_METHODOLOGY.md:9) splits history into 26 runs, of which only one reaches 200 bars. SMA200 and EMA200 would then be unavailable for all but the final 425 sessions (P0-DATA-001).

### 8.2 Database design

| Aspect | Assessment |
|---|---|
| Primary keys, unique constraints | Stated per table. Natural keys cover idempotency: `U(series_id,timeframe,timestamp)`, `U(bar_id,revision_no)`, `U(series_id,request_digest)` |
| Foreign keys | Stated in prose with composite checks. Deletion rules not specified |
| Indexes | Listed for the main access paths (DATA_DICTIONARY.md:109) |
| Transactions, idempotent import | Single transaction per import, identical retry returns the original receipt with zero writes |
| Revisions and provenance | Append-only revisions, withdrawals, A→B→A corrections allowed, first availability retained |
| Snapshot immutability | Sealed payload and digest, triggers and restricted roles, direct-SQL mutation tests planned |
| Migrations | Alembic expand/backfill/verify/contract, dual-engine tests |
| SQLite and PostgreSQL | Decimal text in SQLite and NUMERIC in PostgreSQL. Workable. Scaled integers would be exact, sortable and identical on both engines |
| Backup, retention | Proposed nightly backup, RPO 24 h, RTO 4 h, quarterly restore test |
| Spot vs futures | Separate series per source and basis. Futures substitution prohibited and tested (TC-005) |

Gaps: the dictionary is a logical outline. It gives one prose row per table and no column-level definitions, and it does not say which tables Phase 1 creates. The cardinality of `indicator_values` is ambiguous, and snapshots are stored both as a sealed payload and as normalized child rows without naming the source of truth (P0-DATA-003).

## 9. Continuous analysis assessment

| Requirement | Assessment |
|---|---|
| Previous snapshots immutable | Yes. Sealed, digested, mutation-tested |
| Previous anchors traceable | Yes. Setups reference swing IDs, successors link to predecessors |
| Active setup not replaced on each update | Yes. New sessions alone never replace anchors |
| Lifecycle transitions defined | Yes for states. Replacement criteria ambiguous (P0-QUANT-002) |
| Previous scenarios retained | Yes. Stable issue IDs survive setup replacement |
| Targets evaluated only after creation and availability | Yes |
| Touch vs close-confirmed | Yes. Separate events |
| Expiry defined | Yes. After the H-th eligible session |
| Same-bar target and invalidation | AMBIGUOUS, regardless of close |
| Reproducible from original revision and method version | Yes. Manifest, config hash, engine and method versions |
| New vs previous comparison | Yes. Field list matches PLAN §14 |

Year-end workflow (ARCHITECTURE.md:109–115). Importing an updated December 2026 file preserves snapshot S0 and its digest, appends revisions for changed rows only, evaluates intervening sessions and produces a new snapshot S1 with its own ID and manifest. No future price is assumed. The walkthrough is correct and consistent with the lifecycle rules.

One material consequence is understated. All cards are issued in WAITING state and need two later closes to arm. Under D08 a live batch cannot arm before the batch is processed. S0 is dated 2026-12-04. A year-end file would add about 18 sessions. Activation and confirmation inside those sessions would be recognised only at upload, so the live record would show targets as unarmed or expired, and the meaningful evaluation would appear only in the separately labeled reconstruction. PLAN §25 requires that "previous targets are evaluated". The owner should decide whether that is acceptable (P0-TEMPORAL-001).

## 10. Backtesting assessment

| Aspect | Assessment |
|---|---|
| Walk-forward, point-in-time access | Sequential replay with knowledge-time filter. Adequate |
| Chronological splits | 60/20/20 by session, expanding window inside development. Adequate |
| Out-of-sample discipline | Test opened once, fresh holdout required after revision. Adequate |
| Purging | Origins whose label window crosses a fold boundary are removed, H sessions of separation. Adequate |
| Sensitivity | Predeclared neighbours of each default. Adequate |
| Baselines | Always-up, last-H direction, no-change trend, fixed ±1 ATR target. Incomplete (P0-BACKTEST-001, 002) |
| Revisions | First accepted final revision scored, corrected results only in a labeled replay. Adequate |
| Intrabar ambiguity | Counted, bounded both ways. Adequate |
| Uncertainty | Paired moving-block bootstrap, block ≥ H, omitted below 10 blocks. Adequate |
| Strategy performance | Disabled pending an execution specification. Analytical hit rates are explicitly not investment returns. Adequate |

All twelve metrics have explicit numerators and populations (BACKTESTING_METHODOLOGY.md:39–50). The ledger identity N = h + i + e + a holds in the worked example.

Statistical concerns:

- Hit rate is dominated by target distance, and targets have no minimum distance. On a driftless synthetic walk the probability of touching an upward target within 20 sessions was 96.5% at 0.05 ATR, 74.1% at 1 ATR, 52.6% at 2 ATR and 36.1% at 3 ATR. The sideways target is the range midpoint, which can be arbitrarily close to the confirmation close (P0-BACKTEST-001).
- For the five-class trend metric, a constant SIDEWAYS forecast matched 51.6% of realised labels on the same synthetic walk, and STRONG labels occurred 4.0% of the time. None of the listed baselines is a class-prior baseline (P0-BACKTEST-002).
- Sample size on the supplied history: 1,552 / 517 / 518 sessions. The test fold holds 25 blocks at H = 20 and 8 at H = 60, so H = 60 intervals will be omitted by the design's own rule. About 24 monthly origins fall in the test fold. Daily cards issued on consecutive days against unchanged zones are near duplicates (P0-BACKTEST-003).

## 11. Product roadmap and extensibility assessment

| Release | Assessment |
|---|---|
| V1 | Architecture can deliver the approved scope. Delivery risk is complexity and the data-rights hold, not missing capability |
| V2 multi-asset | Instrument, series, session profile, units, adjustment and capability flags are the right seams. Corporate actions, adjusted series and FX conversion are deferred to V2 design. The 1M month/minute code clash is noted (MULTI_ASSET_DESIGN.md:7) |
| V3 macro and fundamentals | Knowledge-time filter and vintage selection generalise directly. Separate typed records and clocks are specified |
| V4 intelligence | Evidence references, model registry and "model availability precedes any strict prediction" are stated. No V1 impact |
| V5 agentic research | Thin MCP adapter over query services, per-tool grants inside services, no order operations. Portfolio inputs read-only |

No future feature is implemented or scaffolded. No V1 calculation depends on an asset-specific assumption apart from the positive-price domain check, which is flagged. The roadmap includes items that are not in PLAN §31 (ETFs, an additional commodity, issuer analysis, forecasting, portfolio risk). They come from the absent brief (P0-ROADMAP-001, P0-REQ-002).

## 12. AI architecture assessment

| Requirement | Assessment |
|---|---|
| Deterministic calculations outside the LLM | Yes |
| Claims grounded in verified data | Yes. Typed claims with evidence paths |
| Numerical statements validated | Yes. Numbers and dates rendered server-side from references. Arbitrary numeric prose rejected, including spelled-out numbers |
| Unsupported values rejected or flagged | Yes. Fallback on invalid output |
| Prompts and model configuration versioned | Yes. Six prompt types |
| Reports reference snapshots | Yes. Reverse lookup keeps the snapshot immutable |
| Works without an API key | Yes. Deterministic templates |
| Deterministic fallback | Yes |
| External text untrusted, no tools, SQL or shell | Yes |
| Estimates vs interpretation separated | Yes |

The control is stronger than PLAN requires. Its cost is that the model selects and orders pre-written claim templates (D10). The boundary between template text and model text, validation of qualitative claims, the size of the bilingual catalog and the scope of chat are not specified (P0-AI-001). This does not affect Phase 1.

## 13. Security and operational assessment

The threat table in SECURITY.md covers every item of PLAN §23: environment secrets, key authentication, administrative authorization, input validation, upload limits, safe file handling, parameterized SQL, restricted CORS, rate limiting, structured logging without secrets, health and readiness probes, backup and restore, timeouts, dependency scanning, non-root containers and no public database port. Each control has a negative test. Scheduler locking, notification deduplication and delivery reconciliation are specified.

Issues:

- No ignore rules exist while the restricted CSV and a private report containing source values sit in an untracked tree with zero commits (P0-SEC-001). This is the only security item that needs action now.
- The access model (four permission levels, per-principal scoping of every lookup, signed cursors, CSRF handling, per-principal quotas) is sized for a multi-user service. PLAN §23 asks for API-key authentication and authorization for administrative operations (P0-ARCH-001).
- Operational targets are proposals without an owner-declared workload (D15).

Licensing and external dependencies. The cited terms pages were fetched on 2026-12-05. The Investing.com terms, section 10, limit use to personal use, forbid automated extraction and forbid copying or redistribution without prior written consent. No clause was found that expressly permits keeping downloaded history for local analysis. Section 14 was available only in summarised form and is NOT_VERIFIED verbatim. The Twelve Data free plan (8 credits per minute, 800 per day), the $29 monthly entry plan and the storage, commercial-use and redistribution limits in its terms were confirmed. The Alpha Vantage limit of 25 requests per day was confirmed. The existence and shape of Alpha Vantage gold spot history endpoints is NOT_VERIFIED. The author's hold (D02) is a defensible conservative reading. Whether personal local use is acceptable is a legal and risk decision for the owner, not for this review (P0-DATA-004).

## 14. Testing strategy assessment

| Required coverage | Planned case | Assessment |
|---|---|---|
| Mathematical reference values | TC-012–014, TC-018 | Planned. Documented fixtures too weak for recursive indicators (P0-QUANT-004) |
| Warm-up and first-valid index | TC-012–014 | Adequate |
| Swing confirmation and stability | TC-015 | Adequate. Verified feasible by reviewer simulation |
| As-of equivalence | TC-027 | Adequate at Phase 3. Missing at Phase 2 (P0-TEST-001) |
| Import idempotency, revisions | TC-008 | Adequate |
| Setup lifecycle | TC-019 | Adequate once P0-QUANT-002 is resolved |
| Snapshot immutability | TC-024 | Adequate, includes direct SQL |
| Target evaluation, ambiguity | TC-025 | Adequate |
| Backtest reproducibility | TC-028–030 | Adequate |
| Database constraints | TC-006 | Adequate |
| API integration | TC-031–033 | Adequate |
| AI output validation | TC-036–037 | Adequate |
| Security, deployment | TC-033, TC-042–044 | Adequate |

The mandatory look-ahead test is present and well specified (TESTING_STRATEGY.md:23–28). It compares a physically truncated archive with an as-of query on the full archive, at instants before, at and after a pivot confirmation, period close, publication delay and correction. It then switches deliberately to event-time-only filtering and requires the fixture to fail, which shows the test can detect a wrong implementation.

The strategy assigns the derivation of reference rows to the reviewer (TESTING_STRATEGY.md:21). Appendix A supplies them.

Test feasibility is assessed here. No production test exists or was executed, and none is required in Phase 0.

## 15. Review findings

Format per finding: affected document and location, related requirement, task and product version, description, evidence, expected design, impact, root cause, recommended correction, acceptance criteria, verification test, blocking status, status. All findings have status OPEN unless noted. "Blocks" names the earliest point by which the finding must be resolved. No finding blocks the G0 decision by severity.

### P0-SEC-001 · MEDIUM · Security

- **Affected:** repository root, SECURITY.md:18, README.md:16, DATA_QUALITY_REPORT.md, INDEX.md:31.
- **Requirement / task / version:** NFR-SEC-001, NFR-RIGHTS-001 / P01-T01 / V1.
- **Description:** No `.gitignore` exists. The restricted CSV under `data/raw/` and a private report containing source values under `docs/` are untracked in a repository with zero commits. Ignore rules are deferred to Phase 1.
- **Evidence:** `git status` shows `data/` and `docs/` untracked. No `.gitignore` file. DATA_QUALITY_REPORT.md:11 states the report includes source values. The report sits beside 31 documents that are meant to be committed.
- **Expected:** A technical control prevents restricted material from entering the first commit.
- **Impact:** A routine `git add docs` or `git add .` on the Phase 0 package would commit restricted values. A later push would publish them.
- **Root cause:** Ignore rules were classified as project scaffolding and deferred.
- **Recommended correction:** Before any commit, add ignore rules for `data/raw/`, database files, `.env` and the private report, or move the private report outside `docs/`. Treat this as the first action of P01-T01 or as an owner-authorized Phase 0 correction.
- **Acceptance criteria:** `git status --ignored` lists the CSV and the private report as ignored. `git add -A --dry-run` lists neither.
- **Verification test:** Run both commands on a clean clone state and record the output.
- **Blocking status:** Blocks the first commit.

### P0-DATA-001 · MEDIUM · Market data

- **Affected:** DATA_QUALITY_REPORT.md:48–64, DATA_SOURCES.md:52, ANALYSIS_METHODOLOGY.md:9, DECISIONS.md:15 (D03).
- **Requirement / task / version:** FR-DATA-001, FR-DATA-004, FR-RELEASE-001 / P01-T03, P09-T03 / V1.
- **Description:** The session exception list for the supplied history is unresolved, and the continuity rule makes most long-window indicators unavailable until it is.
- **Evidence:** Reviewer classification: 9 of 25 absent weekdays are Good Friday, 8 New Year's Day (observed), 8 Christmas Day (observed), none unexplained. Four holiday-dated rows are present. [Range percentages withheld.] Without an approved exception list the 25 absences split history into 26 runs, one of which reaches 200 bars.
- **Expected:** A reviewed exception list and a rule for holiday prints exist before the file is used.
- **Impact:** SMA200 and EMA200 unavailable for all but the last 425 sessions. Weeks and months containing an absence never finalize.
- **Root cause:** The source carries no calendar. D03 is still a proposal.
- **Recommended correction:** Data lead proposes the 25 dates as closed sessions and a disposition for the four holiday prints (keep and flag, or exclude), with the evidence above. Owner approves. Record as a versioned session profile.
- **Acceptance criteria:** Profile lists each exception with a reason. Re-running coverage yields zero unexplained gaps and the expected number of final weekly and monthly bars.
- **Verification test:** Coverage test that fails on any weekday absence not in the profile and on any row dated on a listed closure without a disposition.
- **Blocking status:** Blocks actual-file ingestion. Does not block Phase 1 on synthetic data.

### P0-DATA-002 · MEDIUM · Temporal integrity, market data

- **Affected:** DATA_SOURCES.md:44, 52. DATA_DICTIONARY.md:10.
- **Requirement / task / version:** FR-DATA-002, FR-DATA-003, NFR-PIT-001 / P01-T02 / V1.
- **Description:** The rule that decides whether the newest row of a date-only file is final or partial is not stated. The file has no finality flag.
- **Evidence:** DATA_SOURCES.md:44 says unknown finality "stays in staging or an explicitly assumed research series". Line 52 defines the reconstruction session as UTC midnight to midnight with availability at the end, but does not relate receipt time to finality.
- **Expected:** A deterministic rule, for example: a row is final only if receipt time is at or after the profile's session end plus grace, otherwise it is stored as a partial revision and excluded from completed-bar analysis.
- **Impact:** A file downloaded during a session would otherwise enter analysis as a completed bar. The year-end upload is the obvious case.
- **Root cause:** Finality is specified for provider feeds and for strict mode, not for the manual file path.
- **Recommended correction:** State the rule in DATA_SOURCES.md and add the case to TC-007 and TC-008.
- **Acceptance criteria:** Importing a file whose last label ends after receipt time yields one partial revision. Re-importing after the session end yields a final revision. No analysis consumes the partial.
- **Verification test:** Frozen-clock import test with receipt before and after session end.
- **Blocking status:** Blocks P01-T02.

### P0-DATA-003 · MEDIUM · Database design

- **Affected:** DATA_DICTIONARY.md:46–105, DEVELOPMENT_PLAN.md:31.
- **Requirement / task / version:** NFR-DB-001, FR-HIST-001 / P01-T01, P03-T01 / V1.
- **Description:** The dictionary is a logical outline. It has no column-level definitions, no deletion rules, and no statement of which tables Phase 1 creates. Two storage semantics are ambiguous.
- **Evidence:** Each table is one prose row. `indicator_values` is keyed by `(snapshot_id, revision_id, indicator, field, parameter_hash)` (line 77) without stating whether a snapshot stores one value per indicator or one per bar. Snapshots hold a "sealed payload" (line 74) and normalized child rows (lines 77–89) with no declared source of truth. P01-T01 delivers "DB migrations" without a table list.
- **Expected:** Column name, type, nullability, key role and meaning for each table in the phase about to be built, and an explicit table list per phase.
- **Impact:** The implementer must invent the physical schema. One per-bar reading of `indicator_values` multiplies storage by the history length for every snapshot.
- **Root cause:** Density was preferred to completeness in the dictionary.
- **Recommended correction:** Add column-level tables for the Phase 1 set (instruments, session profiles, series, imports, quality issues, bars, revisions, aggregate inputs and, if kept, manifests). State cardinality and source of truth for snapshot content before Phase 3.
- **Acceptance criteria:** Every Phase 1 column appears in the dictionary with type and nullability. Migration and dictionary agree in an automated comparison.
- **Verification test:** Schema reflection test that diffs migrated tables against the dictionary.
- **Blocking status:** Blocks P01-T01 migrations. Snapshot part blocks P03-T01.

### P0-ARCH-001 · MEDIUM · Architecture, proportionality

- **Affected:** DATA_DICTIONARY.md (39 tables), ARCHITECTURE.md:86–93, SECURITY.md:9–16, DATA_SOURCES.md:13–20, DECISIONS.md:27 (D15).
- **Requirement / task / version:** NFR-RIGHTS-001, NFR-SEC-001, NFR-OPS-001, NFR-PERF-001 / P01-T01 onward / V1.
- **Description:** The design is sized for a multi-user, multi-source service, but no V1 operating profile was ever declared. Proportionality cannot be judged, and Phase 1 lays the foundation.
- **Evidence:** 39 tables against 22 in PLAN §15. Three evaluation modes with streams, branches, lineages, continuity segments and generations. Leases with fencing tokens and an outbox. Four permission levels with per-principal scoping, signed cursors and per-principal quotas. A rights subsystem with per-destination grants, immediate revocation, governed purge across backups and tombstones. `manifest_items` grows by 3,347,578 rows per daily walk-forward configuration. D15 records the workload as unspecified. The data set is 2,587 rows for one instrument.
- **Expected:** A declared V1 profile (users, deployment, data sources, upload cadence), with each mechanism marked required for V1 or deferred behind a stated trigger.
- **Impact:** Longer and riskier delivery, more surface to test, and rework if the owner later chooses a simpler V1.
- **Root cause:** Requirements from the absent brief and a conservative reading of rights were designed in without a workload to bound them.
- **Recommended correction:** Owner declares the V1 profile. Author then classifies each mechanism as V1-required or deferred. Candidates to simplify if V1 is single-owner and local-first: manifest by watermark and digest in place of item rows, a single admin key plus read key, per-series destination flags in place of a grants engine, inline jobs locally.
- **Acceptance criteria:** A decision record lists the profile and the disposition of each mechanism. The Phase 1 table list reflects it.
- **Verification test:** Review of the decision record against the Phase 1 migration.
- **Blocking status:** Owner decision required at G0, before P01-T01.

### P0-DOC-001 · MEDIUM · Documentation, implementability

- **Affected:** all method and design documents. Examples: SWING_DETECTION_METHODOLOGY.md:22, FIBONACCI_METHODOLOGY.md:29, 46, MARKET_STRUCTURE_METHODOLOGY.md:19, 23, DATA_DICTIONARY.md:48, ANALYSIS_METHODOLOGY.md:13.
- **Requirement / task / version:** NFR-DOC-001, NFR-QUANT-001 / all / V1.
- **Description:** There is no glossary, and normative rules are written as compressed noun phrases. Several cannot be implemented without guessing.
- **Evidence:** Undefined or overloaded terms: stream, lineage, branch, continuity segment, generation, vintage, slot, card, obligation, bundle, overlay, cohort, seed origin, state origin. Ambiguous rules: "price strictly beyond the last confirmed price in the intended direction" (which bar price), "Filter against known invalidations", "a newer B aligned to a newly confirmed opposite structure on that step", "an isolated strict 2-left/2-right pivot whose close two bars later is at least one pivot ATR away inward", the reaction-count sentence at MARKET_STRUCTURE_METHODOLOGY.md:23, "Encode absent dimensions of unique keys with explicit scope tokens or nonnullable digests", "convert finite statistical boundaries by round-trip text". Section 6.2 shows that one of these changes results by tens of percentage points.
- **Expected:** One definition per term and pseudocode or a worked example per ambiguous rule.
- **Impact:** Two implementers would build different engines from the same text. Fixtures cannot be written for an undefined rule.
- **Root cause:** A terse house style applied to normative content.
- **Recommended correction:** Add a glossary. Rewrite each listed rule as numbered steps with one worked example. Do the Phase 1 terms first.
- **Acceptance criteria:** Every listed term is defined once. Every listed rule has a hand-checkable example that a second reader reproduces.
- **Verification test:** Independent re-implementation of two rules from text alone, compared on a shared fixture.
- **Blocking status:** Phase 1 terms block P01. Remainder blocks P02.

### P0-REQ-001 · MEDIUM · Requirements and traceability

- **Affected:** REQUIREMENTS.md:5, REQUIREMENTS_TRACEABILITY.md:7, 37, 43, 51, 54, ACCEPTANCE_CRITERIA.md:22, DEVELOPMENT_PLAN.md.
- **Requirement / task / version:** all bundles, notably FR-CLI-001, NFR-SEC-001, NFR-QA-001, NFR-PIT-001, FR-BOT-001 / all / V1.
- **Description:** Traceability is complete at bundle level and blind below it. Tasks are coarse.
- **Evidence:** 47 bundles map one-to-one to 47 tests and 47 criteria. FR-BOT-001 alone covers 13 commands, 12 event types and five delivery mechanisms under one test. Coverage of enumerated items rests on the sentence "exercise every enumerated item of the referenced design". Requirements realized across phases map to one late task: CLI to P09-T01, security to P05-T03, CI to P09-T02, point-in-time to P03-T03. V1 is 27 implementation tasks, each one line.
- **Expected:** Enumerated PLAN items are individually checkable, and each task that realizes part of a requirement is named.
- **Impact:** An omitted command, event or field would not show as a gap. Task status carries little information.
- **Root cause:** The register was built to join cleanly rather than derived item by item.
- **Recommended correction:** Keep the bundles. Add a per-bundle checklist of enumerated PLAN items, and list contributing tasks per requirement. Split tasks to deliverables a reviewer can accept individually. Do this for the phase about to start, not for all of V1 at once.
- **Acceptance criteria:** For Phase 1 bundles, every PLAN §7–8 item appears in a checklist with a test reference. No Phase 1 task has more than one independently testable deliverable.
- **Verification test:** Scripted check that every checklist item cites an existing test ID.
- **Blocking status:** Phase 1 slice blocks P01. Later slices block their phases.

### P0-REQ-002 · MEDIUM · Requirements governance

- **Affected:** ACCEPTANCE_CRITERIA.md:9, 12, 27. PRODUCT_ROADMAP.md:5, 13. DECISIONS.md:13, 26. DEVELOPMENT_PLAN.md:5.
- **Requirement / task / version:** GOV-002, GOV-003 / P00-T02, P00-T03 / V1–V5.
- **Description:** "The brief" is cited as a source of scope and as the object of acceptance test TC-002, but it is not in the repository.
- **Evidence:** Nine occurrences of the word across the package. No file with that name or content. TC-002 requires walking designs "against brief §§5–14". Roadmap items beyond PLAN §31 are attributed to it.
- **Expected:** Every cited requirements source is preserved with the project.
- **Impact:** The brief-related part of TC-002 is NOT_VERIFIED. Future agents cannot trace the expanded V2–V5 scope or the alias convention.
- **Root cause:** The brief was a session input and was not saved.
- **Recommended correction:** Owner adds the brief to the repository with its hash, or the author removes the references and rebases the affected statements on PLAN.
- **Acceptance criteria:** Either the file exists and is indexed, or a search for the term returns no normative reference.
- **Verification test:** Link and term check.
- **Blocking status:** Resolve at G0.

### P0-QUANT-001 · MEDIUM · Quantitative methodology

- **Affected:** ANALYSIS_METHODOLOGY.md:47–48, FIBONACCI_METHODOLOGY.md:29.
- **Requirement / task / version:** FR-TREND-001, FR-FIB-002 / P02-T03, P02-T04 / V1.
- **Description:** The trend class requires component F, and F requires an active Fibonacci setup. When the slot is empty the class is `INSUFFICIENT_DATA`. The default monthly windows almost never yield a setup.
- **Evidence:** "Require all positively weighted components… Missing input → INSUFFICIENT_DATA, no score." Simulation in section 6.2: monthly medium window (12 bars, the default horizon) empty 90–94% of bars, monthly short 99–100%, weekly short 9–32% or more. Monthly swings were about 13–17 bars apart, so two adjacent confirmed swings inside 6 or 12 bars are rare. The supplied file has about 120 monthly bars.
- **Expected:** PLAN §12 requires a monthly class. `INSUFFICIENT_DATA` should mean insufficient history, not the absence of an optional overlay.
- **Impact:** The monthly trend, and often the weekly, would be unavailable most of the time under defaults.
- **Root cause:** Window lengths were chosen per timeframe without checking them against the detector's swing spacing, and F was made mandatory.
- **Recommended correction:** Either define F when no setup is active (for example use the zone term alone, or renormalize weights over available components with an explicit flag), or size windows from expected swing spacing. Report the reason separately from insufficient history.
- **Acceptance criteria:** On the synthetic generator described in Appendix B, the default-horizon trend class is available on at least an owner-approved share of monthly bars after warm-up. A missing setup never yields `INSUFFICIENT_DATA`.
- **Verification test:** Property test measuring class availability by timeframe and horizon on seeded synthetic series.
- **Blocking status:** Blocks P02-T03 and P02-T04.

### P0-QUANT-002 · MEDIUM · Quantitative methodology

- **Affected:** FIBONACCI_METHODOLOGY.md:46.
- **Requirement / task / version:** FR-FIB-002 / P02-T03 / V1.
- **Description:** The replacement rule is ambiguous, and each reading has a serious side effect. There is no transition for a setup whose leg has been exceeded.
- **Evidence:** The rule allows replacement "with a newer B and strictly higher normalized amplitude, or a newer B aligned to a newly confirmed opposite structure on that step". With the first clause only, the daily incumbent had a median age of 230–600 bars and the close lay more than one leg beyond B on 44–68% of active bars. With a generous reading of the second clause the incumbent was fresh but the daily slot was empty 25–57% of the time. "An incumbent survives window aging" removes any time bound.
- **Expected:** One unambiguous rule, with a bounded lifetime or an explicit completed state.
- **Impact:** Either a stale grid far from price, or frequent empty slots that also disable the trend class (P0-QUANT-001).
- **Root cause:** Stability was prioritised and the release condition was left informal.
- **Recommended correction:** Define the opposite-structure clause as explicit predicates. Add a terminal state for an exhausted setup, for example a close beyond B by a configured multiple of the leg, or a newly confirmed swing beyond B. State what the slot shows while empty.
- **Acceptance criteria:** Two independent implementations select the same setups on a shared synthetic fixture. Incumbent age and empty share on the reference generator are within owner-approved bounds.
- **Verification test:** Lifecycle fixture covering each transition, plus the property test above.
- **Blocking status:** Blocks P02-T03.

### P0-QUANT-003 · MEDIUM · Quantitative methodology

- **Affected:** SWING_DETECTION_METHODOLOGY.md:19–23.
- **Requirement / task / version:** FR-SWING-001 / P02-T02 / V1.
- **Description:** After a confirmation at bar t of an extreme at bar i, the next search starts at `max(t, i+m)` and skipped bars are never recovered. Known bars are discarded although using them would not be look-ahead.
- **Evidence:** Appendix B, counterexample A: the recorded low is 104 while the leg's lowest low, already known at confirmation, is 100. Counterexample B, default m = 2: a low is confirmed one bar after its extreme, price then falls 21% below it, and neither the intervening high nor the trough at 79 is ever recorded. With m = 1 the same data yields all four swings. The eligibility clause "price strictly beyond the last confirmed price" is also ambiguous.
- **Expected:** A confirmed swing is the extreme of its leg among bars known at confirmation, and no leg is dropped.
- **Impact:** Anchors, structure labels and divergences computed from non-extreme or missing swings.
- **Root cause:** The spacing rule is applied to the search start, not to the acceptance of a candidate.
- **Recommended correction:** Start the opposite search at i+1 over bars already known, and apply minimum spacing as an acceptance test on the candidate. Remove or define the eligibility clause. Keep close-based confirmation.
- **Acceptance criteria:** On both counterexamples the swing list contains the true extremes. Prefix equivalence still holds on every prefix.
- **Verification test:** Add Appendix B vectors to TC-015.
- **Blocking status:** Blocks P02-T02.

### P0-QUANT-004 · MEDIUM · Quantitative methodology, testing

- **Affected:** ANALYSIS_METHODOLOGY.md:24, 25, 28, 29. TESTING_STRATEGY.md:21.
- **Requirement / task / version:** FR-IND-002, FR-IND-003 / P02-T01 / V1.
- **Description:** The documented RSI, ATR, ADX and MACD-signal examples stop at the seed. They cannot detect a wrong smoothing recursion or a wrong directional-movement rule.
- **Evidence:** RSI2 on 10, 12, 11 gives 66⅔ under Wilder smoothing and also under a rolling-mean variant. The ADX example has only upward bars, so −DM, inside bars and outside bars are never exercised. The strategy requires at least two smoothing updates and assigns the rows to the reviewer.
- **Expected:** Fixtures that separate a correct implementation from the common wrong ones.
- **Impact:** An incorrect indicator could pass the documented acceptance vectors.
- **Root cause:** Examples were chosen for brevity.
- **Recommended correction:** Adopt the fixtures in Appendix A, or equivalent ones derived independently, into the method document and TC-013 and TC-014.
- **Acceptance criteria:** Each fixture has at least two post-seed updates. A rolling-mean RSI and an EMA-alpha Wilder variant both fail.
- **Verification test:** Mutation test with the two wrong variants.
- **Blocking status:** Blocks P02-T01.

### P0-QUANT-005 · MEDIUM · Quantitative methodology

- **Affected:** MARKET_STRUCTURE_METHODOLOGY.md:29, 37, 43.
- **Requirement / task / version:** FR-SCEN-001 / P02-T04 / V1.
- **Description:** Scenario cards are unavailable when no strict zone exists on one side of the close, and one default horizon is applied to all timeframes.
- **Evidence:** "Require S<C<R… Missing bounds… → UNAVAILABLE." At a record close, swings, averages, prior-period extrema and retracements all lie below, so only an extension from an ABC setup can supply R. 95 of 2,337 sessions in the supplied file close above every earlier High. The default evaluation horizon is 20 daily sessions for daily, weekly and monthly cards alike.
- **Expected:** PLAN §13 requires three conditional scenarios. Availability at price extremes should be designed, not incidental.
- **Impact:** No scenarios during strong trends at new highs or lows. Weekly and monthly cards mostly expire unactivated.
- **Root cause:** Bounds come only from observed price evidence, and horizon was not tied to timeframe.
- **Recommended correction:** Define a documented projection for a missing bound (for example an ATR multiple, clearly labeled as a projection), or state that unavailability is accepted and report it. Set default horizon per origin timeframe.
- **Acceptance criteria:** A fixture at a record close yields three cards or a documented, owner-approved unavailable state. Defaults per timeframe are listed.
- **Verification test:** Add the record-close fixture to TC-022.
- **Blocking status:** Blocks P02-T04.

### P0-TEMPORAL-001 · MEDIUM · Temporal integrity, continuous analysis

- **Affected:** ARCHITECTURE.md:90, 113. MARKET_STRUCTURE_METHODOLOGY.md:44. DECISIONS.md:20 (D08).
- **Requirement / task / version:** FR-HIST-002, FR-HIST-003, FR-RELEASE-001 / P03-T02, P03-T03 / V1.
- **Description:** In live mode a delayed batch cannot arm a target before the batch is processed. Conditions and targets were frozen and published earlier, so replaying them bar by bar uses no information from the future. The rule treats processing time as market time.
- **Evidence:** "arm no earlier than publication of the batch decision. If the horizon has passed, record the missed opportunity as unarmed." Cards start in WAITING and need two later closes. With S0 on 2026-12-04, a year-end file adds about 18 sessions against H = 20, so nearly every S0 target would be unarmed or expired in the live record. Evaluation would exist only in the labeled reconstruction.
- **Expected:** PLAN §14: "Evaluate only bars after the target was created and available." Targets are created at issue.
- **Impact:** For an owner who uploads files manually, the live comparison would report almost no evaluated targets, against PLAN §25.
- **Root cause:** A rule meant to prevent hindsight on new decisions was extended to pre-registered predicates.
- **Recommended correction:** Owner chooses. Option A, evaluate frozen predicates on event time for all bars after issue availability, and record both event time and processing time with a "delayed batch" flag. Option B, keep D08 and accept that live outcomes are mostly empty under batch upload. Record the choice in D08.
- **Acceptance criteria:** The December walkthrough states, for a batch upload, which targets are evaluated in the primary record. TC-025 and TC-026 assert it.
- **Verification test:** Replay the walkthrough fixture as one batch and as daily updates and compare outcome ledgers.
- **Blocking status:** Owner decision before P03-T02.

### P0-TEST-001 · MEDIUM · Testing

- **Affected:** REQUIREMENTS_TRACEABILITY.md:37, DEVELOPMENT_PLAN.md:44–47, AGENTS.md:26.
- **Requirement / task / version:** NFR-PIT-001, NFR-QUANT-001 / P02-T01–T04 / V1.
- **Description:** The look-ahead requirement is traced only to P03-T03. The Phase 2 gate tests prefix stability for swings alone, although every Phase 2 function is pure and can be tested this way at no cost.
- **Evidence:** TC-015 appends future bars to swings. TC-023 repeats and perturbs inputs but does not truncate them. AGENTS.md calls prefix equivalence mandatory.
- **Expected:** Every pure calculation is prefix-tested at the gate where it is delivered.
- **Impact:** A leak in zones, structure, trend or scenarios would surface one phase late, after storage is built on it.
- **Root cause:** One-to-one mapping of the requirement to a single task.
- **Recommended correction:** Add a Phase 2 property test: for seeded synthetic series and many T, outputs on bars ≤ T equal outputs on the full series restricted to knowledge ≤ T, for indicators, swings, structure, setups, zones, trend and cards.
- **Acceptance criteria:** The test exists, runs in CI and fails when a deliberate one-bar look-ahead is injected.
- **Verification test:** Mutation run with injected look-ahead.
- **Blocking status:** Blocks the Phase 2 gate.

### P0-BACKTEST-001 · MEDIUM · Backtesting

- **Affected:** MARKET_STRUCTURE_METHODOLOGY.md:35, 37. BACKTESTING_METHODOLOGY.md:31, 41.
- **Requirement / task / version:** FR-BT-002, FR-BT-003, FR-SCEN-001 / P04-T02, P04-T03 / V1.
- **Description:** Targets have no minimum distance, hit rates are not normalized by distance, and the target baseline uses a fixed ±1 ATR distance that does not match the targets it is compared with.
- **Evidence:** Levels "already at or behind close" are skipped, so a level one tick ahead is eligible. The sideways target is the range midpoint, suppressed only when exactly equal to the close. Synthetic touch probability within 20 sessions: 96.5% at 0.05 ATR, 92.1% at 0.25, 85.6% at 0.5, 74.1% at 1, 52.6% at 2, 36.1% at 3, 12.7% at 5.
- **Expected:** A hit rate that can be compared with chance at the same distance.
- **Impact:** High hit rates that reflect proximity, pooled with informative ones.
- **Root cause:** Distance was not treated as a stratification variable.
- **Recommended correction:** Record target distance in ATR units at arming. Require a configurable minimum distance. Stratify by card kind and distance band. Use a distance-matched random-walk or bootstrap baseline.
- **Acceptance criteria:** Every reported hit rate is accompanied by its distance band and matched baseline. A target below the minimum is recorded as ineligible.
- **Verification test:** Hand ledger with targets at three distances and expected baseline coverage.
- **Blocking status:** Blocks P04-T02. Minimum-distance rule blocks P02-T04.

### P0-BACKTEST-002 · MEDIUM · Backtesting

- **Affected:** BACKTESTING_METHODOLOGY.md:31, 48.
- **Requirement / task / version:** FR-BT-002, FR-BT-003 / P04-T02, P04-T03 / V1.
- **Description:** The five-class trend accuracy has no class-prior baseline.
- **Evidence:** Listed baselines are always-up, last-H direction and no-change trend. On a driftless synthetic walk with H = 20, realised labels were 51.6% SIDEWAYS, 44.4% BULLISH or BEARISH and 4.0% STRONG. A constant SIDEWAYS forecast therefore scores 51.6%.
- **Expected:** Accuracy reported against the empirical class distribution and a constant-majority forecast, with a chance-corrected statistic.
- **Impact:** An accuracy near 50% could be read as skill against a naive 20%.
- **Root cause:** Baselines were specified for direction, not for the multi-class label.
- **Recommended correction:** Add majority-class and prior-proportional baselines for this metric and report a chance-corrected agreement measure beside the confusion matrix.
- **Acceptance criteria:** The metric output includes realised class shares, both baselines and the corrected statistic.
- **Verification test:** Hand tally on a ledger with a known class distribution.
- **Blocking status:** Blocks P04-T02.

### P0-QUANT-006 · LOW · Quantitative methodology

- **Affected:** ANALYSIS_METHODOLOGY.md:23, 38.
- **Requirement / task / version:** FR-IND-001, FR-BOT-001 / P02-T01, P08-T03 / V1.
- **Description:** The crossing rule can emit two same-direction events without an opposite one between them, and an event when the spread touched zero without changing sign.
- **Evidence:** Spreads −1, 1, 0, 1 give UP at bars 2 and 4. Spreads 1, 0, 1 give UP at bar 3. The same rule drives RSI 30/70 and MACD alerts.
- **Expected:** Events alternate.
- **Impact:** Occasional duplicate alerts, mainly on bounded integers such as RSI thresholds.
- **Root cause:** Zero is treated as "not above" on both sides.
- **Recommended correction:** Carry the last non-zero sign and emit only on a sign change.
- **Acceptance criteria:** Both sequences above yield one and zero events respectively.
- **Verification test:** Add both sequences to TC-012.
- **Blocking status:** Non-blocking. Resolve in P02-T01.

### P0-QUANT-007 · LOW · Quantitative methodology

- **Affected:** ANALYSIS_METHODOLOGY.md:44–58.
- **Requirement / task / version:** FR-TREND-001 / P02-T04 / V1.
- **Description:** A STRONG class is reachable with no structural trend, a BULLISH class with DOWN structure, and ADX does not influence any class or strength value.
- **Evidence:** Lattice enumeration: maximum 65 with S = 0, and three combinations reach +20 with S = −1. Strength is defined as the absolute direction score.
- **Expected:** PLAN §12 asks that ADX measure strength. Whether STRONG should require structure is a design choice that should be explicit.
- **Impact:** Labels that a reader may find inconsistent with the structure field.
- **Root cause:** Additive score without gating.
- **Recommended correction:** State the intended behaviour. Consider requiring S ≠ 0 for STRONG classes and using ADX as a published qualifier of strength.
- **Acceptance criteria:** The document states the rule and TC-021 asserts the boundary cases.
- **Verification test:** Lattice enumeration in a unit test.
- **Blocking status:** Non-blocking. Resolve in P02-T04.

### P0-QUANT-008 · LOW · Quantitative methodology

- **Affected:** SWING_DETECTION_METHODOLOGY.md:15.
- **Requirement / task / version:** FR-SWING-001 / P02-T02 / V1.
- **Description:** For fixed pivots, the alternating sequence keeps the first accepted point and never replaces it, so a later, more extreme pivot of the same type is skipped and a leg can start from a non-extreme price.
- **Evidence:** "accept first point, then only opposite types… Never replace the accepted point retrospectively." Two pivot highs at 110 then 120 with no pivot low between them leave 110 as the leg origin.
- **Expected:** Leg origins at the extreme, or an explicit statement that this detector is not used for anchors.
- **Impact:** Limited, because the default detector is the ATR ZigZag.
- **Root cause:** Non-repainting was enforced on the derived sequence as well as on raw pivots.
- **Recommended correction:** Allow a superseding same-type pivot to open a new versioned leg while keeping the raw pivot immutable, or restrict fixed pivots to display.
- **Acceptance criteria:** The document states which behaviour applies and a fixture asserts it.
- **Verification test:** Two-high fixture in TC-015.
- **Blocking status:** Non-blocking. Resolve in P02-T02.

### P0-ARCH-002 · LOW · API design

- **Affected:** API_DESIGN.md:11, 22.
- **Requirement / task / version:** FR-API-001, FR-UI-001 / P05-T01, P06-T01 / V1.
- **Description:** Reads are capped at 500 rows, but the chart page needs up to 2,587 daily candles plus warm-up. A "chart endpoint" is mentioned and not listed, and the source of indicator series for charts (stored or computed on request) is undefined.
- **Evidence:** "Default 100, maximum 500 rows." "A chart endpoint returns a bounded series." No such route in the table.
- **Expected:** A stated limit and source for chart series.
- **Impact:** Six or more paged calls per series, or an undocumented endpoint.
- **Root cause:** Paging rule written for tabular reads.
- **Recommended correction:** Define a chart-series limit and state where indicator series come from.
- **Acceptance criteria:** Route table and limits cover the chart page without paging loops.
- **Verification test:** Contract test in TC-031.
- **Blocking status:** Non-blocking. Resolve before P05-T01.

### P0-BACKTEST-003 · LOW · Backtesting

- **Affected:** BACKTESTING_METHODOLOGY.md:23, 27, 35.
- **Requirement / task / version:** FR-BT-002, FR-BT-003 / P04-T02, P04-T03 / V1.
- **Description:** On the supplied history some planned statistics cannot be produced, and daily cards repeat.
- **Evidence:** Split of 1,552 / 517 / 518 sessions. The test fold has 8 blocks at H = 60, under the 10-block minimum, and about 24 monthly origins. Cards are issued daily against zones that often do not change.
- **Expected:** The limitation is stated in advance, and results are also reported per distinct setup.
- **Impact:** Sparse or absent intervals for long horizons and higher timeframes. Point estimates weighted toward long-lived setups.
- **Root cause:** Sample size.
- **Recommended correction:** Pre-state which strata are expected to be unreportable. Add a view deduplicated by frozen bounds and targets.
- **Acceptance criteria:** The experiment manifest lists expected unreportable strata. The deduplicated view exists.
- **Verification test:** Hand ledger with repeated identical cards.
- **Blocking status:** Non-blocking. Resolve in P04-T03.

### P0-REQ-003 · LOW · Governance

- **Affected:** DECISIONS.md:9–27, 29–39. PROGRESS.md:29.
- **Requirement / task / version:** GOV-003 / P00-T03 / V1.
- **Description:** All fifteen decisions are proposed, held or flagged for reconciliation. The log has no field for the owner's disposition, date and scope, and a G0 approval would not say which decisions it covers.
- **Evidence:** Status column holds only P, H or R. "No proposals have owner approval."
- **Expected:** Each decision carries an explicit owner disposition before work that depends on it.
- **Impact:** Ambiguity about whether G0 approves D08, D10, D11 and the D02 hold, all of which change PLAN behaviour.
- **Root cause:** The log was prepared before review.
- **Recommended correction:** Add disposition, approver and date per decision. At G0 the owner records each as approved, rejected or deferred to a named gate.
- **Acceptance criteria:** No decision that Phase 1 depends on remains without disposition.
- **Verification test:** Review of the log at G0.
- **Blocking status:** Resolve at G0.

### P0-AI-001 · LOW · AI architecture

- **Affected:** SECURITY.md:22, DECISIONS.md:22 (D10), API_DESIGN.md:34.
- **Requirement / task / version:** FR-AI-001, FR-AI-002 / P07-T01, P07-T02 / V1.
- **Description:** The model selects and orders pre-written claim templates. The line between template text and model text, validation of qualitative claims, catalog size in two languages and the scope of chat are not specified.
- **Evidence:** "use a localized catalog of claim templates selected and ordered by the model. Reject arbitrary numeric prose." PLAN §19 lists ten interpretive duties and a chat function.
- **Expected:** A claim schema and an explicit statement of what the model may write.
- **Impact:** Either a large hand-written bilingual catalog or weaker grounding than described. Narrower output than PLAN §19 implies.
- **Root cause:** Enforceable grounding was prioritised and detail deferred to Phase 7.
- **Recommended correction:** Owner confirms D10. Before P07, define the claim schema, whether free non-numeric text is allowed, and how qualitative claims are checked.
- **Acceptance criteria:** Claim schema document reviewed. TC-036 lists accepted and rejected examples per claim type.
- **Verification test:** Adversarial set in TC-036.
- **Blocking status:** Non-blocking. Resolve before P07-T01.

### P0-TEST-002 · LOW · Testing

- **Affected:** ACCEPTANCE_CRITERIA.md:22, 29, 48, 60, 68.
- **Requirement / task / version:** NFR-STACK-001, NFR-QUANT-001, FR-UI-002, NFR-PERF-001 / P01-T01, P02-T04, P06-T02, P09-T01 / V1.
- **Description:** Some required results are not measurable as written.
- **Evidence:** AC-004 "Document compatibility, safe defaults…". AC-023 "Equivalent semantic results". AC-035 "work without local calculations". AC-043 "Meet approved read/update budgets", while the budgets are proposals. The register relies on "exercise every enumerated item of the referenced design".
- **Expected:** A pass or fail observation for each criterion.
- **Impact:** Disputes at gate review.
- **Root cause:** One line per criterion.
- **Recommended correction:** For each phase, expand its criteria into observable assertions when acceptance tests are defined, before implementation, as AGENTS.md already requires.
- **Acceptance criteria:** Each Phase 1 criterion names the observable and the threshold.
- **Verification test:** Reviewer check at each phase start.
- **Blocking status:** Phase 1 criteria before P01. Otherwise non-blocking.

### P0-REQ-004 · LOW · Consistency

- **Affected:** PLAN.md:80, DEPLOYMENT.md:9, 30. PHASE_0_SUMMARY.md:26. SECURITY.md:10.
- **Requirement / task / version:** NFR-STACK-001 / P01-T01 / V1.
- **Description:** Minor inconsistencies.
- **Evidence:** SciPy is in the stack and has no consumer in any design. Python 3.12 is targeted while only 3.14.3 is installed, and PLAN allows a compatible supported version. SECURITY.md:10 mentions a "reseller scope" that is defined nowhere. A 30-minute alert cooldown is proposed for events that occur once per daily bar.
- **Expected:** Dependencies have a use. Terms are defined.
- **Impact:** Small.
- **Root cause:** Carry-over from PLAN and drafting.
- **Recommended correction:** Add SciPy only when a task needs it. Choose the interpreter in P01-T01 and record it. Remove or define the stray term. Express cooldown in bars or sessions.
- **Acceptance criteria:** Lock file contains no unused top-level dependency. Term removed or defined.
- **Verification test:** Dependency audit in TC-004.
- **Blocking status:** Non-blocking.

### P0-DATA-004 · INFORMATIONAL · Licensing and external dependency

- **Affected:** DATA_SOURCES.md:7–35, DECISIONS.md:14, 25. RISK_REGISTER.md:9.
- **Requirement / task / version:** NFR-RIGHTS-001, FR-DATA-005, FR-RELEASE-001 / P01-T04, P09-T03 / V1.
- **Description:** V1 has no rights-cleared real data source. The supplied file is on hold, and neither candidate provider is cleared.
- **Evidence:** Terms spot check in section 13. D02 and D13 are on hold.
- **Expected:** Not a defect in the package. The hold is recorded correctly.
- **Impact:** Phase 1 can be built and tested on synthetic fixtures. The V1 release gate cannot close.
- **Root cause:** External.
- **Recommended correction:** Owner decides the path early: written permission, an accepted personal-use position, or a licensed substitute with a signed change to the PLAN §25 gate.
- **Acceptance criteria:** D02 carries an owner disposition.
- **Verification test:** None.
- **Blocking status:** Blocks G1, not G0.

### P0-ROADMAP-001 · INFORMATIONAL · Roadmap

- **Affected:** EXTENSIBILITY.md, PRODUCT_ROADMAP.md:13, 19.
- **Requirement / task / version:** NFR-SCOPE-001, V2-ASSET-001 to V5-AGENT-001 / none / V2–V5.
- **Description:** Extension points are adequate and nothing is built early. Gate G2 lists ETFs and an additional commodity, and the roadmap mentions issuer analysis, forecasting and portfolio risk, none of which is in PLAN §31.
- **Evidence:** PRODUCT_ROADMAP.md:13 attributes them to the brief.
- **Expected:** Future scope is approved release by release.
- **Impact:** None for V1.
- **Root cause:** See P0-REQ-002.
- **Recommended correction:** Confirm or remove at each release's planning approval.
- **Acceptance criteria:** None for V1.
- **Verification test:** None.
- **Blocking status:** Non-blocking.

### P0-QUANT-009 · INFORMATIONAL · Verification result

- **Affected:** ANALYSIS_METHODOLOGY.md, FIBONACCI_METHODOLOGY.md, SWING_DETECTION_METHODOLOGY.md, MARKET_STRUCTURE_METHODOLOGY.md, BACKTESTING_METHODOLOGY.md, DATA_SOURCES.md, DATA_QUALITY_REPORT.md.
- **Requirement / task / version:** FR-FIB-001, FR-IND-001–003, FR-SWING-001, FR-DATA-002 / P00-T01, P00-T02 / V1.
- **Description:** Every documented formula example and every data-quality figure was reproduced independently. No arithmetic or orientation error was found.
- **Evidence:** Sections 6.1 and 8.1.
- **Expected:** As found.
- **Impact:** Positive.
- **Root cause:** Not applicable.
- **Recommended correction:** None.
- **Acceptance criteria:** Not applicable.
- **Verification test:** Not applicable.
- **Blocking status:** Non-blocking. Status VERIFIED.

## 16. Findings summary by severity

| Severity | Count | Finding IDs |
|---|---:|---|
| CRITICAL | 0 | — |
| HIGH | 0 | — |
| MEDIUM | 17 | P0-SEC-001, P0-DATA-001, P0-DATA-002, P0-DATA-003, P0-ARCH-001, P0-DOC-001, P0-REQ-001, P0-REQ-002, P0-QUANT-001, P0-QUANT-002, P0-QUANT-003, P0-QUANT-004, P0-QUANT-005, P0-TEMPORAL-001, P0-TEST-001, P0-BACKTEST-001, P0-BACKTEST-002 |
| LOW | 9 | P0-QUANT-006, P0-QUANT-007, P0-QUANT-008, P0-ARCH-002, P0-BACKTEST-003, P0-REQ-003, P0-AI-001, P0-TEST-002, P0-REQ-004 |
| INFORMATIONAL | 3 | P0-DATA-004, P0-ROADMAP-001, P0-QUANT-009 |

## 17. Blocking findings

No finding is CRITICAL or HIGH, so none blocks the G0 decision by severity. The table lists the point by which each MEDIUM finding must be resolved.

| Resolve by | Findings |
|---|---|
| First commit | P0-SEC-001 |
| G0 sign-off (owner decisions) | P0-ARCH-001, P0-REQ-002, P0-REQ-003 |
| Before the affected Phase 1 task | P0-DATA-003 (P01-T01), P0-DATA-002 (P01-T02), Phase 1 parts of P0-DOC-001, P0-REQ-001 and P0-TEST-002 |
| Before actual-file ingestion | P0-DATA-001, P0-DATA-004 |
| Before Phase 2 tasks | P0-QUANT-001 to 005, P0-TEST-001, rest of P0-DOC-001 |
| Before Phase 3 | P0-TEMPORAL-001 |
| Before Phase 4 | P0-BACKTEST-001, P0-BACKTEST-002 |

## 18. Unverified assumptions and external dependencies

| Item | Status |
|---|---|
| "The brief", §§5–14 | NOT_VERIFIED. Document absent |
| Mermaid rendering of nine diagrams | NOT_VERIFIED by execution. Read for syntax and content |
| Investing.com terms §14 | NOT_VERIFIED verbatim. §10 confirmed |
| Alpha Vantage gold spot history endpoints and OHLC shape | NOT_VERIFIED |
| Web page match for three recent dates (DATA_QUALITY_REPORT.md:9) | NOT_VERIFIED. Not repeated by the reviewer |
| Environment inventory (PHASE_0_SUMMARY.md:26) | Partly verified: Python 3.14.3, pandas 2.3.3, NumPy 2.3.5 present. Other tools not checked |
| Session close, quote basis and revision policy of the source | Unknown. Owner or rights holder input needed (D03) |
| Written data rights | Absent (D02) |
| Dependency compatibility on Python 3.12 | Not tested. Deferred to P01-T01 |
| Predictive value of any heuristic | Not assessed. No backtest exists or was run |
| Reviewer simulations | Synthetic random walks and the reviewer's reading of ambiguous rules. They show rule behaviour only |

None of these prevents validation of a mandatory Phase 0 acceptance criterion against PLAN.md.

## 19. Recommended remediation sequence

1. P0-SEC-001. Add ignore rules or relocate the private report. Then make the first commit.
2. Owner decisions at G0: V1 operating profile (P0-ARCH-001), disposition of D01–D15 (P0-REQ-003), the brief (P0-REQ-002), data-rights path (P0-DATA-004), live arming rule (P0-TEMPORAL-001, may be deferred to the Phase 3 start).
3. Phase 1 preparation, before code: column-level dictionary for Phase 1 tables (P0-DATA-003), finality rule (P0-DATA-002), Phase 1 glossary and checklists (P0-DOC-001, P0-REQ-001, P0-TEST-002).
4. In parallel with Phase 1, as authorized documentation work: resolve P0-QUANT-001 to 005 and P0-TEST-001, adopt the Appendix A fixtures, and fix P0-QUANT-006 to 008. Independent re-review of the revised method documents before Phase 2.
5. Before actual-file use: session exception list (P0-DATA-001).
6. Before Phase 4: P0-BACKTEST-001 to 003.
7. Before Phase 5 and Phase 7: P0-ARCH-002, P0-AI-001.

The implementation checklist is in [REVIEW_REPORT.md](../REVIEW_REPORT.md).

## 20. Phase 0 readiness assessment

| Area | Readiness |
|---|---|
| Governance, gates, agent instructions | Ready |
| Requirements and traceability | Ready at bundle level. Item-level checklists needed per phase |
| Architecture | Ready in shape. Proportionality decision pending |
| Data engine design (Phase 1) | Ready with conditions C3–C5 |
| Formulas | Ready. Verified |
| Heuristics (swings, anchors, trend, scenarios) | Not ready for Phase 2. Five MEDIUM findings |
| Temporal integrity | Ready. One owner decision before Phase 3 |
| Backtesting design | Ready in structure. Two MEDIUM findings before Phase 4 |
| Security and operations | Ready. One immediate action |
| AI design | Ready for its phase |
| Real data availability | Not ready. Rights hold |

Conditions attached to the verdict:

- **C1.** P0-SEC-001 is resolved before any commit.
- **C2.** The owner records the V1 operating profile and a disposition for each decision D01–D15, and resolves the status of the brief (P0-ARCH-001, P0-REQ-003, P0-REQ-002).
- **C3.** Column-level definitions and the table list for Phase 1 are written and reviewed before the first migration (P0-DATA-003).
- **C4.** The finality rule for date-only files is specified before the importer is built (P0-DATA-002).
- **C5.** Phase 1 terms are defined and Phase 1 acceptance criteria are made observable before implementation (P0-DOC-001, P0-REQ-001, P0-TEST-002).
- **C6.** Phase 1 uses synthetic fixtures only until the owner disposes of D02 and approves a session exception list (P0-DATA-001, P0-DATA-004).
- **C7.** Phase 2 does not start until P0-QUANT-001 to 005 and P0-TEST-001 are resolved and independently re-reviewed. Phase 3 and Phase 4 carry the same rule for P0-TEMPORAL-001 and P0-BACKTEST-001 to 002.

## 21. Final verdict

**APPROVED WITH CONDITIONS.**

The Phase 0 design is complete against PLAN §§6, 30 and 31.1, mathematically correct in its established formulas, and rigorous on temporal integrity. No CRITICAL or HIGH finding remains. Conditions C1 to C7 apply.

This verdict is a recommendation. It does not sign G0 and does not authorize Phase 1. Only the project owner can approve the gate, and only the owner can accept risk on a material finding.

---

## Appendix A · Proposed reference fixtures

Derived by the reviewer in exact rational arithmetic from the M1 definitions. Values are exact fractions with a decimal approximation. Bars are numbered from 1.

**A1. Wilder RSI, n = 3.** Closes 10, 11, 10, 12, 11, 13, 12.

| Bar | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|
| RSI3 (Wilder, correct) | 75 | 600/11 ≈ 54.545455 | 75 | 6000/107 ≈ 56.074766 |
| Rolling-mean variant (wrong) | 75 | 50 | 80 | 50 |

Bars 5 to 7 are three post-seed updates. The wrong variant agrees only at the seed.

**A2. ATR, DI and ADX, n = 3.** The set contains an up bar, a down bar, an inside bar and an outside bar.

| Bar | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| High | 10 | 12 | 11 | 10 | 13 | 14 | 13 | 12 |
| Low | 8 | 9 | 7 | 8 | 7 | 11 | 9 | 8 |
| Close | 9 | 11 | 8 | 9 | 12 | 13 | 10 | 11 |
| TR | — | 3 | 4 | 2 | 6 | 3 | 4 | 4 |
| ATR3 | — | — | — | 3 | 4 | 11/3 | 34/9 | 104/27 |
| +DI3 | — | — | — | 200/9 | 325/9 | 3500/99 | 3500/153 | 1750/117 |
| −DI3 | — | — | — | 200/9 | 100/9 | 800/99 | 3500/153 | 425/18 |
| DX3 | — | — | — | 0 | 900/17 | 2700/43 | 0 | 8100/361 |
| ADX3 | — | — | — | — | — | 28200/731 ≈ 38.577291 | 18800/731 ≈ 25.718194 | 19494700/791673 ≈ 24.624687 |

Decimal approximations: ATR3 at bars 6 to 8 is 3.666667, 3.777778, 3.851852. +DI3 at bars 4 to 8 is 22.222222, 36.111111, 35.353535, 22.875817, 14.957265. −DI3 is 22.222222, 11.111111, 8.080808, 22.875817, 23.611111. DX3 is 0, 52.941176, 62.790698, 0, 22.437673.

**A3. MACD 2/3/2.** Closes 1, 2, 4, 7, 11, 16, 22.

| Bar | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|
| Line | 5/6 | 19/18 | 38/27 | 593/324 | 4453/1944 |
| Signal | — | 17/18 | 203/162 | 398/243 | 2015/972 |
| Histogram | — | 1/9 | 25/162 | 187/972 | 47/216 |

**A4. Fibonacci at two-decimal quote precision.** A = 1810.37 (low), B = 2075.11 (high), C = 1984.52. Synthetic values.

| Ratio | Retracement | Ratio | Extension |
|---|---:|---|---:|
| 0.236 | 2012.63136 | 0.618 | 2148.12932 |
| 0.382 | 1973.97932 | 1 | 2249.26 |
| 0.5 | 1942.74 | 1.272 | 2321.26928 |
| 0.618 | 1911.50068 | 1.414 | 2358.86236 |
| 0.786 | 1867.02436 | 1.618 | 2412.86932 |
| 0.886 | 1840.55036 | 2 | 2514 |
| | | 2.618 | 2677.60932 |

These are exact. A binary floating-point implementation will not reproduce all of them to the last digit, which is the purpose of the fixture.

## Appendix B · Swing counterexamples and simulation set-up

Percent ZigZag, p = 0.03, close-confirmed, per SWING_DETECTION_METHODOLOGY.md. Bars are numbered from 1.

**B1. Recorded low is not the leg's lowest low (m = 2).**

| Bar | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| High | 100.5 | 104 | 110 | 109 | 108.5 | 107 | 109 |
| Low | 100 | 100.4 | 105 | 107.5 | 100 | 104 | 104.5 |
| Close | 100.2 | 103.6 | 109 | 108 | 107 | 105 | 108.5 |

Result under the documented rule: LOW 100 at bar 1 confirmed at bar 2, HIGH 110 at bar 3 confirmed at bar 6, LOW 104 at bar 6 confirmed at bar 7. The lowest low after the high is 100 at bar 5. It was known at bar 6 and is excluded because the search starts at the confirmation bar.

**B2. A whole leg is dropped (m = 2).**

| Bar | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| High | 100.5 | 104 | 99 | 92 | 88 | 84 | 90 | 101 | 108 | 112 | 113 | 108 |
| Low | 100 | 100.4 | 90 | 85 | 80 | 79 | 83 | 89 | 100 | 107 | 109 | 103 |
| Close | 100.2 | 103.6 | 91 | 86 | 81 | 83 | 89 | 100 | 107 | 111 | 110 | 104 |

Result with m = 2: LOW 100 at bar 1, then HIGH 113 at bar 11. The high of 104 at bar 2 and the trough of 79 at bar 6 are never recorded. Result with m = 1: LOW 100, HIGH 104, LOW 79, HIGH 113.

**B3. Simulation set-up for section 6.2.** Seeded pseudo-random generator. Daily bars from 24 log-normal intraday steps, daily volatility 1%, drift 0 or +0.05% per day, start 100. Weekly and monthly bars from 5 and 21 daily bars. Wilder ATR14. ZigZag k = 2, m = 2. Selection among adjacent confirmed pairs inside the horizon window with amplitude at least 2 × ATR at B and no close through A since B, ranked by amplitude over ATR at B and then newest B. Selection runs on swing confirmation. Invalidation on a close at or through A. Measurement starts after 60 bars. Two replacement variants were run because the document supports both.
