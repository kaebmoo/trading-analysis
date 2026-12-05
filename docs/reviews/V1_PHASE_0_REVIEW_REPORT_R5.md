# V1 · Phase 0 re-review R5

Independent re-review · 2026-12-05 (Asia/Bangkok) · [Review index](../REVIEW_REPORT.md) · [Documentation index](../INDEX.md)

Reviewer: independent AI reviewer (Claude), the same reviewer as the first review and R2 to R4. This is a delta review of the author's submission made after [R4](V1_PHASE_0_REVIEW_REPORT_R4.md): the owner's D05/D06 amendment and the C3, C4 and C5 drafts. The first report remains the baseline for every finding not discussed here.

This report contains no values from the supplied CSV and is intended to be committable.

## 1. Summary and verdict

**Verdict: APPROVED WITH CONDITIONS, unchanged.**

- The owner's amendment to seven physical tables with weekly and monthly bars calculated on read is recorded consistently in every document that states the Phase 1 boundary. It removes a table and a second write. Condition C2 remains met under the amendment.
- C3: the dictionary defines seven tables and 88 columns with type, nullability, key role and meaning. Keys agree with the import, revision and visibility contracts. **C3 is met at design level.**
- C4: the finality rule for date-only files is stated. The reviewer encoded the rule independently and obtained the specified result in all fourteen boundary cases and in the same-bytes confirmation sequence. **P0-DATA-002 is VERIFIED. C4 is met.**
- C5: nine glossary terms, 24 single-deliverable child tasks and 36 observable test and criterion pairs. Every item of PLAN §§7–8 was traced to a child test. Rights enforcement now starts at P01-T02. **C5 is met.**
- Notes N1, N5, N6 and N7 are answered. Five new notes, N8 to N12, are carried to findings that are already open. None precedes Phase 1 code.
- The author's correction to R4 section 5 is right. Section 5 below restates the figure.
- No new finding. One finding changes status.

Counts: 0 CRITICAL, 0 HIGH, 17 MEDIUM (13 OPEN, 4 VERIFIED), 11 LOW (9 OPEN, 2 VERIFIED), 3 INFORMATIONAL (2 OPEN, 1 VERIFIED).

With C3 to C5 met, no reviewer condition stands before Phase 1 code on synthetic fixtures. What remains before Phase 1 is the owner's G0 signature and an explicit Phase 1 authorization. This verdict is a recommendation. It does not sign G0 and does not authorize Phase 1.

## 2. Scope and evidence revision

In scope: the twelve files edited since R4, the amended part of C2, the C3 to C5 drafts, the fixtures in the acceptance checklist, the author's correction to R4, and regression checks. Out of scope: implementation, edits to reviewed documents, commits. No test in the Phase 1 checklist has run, because no code exists. This review establishes that the specification is complete and consistent.

Git `master` still has zero commits and an empty index, so state is pinned by hash.

| Item | SHA-256 |
|---|---|
| Committable set at R5, 43 paths from `git add -A --dry-run`, before this report was added | `57d8cd87f6662774d0ff11f54a7ad05f52c5b581c80787209e6219e8a20a8e38` (hash of the sorted per-file hash listing) |
| Design revision, ten files, command at PROGRESS.md:81 | `83e79121b9de7bad9c6b9b9303f049641890076aa68bec0ad7bb25f9e3038da6`. Reproduced |
| R4 input, 42 paths | `a9405b3c81bc8edccd69c12617c68432f3c83576d5930aceb9d574e9bfe24d42`. Reproduced by restoring the reviewer's record of the twelve edited files |
| docs/PROGRESS.md | `b4492468ad95531b2409109a46ed9bff9dcbaecfc576a759e66c61a43f5213cf` |
| docs/REVIEW_REPORT.md as submitted, before the R5 update | `837271bbdc5a13e517c9574a2016e7b6947ba6492a63b20acdfd13394b27bb82` |
| R4 report | `f9d6589f5518d8a959f4f9b7526bd013a5813daca4fe0352b625ae645c939e21`, equal to PROGRESS.md:60 |
| `.gitignore`, both editions of the first report, R2, R3, archived brief | Unchanged |

The reproduced R4 digest shows that the 30 committable files not edited since R4 are byte-identical to the R4 input.

## 3. What changed since R4

| File | Change |
|---|---|
| DECISIONS.md | Allocation row "Identity and storage" now states seven tables and calculation on read (line 39). New section "D05/D06 amendment after R4" (68–72) |
| DATA_DICTIONARY.md | Storage boundary (9–11). Glossary (56–68). Type table and seven column tables (70–209), replacing the one-row-per-table outline. Publication and integrity checks (211–224). Calculated weekly and monthly bars (226–231). `aggregate_inputs` is no longer a table |
| DATA_SOURCES.md | Rights check before preview (43). Duplicate rule reworded (46). Calculation on read (56). New section C4 (58–76) |
| ACCEPTANCE_CRITERIA.md | New Phase 1 checklist of 36 rows (74–115) and fixtures (117–136). The case register TC-001 to TC-047 is unchanged |
| DEVELOPMENT_PLAN.md | Four P01 parent rows kept as milestones, TC-011 moved to P01-T02 (31–34). 24 child tasks (36–65). P01 review gate reworded (67) |
| REQUIREMENTS_TRACEABILITY.md | NFR-RIGHTS-001 now maps to P01-T02 (21). New section on Phase 1 contributions and PLAN §§7–8 (59–74) |
| SECURITY.md | Undefined term removed (10). New section on Phase 1 rights enforcement and the private denial log (20–28) |
| ARCHITECTURE.md, DEPLOYMENT.md, INDEX.md | One paragraph each (13, 9, 13–14) |
| PROGRESS.md | Record of R4 (58–62). Owner amendment and author submission (64–90) |
| REVIEW_REPORT.md | Author's section "Author submission after R4", rows C2 and C3, P0-DATA-002 set to RESOLVED, two checklist lines. No reviewer verdict, severity or finding text was altered |

## 4. Verification

### 4.1 Amended part of C2: seven tables, calculation on read

| Check | Result |
|---|---|
| Consistency | The same boundary is stated at DECISIONS.md:39 and 70, DATA_DICTIONARY.md:9 and 226–231, DATA_SOURCES.md:56, ARCHITECTURE.md:13, DEVELOPMENT_PLAN.md:33, 59 and 67, and in TC-006a and TC-009a to d. No unchanged document states an eight-table boundary or a stored weekly or monthly bar |
| PLAN | PLAN §7 requires weekly and monthly bars generated from daily data with documented session boundaries, and a distinction between complete and incomplete bars. It does not require storage. All 22 entities of PLAN §15 are still in the dictionary, which now holds 38 tables |
| Proportionality | One table fewer, no second write, no invalidation path. The stale-aggregate and crash cases of R4 note N6 pass by construction. The cost is a repeated read of a small daily history. This is the direction P0-ARCH-001 asked for |
| Decision record | Date, approver, affected decisions, the alternative and the conditions for reopening are stated. The earlier allocation row was edited in place, and the new section says what it supersedes. Adequate |
| Later phases | Later tables still identify bars by `revision_id`, which a calculated weekly or monthly bar does not have. The dictionary defers this at line 231. See note N8 |

The owner's approval of the amendment is an author record. The reviewer cannot verify it. The owner confirms it by signing G0 with a reference to the amendment. P0-ARCH-001 stays VERIFIED (R3). The comparison of the migrated schema with this boundary remains due at the Phase 1 gate under TC-006a.

### 4.2 C3: column specification

Parsed by script: 7 tables, 88 columns (11, 10, 13, 22, 8, 6, 18). Every column has one of nine declared types, a nullability marker, a key role and a meaning. Each type has a SQLite form, a PostgreSQL form and a domain. No duplicate column. Every foreign key points to one of the seven tables.

| Table | Unique keys | Foreign keys |
|---|---|---|
| instruments | (public_key) | — |
| session_profiles | (name, version) | — |
| series | (instrument_id, definition_hash) | instruments, session_profiles |
| data_imports | (series_id, request_digest), (series_id, generation) | series |
| data_quality_issues | (import_id, location, field, rule) | data_imports |
| market_data | (series_id, timeframe, timestamp), (series_id, timeframe, session_date) | series |
| market_data_revisions | (bar_id, revision_no), (bar_id, import_id) | market_data, itself, data_imports |

| Contract | Where the schema carries it | Result |
|---|---|---|
| Identical retry writes nothing | Unique (series_id, request_digest). Receipt time is outside the digest | Agrees with DATA_SOURCES.md:47 and 76 |
| A batch changes a bar at most once | Unique (bar_id, import_id) | Agrees with rule 3 |
| Revision chain | Unique (bar_id, revision_no), `previous_id` null only for revision 1 | Agrees |
| One bar per session label | Second unique key on market_data | Agrees |
| Withdrawal blocks resurrection | Tombstone revision with all prices null, selection of the newest revision before the finality filter (rule 6) | Agrees with DATA_DICTIONARY.md:16 |
| Knowledge time | One visibility marker per receipt, `data_imports.available_at`, inherited by its revisions | Agrees with lines 15 and 217–218 |
| PLAN §7 import summary | All eleven items are columns of data_imports or rows of data_quality_issues | Complete |
| PLAN §7 canonical schema | Eleven of thirteen fields are columns by name. `source` is series.provider and `data_revision` is revision_no. `instrument_id` and `imported_at` are reached through the series and the receipt | Complete as a projection. See note N12 |
| Deletion rule, requested in the first report | All foreign keys restrict update and delete. Retention paragraph at line 286 | Present |
| Absent key dimensions, an ambiguous rule in the first report | Worked example at line 220 | Now checkable |
| Calculated periods | Knowledge time is the latest of scheduled end, profile availability and child availability. Old cutoff and watermark reproduce the old result. No write (228–230) | Agrees with line 16 and DATA_SOURCES.md:56 |

Three details are left to the implementer. See note N9. None changes a table or a key.

**C3 is met at design level.** P0-DATA-003 stays OPEN, as the author recorded, for two parts that cannot be closed on paper: the schema reflection test at each migration (TC-006a) and the snapshot part before P03.

### 4.3 C4: finality of date-only rows

The rule (DATA_SOURCES.md:58–76): with session start S, end E, grace g, B = E + g, receipt R and capture time X, a row received before S is quarantined, a row received before B is partial, and a row received at or after B is final only on evidence the profile trusts. Evidence is a fresh export with B ≤ X ≤ R, a later accepted row of the same series whose session started at or after B and by R, or a provider flag. The evidence is part of the request identity. Receipt time is not.

The reviewer encoded this text independently and ran the cases of TC-007f, TC-007g and TC-008a.

| Case | Result from the rule | Specified |
|---|---|---|
| Receipt before S | Quarantine | Same |
| Receipt before B | Partial | Same |
| Capture before B, receipt after B. The stale export of R4 note N5 | Partial | Same |
| X = R = B with a trusted capture | Final | Same. Both bounds inclusive |
| Capture time later than receipt | Rejected | Same |
| Receipt after B, no evidence | Partial | Same |
| Later row starting at B under a refresh guarantee | Final | Same |
| Later row starting before B, without the guarantee, in the future, rejected, or from another source | Partial in all five | Same |
| Explicit partial flag with otherwise sufficient evidence | Partial | Same |
| Known capture time earlier than the later session start | Partial | Same |
| TC-008a: late upload, same bytes again, fresh confirmation, same confirmation again | One partial revision, replay with no write, one final successor, replay with no write. The earlier cutoff still returns partial | Same |

The acceptance criteria of P0-DATA-002 are covered by TC-007f, TC-008a and the completed-bar clause of TC-007f. Two consequences follow from the rule and are correct: the newest row of every upload stays partial until the owner attests the capture time or a later upload witnesses it, and the supplied date-only file can feed only a labelled reconstruction series until the source documents its cutoff, which is the existing position under D02, D03 and C6.

One wording point, note N11. **P0-DATA-002 is VERIFIED as a design finding.** Its tests run in P01-T02.5 and P01-T02.6. **C4 is met.**

### 4.4 C5: glossary, tasks, tests and traceability

| Check | Result |
|---|---|
| Glossary | Nine terms, including the seven required. Each definition agrees with the column meanings |
| Child tasks | 24 (8, 9, 1, 6), one deliverable each, all TODO. The four parent rows remain. Parent joins are unchanged: 47 requirements, 47 matrix rows, 30 tasks, 47 test and criterion pairs |
| Child tests | 36 pairs (5, 2, 2, 9, 5, 4, 6, 3). Criterion suffix equals test suffix. Each row names an observable result |
| Task and test join | Every child test is cited by at least one child task. Every cited test exists. No task without a test |
| Contributions table | Eight bundles. Every listed test exists and belongs to a child of a listed milestone. Every child test appears in at least one bundle |
| Order | P01-T01.2 reserves the ignored log path before P01-T02.1. P01-T02.1 (rights) precedes the migration and the importer. DEVELOPMENT_PLAN.md:38 requires TC-011 to pass before the import command is enabled |
| Exit codes | TC-007i and TC-010f agree with API_DESIGN.md:49 |
| The author's three cases from R4 | Now in the case register: TC-007f, g and TC-008a, TC-009c and d, TC-011a to c |

PLAN §§7–8 traced item by item:

| PLAN item | Child tests |
|---|---|
| Column mapping, Price as close, thousands, decimals, percent, empty values, K and M, volume kept null | TC-007a |
| Date and numeric parsing, missing prices, nonpositive prices, high and low bounds | TC-007c |
| Ordering, duplicates, conflicting records | TC-007a, TC-007d |
| Unexpected gaps, holidays against missing data, incomplete sessions, no interpolation | TC-007e to g, TC-009b |
| Import summary, eleven items | TC-007h |
| Idempotent import, overlap, incremental update, correction history | TC-008a to d |
| Daily, weekly and monthly bars, incomplete periods, no intraday derivation | TC-009a to d |
| Provider interface, CSV and mock providers, conditional external adapter | TC-010a, TC-010e |
| Provider evidence: symbol, intervals, limits, access, licensing, price | TC-010d |
| No futures substitution | TC-005a |
| Timeouts, backoff, rate limits, response validation, logging, freshness, explicit errors | TC-010b, TC-010c |
| CSV mode without credentials | TC-004c, TC-007i, TC-010a |

Fixtures reproduced by the reviewer: the eight-record receipt (8 = 4 valid + 3 rejected + 1 duplicate, 4 = 2 inserted + 1 updated + 1 unchanged, issues at lines 2 to 5, range D1 to D4), the four period variants, and the three timezone conversions.

One gap, note N12. **The Phase 1 parts of P0-DOC-001, P0-REQ-001 and P0-TEST-002 are met.** The three findings stay OPEN for the later phases, as the author recorded. **C5 is met.**

### 4.5 Rights enforcement and the denial record

| R3 and R4 notes | Submission | Result |
|---|---|---|
| N1, first half. Where the Phase 1 denial record is kept | Private structured log `.private/audit/rights.jsonl`, outside the market transaction (SECURITY.md:22–26) | Answered |
| N7. Ignored path, no source values, a failed write denies the operation | TC-004b probes the path. The event has a closed list of fields and excludes filenames, values and free text. An unavailable sink returns AUDIT_UNAVAILABLE and blocks, TC-011c | All three conditions hold |
| N7. Rights from the first import | Matrix line 21 and plan line 32 | Aligned |
| N1, second half. Phases for three tables | `reports` in P03, `audit_events` in P05, `ai_reports` in P07 (DATA_DICTIONARY.md:11) | Answered |

A remark for the owner, not a finding. The condition asked for a durable record of denials. The proposal also records every permitted decision and blocks every operation, reads included, when the log cannot be written. That is stricter than the condition and consistent with the fail-closed rule in AGENTS.md. Its cost is one durable append per permitted operation. Keeping it, or limiting permitted-decision records to writes and disclosures, both satisfy AC-011.

P0-SEC-002 and P0-REQ-004 stay OPEN. Their checks are now specified (TC-004a, TC-004b) and the undefined term at SECURITY.md:10 is gone. They close when P01-T01.1 and P01-T01.2 deliver the lock file and the ignore rules.

### 4.6 The author's record

| Statement | Reviewer result |
|---|---|
| PROGRESS.md:60. R4 verdict, counts and report hash | Accurate |
| PROGRESS.md:62. R4 input digest reproduced, 8,040 distinct values in two written forms, combined estimates reproduce, individual shares span about 0.10% to 11.79% | Reproduced. See section 5 |
| PROGRESS.md:78–82. Design digest and command | Reproduced |
| PROGRESS.md:86. 43 paths, three private paths excluded, empty index, 277 links, earlier hashes retained | Equal to the reviewer's figures |
| PROGRESS.md:88. Fixtures recomputed. Implementation tests remain obligations of Phase 1 | Accurate |
| INDEX.md:13–14 | Accurate |
| All nine diagrams rendered offline | Author evidence. Nine blocks are present. The one changed line has the same form as its neighbours |

## 5. Correction to R4 section 5

R4 is not edited. R4 said that the per-constant share "is between 5 and 6 percent". That figure is the mean over the constants, not the range of the individual shares. The author's statement is correct.

| Set of constants | Individual share, all four windows | Mean | Chance of at least one match |
|---|---|---|---|
| The three on the matching line | 0.90% to 11.79% | 5.5% to 6.3% | 0.157 to 0.179 |
| All five in the committable set inside the file's price range | 0.10% to 11.79% | 4.9% to 5.3% | 0.223 to 0.243 |

The combined figures equal those in R4 to the precision given there. The author's formula at PROGRESS.md:62 is the reviewer's model. The conclusion is unchanged, and the author's point stands that the provenance of the fixture is the reason to keep the constant. The documents edited since R4 add no two-decimal constant inside the file's price range.

## 6. Regression checks

| Check | Result |
|---|---|
| Relative links in the 42 committable Markdown files | 277, 0 broken. No link to an ignored file, no absolute link |
| Mermaid blocks | 9 |
| Dictionary | 38 tables, 27 ER entities, all defined. `aggregate_inputs` is not a table |
| Dispositions | 15 rows, 8 APPROVED and 7 DEFERRED, unchanged |
| Ignored paths | `data/raw/`, `docs/DATA_QUALITY_REPORT.md`, `docs/reviews/V1_PHASE_0_REVIEW_REPORT.md`, each matched by its rule |
| `git add -A --dry-run` | 43 candidates before this report. None of the three private paths |
| Index and history | 0 entries. No commit |
| Restricted values | Scan of every committable Markdown file. The only exact match is the known synthetic constant in the redacted copy |
| Unchanged documents | No statement made stale by the amendment |

## 7. New findings and notes

No new finding.

Five reviewer notes are carried to findings that are already open. They do not change any severity. None precedes Phase 1 code.

| Note | Carried to | Due | Content |
|---|---|---|---|
| N8 | P0-DATA-003, snapshot part | Pre-P03 review | Calculated weekly and monthly bars have no revision row. The later rows `indicator_values`, `swing_points`, `swing_events`, `market_structure_events`, `zone_members`, `scenario_events` and `target_events` still identify a bar by `revision_id`. DATA_DICTIONARY.md:231 defers the typed reference. Define it with the P03 columns. Two P03 statements were dropped with the old market-inputs paragraph and should be restated there: the lock order of series before stream, and the parts of a lineage key |
| N9 | P0-DATA-003, Phase 1 part | P01-T01.5 to T01.7 and P01-T02.2, checked at the Phase 1 gate | State three details in the dictionary when the migrations are written. (a) The fields hashed into `definition_hash` and `profile_hash`. The other two digests are enumerated. (b) The allowed combinations of `is_final`, `withdrawn`, `validation` and `evidence_kind` as one invariant, and the `evidence_kind` of an administrative correction. Four columns carry two facts. (c) Whether a file rejected as a whole leaves a receipt row and uses a generation |
| N10 | P0-DATA-001, D03 | Real-data admission | Profiles are immutable editions and a series is bound to one profile. A longer calendar or a new exception is therefore a new edition, a new series and a re-import, and the knowledge history is split across the two series. This follows from D03 as written and is stated nowhere as a consequence. Decide at source admission whether it is acceptable for a routine calendar extension. Synthetic Phase 1 fixtures are not affected |
| N11 | P0-DATA-002, wording | Next edit of DATA_SOURCES.md | Line 64 says "Partials are preview-only". Line 63 stores a partial, TC-008a expects one stored partial revision and the dictionary has the evidence kind PARTIAL. Say instead that a stored partial is visible to preview and latest queries and never to completed-bar selection. Line 63 refers to "the two evidence types below" above a table of three |
| N12 | P0-TEST-002, P0-REQ-001 | P01-T02.8 | No child test names the thirteen PLAN §7 canonical fields as the required output of the daily query. Add the list to TC-008e so the projection in section 4.2 is tested. Give AUDIT_UNAVAILABLE an exit code in TC-011c |

Closed notes: N1, N5, N6 and N7. Still open from R3: N2 (pre-P05), N3 (before Phase 2) and N4 (release planning).

## 8. Findings and conditions

| ID | Severity | Status after R5 | Note |
|---|---|---|---|
| P0-DATA-002 | MEDIUM | **VERIFIED (R5)** | Section 4.3. Tests at P01-T02.5 and T02.6 |
| P0-DATA-003 | MEDIUM | OPEN | Phase 1 design verified. Open for TC-006a and the snapshot part. Notes N8, N9 |
| P0-DOC-001 | MEDIUM | OPEN | Phase 1 glossary verified. Open for the method documents before Phase 2 |
| P0-REQ-001 | MEDIUM | OPEN | Phase 1 slice verified. Open at the start of each later phase |
| P0-TEST-002 | LOW | OPEN | Phase 1 criteria verified. Open at the start of each later phase. Note N12 |
| P0-REQ-004, P0-SEC-002 | LOW | OPEN | Checks specified. Close in P01-T01 |
| P0-ARCH-001 | MEDIUM | VERIFIED (R3) | Amended boundary rechecked. Schema comparison at the Phase 1 gate |
| All others | — | Unchanged | See R3 section 8 |

Register totals: 24 OPEN, 7 VERIFIED.

| ID | Condition | Status after R5 |
|---|---|---|
| C1 | Ignore rules or relocation of restricted material before any commit | Met. Still holds |
| C2 | Owner profile, dispositions and status of the brief | Met, including the D05/D06 amendment. The owner confirms the amendment at G0 |
| C3 | Column-level definitions and table list for Phase 1 before the first migration | **Met at design level** |
| C4 | Finality rule for date-only files before the importer | **Met** |
| C5 | Phase 1 glossary terms and observable Phase 1 acceptance criteria before implementation | **Met** |
| C6 | Synthetic fixtures only until source rights and a session exception list are approved | Standing rule. Note N10 |
| C7 | No Phase 2, 3 or 4 start before the named method findings are resolved and re-reviewed | Standing rule |

A first commit of the 43 committable paths, plus this report and the updated index, remains safe with respect to restricted material, provided nothing is added with a forced add.

## 9. Not verified

- The owner's approval of the D05/D06 amendment, and the earlier owner selections. Author evidence is recorded. The owner confirms by signing G0.
- Mermaid rendering by execution. Author evidence is recorded. No renderer was available to the reviewer and none was downloaded.
- Byte identity of the archived brief with the owner's original attachment. Unchanged since R4.
- Any behaviour of software. No code, migration or test exists. Every test in the Phase 1 checklist is a future test.
- Items listed as NOT_VERIFIED in the first report, other than the brief. None was revisited.

## 10. Verdict

**APPROVED WITH CONDITIONS, unchanged.**

Conditions C1 to C5 are met. The C3 to C5 drafts are complete, mutually consistent and consistent with PLAN §§7–8, and the fixtures and boundary cases reproduce. No reviewer finding or condition stands between the owner and a G0 decision, or between a signed G0 and Phase 1 work on synthetic fixtures. The conditions that remain are standing rules: C6 for real data and C7 for Phases 2 to 4. Notes N9 and N12 are settled inside Phase 1 and checked at its gate. Notes N8 and N10 are settled before P03 and at real-data admission.

This verdict is a recommendation. It does not sign G0 and does not authorize Phase 1. Only the project owner can approve the gate, name the scope of the next phase, and accept risk on a material finding.
