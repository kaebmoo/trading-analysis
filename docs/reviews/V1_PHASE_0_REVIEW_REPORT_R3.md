# V1 · Phase 0 re-review R3

Independent re-review · 2026-12-05 (Asia/Bangkok) · [Review index](../REVIEW_REPORT.md) · [Documentation index](../INDEX.md)

Reviewer: independent AI reviewer (Claude), the same reviewer as the first review and R2. This is a delta review of the corrections submitted after [R2](V1_PHASE_0_REVIEW_REPORT_R2.md). The first report remains the baseline for every finding not discussed here.

This report contains no values from the supplied CSV and is intended to be committable.

## 1. Summary and verdict

**Verdict: APPROVED WITH CONDITIONS, unchanged.**

- The author submitted four findings as RESOLVED. All four are now **VERIFIED**: P0-ARCH-001, P0-REQ-002, P0-REQ-003 and P0-REQ-005.
- **Condition C2 is met.** Every finding that the first report scheduled for "G0 sign-off" is VERIFIED. No reviewer finding now stands between the owner and a G0 decision.
- Conditions C3 to C5 are outstanding. They still come before Phase 1 implementation. C6 and C7 are standing rules.
- No new finding. Four reviewer notes are attached to findings that are already open (section 7).
- The brief-related part of TC-002, NOT_VERIFIED in the first report, has been walked against the archived brief and passes.

Counts after this re-review: 0 CRITICAL, 0 HIGH, 17 MEDIUM (14 OPEN, 3 VERIFIED), 11 LOW (9 OPEN, 2 VERIFIED), 3 INFORMATIONAL (2 OPEN, 1 VERIFIED).

This verdict is a recommendation. It does not sign G0 and does not authorize Phase 1.

## 2. Scope and evidence revision

In scope: every file that changed since R2, the two new files, the four submitted corrections, TC-002 against the archived brief, and regression checks on links, traceability joins, ignore rules and restricted values. Out of scope: re-deriving results for unchanged documents, implementation, edits to reviewed documents, commits.

Git `master` still has zero commits and an empty index, so state is pinned by hash.

| Item | SHA-256 |
|---|---|
| Committable set at R3, 41 paths from `git add -A --dry-run`, before this report was added | `27c8a1221df24772ecaf2c90e691464cace9a096802c4d75adc9ee746e4639f7` (hash of the sorted per-file hash listing) |
| PLAN.md, prompt.md, reviewer.md, supplied CSV | Unchanged. Equal to the values in PHASE_0_SUMMARY.md:19–24 |
| `.gitignore` | `381cb39eea9b56151f02e5562538f7a5fd19fea35c4951c2fd1e16b365b5076c`, unchanged since R2 |
| First report, private original | `a507457f154a33e857861a50a40b1a04d67e08b6c623e6a8f16bedc6153ca532`, unchanged |
| First report, redacted copy | `ea7839e69ce2bd04ff49fa67f3098e7ae7cbaacfaa56c3b5f4462106234ad4ce` |
| R2 report | `af5472f81bbdb8339a337f6ee851e409752b4343250f71be65673b890e04a71e` |
| docs/PHASE_0_BRIEF.md | `07efe63bd9f3cc352b43f5b053fceff3a97a6e39607fa8eedb04a7feab6660bd` |

There is no Git history to diff against. For line-level comparison the reviewer recovered the earlier text of each edited document from the reviewer's own record of the first review and R2.

## 3. What changed since R2

| File | Change |
|---|---|
| docs/PHASE_0_BRIEF.md | New. 876 lines, 21 numbered sections |
| docs/reviews/V1_PHASE_0_REVIEW_REPORT_R1_REDACTED.md | New. Author-prepared copy of the first report |
| docs/DECISIONS.md | Header and D15 context reworded. New sections "C2 · V1 operating profile" (lines 29–42) and "C2 · Individual dispositions" (lines 44–64) |
| docs/DATA_DICTIONARY.md | New "Phase 1 storage boundary" (lines 7–11). Manifest row and a replay paragraph (lines 70, 72). ER cardinality of manifest items made optional (line 32). `work_id` nullable on `analysis_runs` and `backtest_runs`, with a request key on the latter (lines 81, 105) |
| docs/ARCHITECTURE.md | New "V1 operating profile" section (lines 7–9) |
| docs/ACCEPTANCE_CRITERIA.md | Line 9 links the brief and asks the reviewer to check its hash and revisit TC-002 |
| docs/INDEX.md | Three "Read first" entries: brief with hash, redacted copy, R2 (lines 9–11) |
| docs/PROGRESS.md | R2 result, owner record after R2, outstanding conditions |
| docs/REVIEW_REPORT.md | Author section "Author corrections after R2", four statuses set to RESOLVED, checklist ticks |

Not changed: `.gitignore`, PLAN.md, every methodology document, REQUIREMENTS.md, REQUIREMENTS_TRACEABILITY.md, DEVELOPMENT_PLAN.md, SECURITY.md, API_DESIGN.md, DATA_SOURCES.md and the remaining package documents.

## 4. Verification of the four corrections

### 4.1 P0-ARCH-001 · V1 operating profile and proportionality — VERIFIED

| Acceptance criterion from the first report | Evidence | Result |
|---|---|---|
| A decision record lists the profile: users, deployment, data sources, upload cadence | DECISIONS.md:31. One user, own machine, SQLite, occasional manual CSV uploads, one upload may span many sessions, no unattended daily feed | Pass |
| Each mechanism is marked required for V1 or deferred behind a stated trigger | DECISIONS.md:35–42, six rows with a local V1 design and a trigger for more complexity | Pass at mechanism-group level |
| The Phase 1 table list reflects the profile | DATA_DICTIONARY.md:9. Eight application tables, each assigned to a Phase 1 task | Pass |

Mapping of the first report's evidence to the recorded allocation:

| Mechanism questioned in the first report | Recorded allocation | Result |
|---|---|---|
| 39 tables against 22 in PLAN §15 | Eight tables in Phase 1. The rest arrive with their phase: analysis history and manifests in P03, backtest storage in P04, asynchronous work in P05, scheduling and delivery in P08 | Dispositioned. See note N1 |
| Three evaluation modes, streams, branches, lineages | Modes approved under D04. Analysis history allocated to P03 | Dispositioned at group level |
| Leases, fencing tokens, outbox | Inline CLI work. Durable jobs in P05, one scheduler in P08. Leases and fencing only where jobs can be reclaimed or processes compete | Deferred behind a trigger |
| Four permission levels, per-principal scoping and quotas | Loopback API, owner credentials, read-only grants. A shared deployment needs separately reviewed identities and quotas. Contract detail deferred to the pre-P05 review (D12) | Deferred behind a trigger. See note N2 |
| Rights subsystem with a grants engine | Per-series allowed uses and destinations in private settings. A multi-user grants service needs another approved profile | Deferred behind a trigger |
| `manifest_items` growth of millions of rows per configuration | Inputs reconstructed from immutable revisions, generation, cutoff, pinned selection policy and an ordered membership hash. Explicit item rows only where the pinned query cannot reproduce the set | Resolved in design |

All four simplifications that the first report offered as candidates were adopted: manifest by watermark and digest, one owner credential plus read-only access, per-series destination settings, inline jobs.

Consistency checks, all passing:

- The eight tables are `instruments`, `session_profiles`, `series` (P01-T01), `data_imports`, `data_quality_issues`, `market_data`, `market_data_revisions` (P01-T02) and `aggregate_inputs` (P01-T03). P01-T04 adds none. Each is defined in the dictionary. The split matches the P01 deliverables in DEVELOPMENT_PLAN.md and PLAN §31.1, which places historical data in Phases 1–2 and database design for historical state in Phases 3–4.
- The dictionary still defines 39 unique tables. All 27 entities in the ER diagram are defined.
- The manifest change is coherent across DECISIONS.md:39, DATA_DICTIONARY.md:32, 70 and 72. Replay recomputes the selection, compares the ordered membership hash and fails closed on a mismatch. A fully enumerated oracle is required in tests.
- Inline runs are representable: `work_id` is nullable and uniqueness moves to a request key (DATA_DICTIONARY.md:11, 81, 105). ARCHITECTURE.md:9 states that the worker sequence applies only when durable jobs are enabled.

The first report's verification test compares the decision record with the Phase 1 migration. No migration exists yet. That comparison is carried to the Phase 1 gate and added to the checklist.

### 4.2 P0-REQ-002 · The brief — VERIFIED

- The file exists, is linked from INDEX.md:9 and its SHA-256 equals the value printed there.
- The package contains 22 occurrences of the term outside the brief itself. Each now resolves to the archived file or describes it as historical input.
- INDEX.md:9 labels the brief as historical input and points to PROGRESS.md for current authority. That prevents a later agent from treating its Phase 0 instructions as live.

Internal corroboration that this is the document the package cites:

| Package reference | Brief |
|---|---|
| TC-002, "brief §§5–14" | Sections 5 to 14 are roadmap, principles, architecture deliverables, methodology, dataset inspection, database, continuous analysis, backtesting, required documents and development plan |
| D01, "brief illustrates prefixed IDs" | Section 14 gives `V1-P00-T01` style examples |
| PRODUCT_ROADMAP.md:13, five additions to PLAN §31 | ETFs, additional commodities, issuer data, statistical forecasting and portfolio risk analysis are in section 5 and absent from PLAN §31.3–31.6 |
| Nine diagrams | Section 7 names the same nine |
| PHASE_0_SUMMARY.md, 17 numbered parts | Section 20 lists the same 17 |

**TC-002 revisited against the brief.** Required result of AC-002: nine diagrams, formula fixtures, revision lifecycle and four future gates present. All four were verified in the first report. The walk against sections 5 to 14:

| Brief section | Result |
|---|---|
| 5 Roadmap | All 19 V1 scope items map to Phases 1–9. V2–V5 scope and architecture considerations are present in PRODUCT_ROADMAP.md and the five concept documents. All 18 named MCP tools appear in MCP_ARCHITECTURE.md. See note N4 |
| 6 Principles | Consistent. Modular monolith evaluated and selected (D05). No microservices, distributed queues or orchestration platform |
| 7 Architecture deliverables | All 27 areas are covered. Nine Mermaid blocks, matching the nine named diagrams |
| 8 Methodology | All listed methods are defined, as assessed in section 6.3 of the first report. See note N3 on two of the thirteen documentation attributes |
| 9 Dataset inspection | Covered by the private quality report, verified in section 8.1 of the first report. Not re-run |
| 10 Database | All 21 logical schemas are in the dictionary. The 12 future boundaries are conceptual only. Keys, indexes, retention and migration principles are stated. Column-level detail is already P0-DATA-003 |
| 11 Continuous analysis | All 12 workflows and the six-step December example are present in ARCHITECTURE.md. Future values are labelled hypothetical |
| 12 Backtesting | All 16 topics present. Every metric has a denominator |
| 13 Required documents | All 33 listed documents and the index exist. The quality report is local-only under the rights policy |
| 14 Development plan | Ten phases, statuses and a high-level V2–V5 roadmap present. Each of the 13 per-phase attributes is present in compressed form, already P0-REQ-001. The `V1-` prefix is an alias under D01 |

A spot check outside sections 5 to 14 found no conflict: the traceability chain of section 15, the agent-instruction topics of section 16, the decision and risk fields of section 18 and the report outline of section 20 are all met.

Not verified: that the file is byte-identical to the owner's original attachment. The reviewer has no access to the attachment. The author's statement stands as recorded.

### 4.3 P0-REQ-003 · Owner dispositions — VERIFIED

- DECISIONS.md:48–64 holds 15 rows with unique IDs D01 to D15. Eight are APPROVED with a stated scope (D01–D06, D14, D15). Seven are DEFERRED to a named milestone (D07–D13). Each row carries approver role and date.
- The same record appears in PROGRESS.md:45. The two agree.
- Acceptance criterion: no decision that Phase 1 depends on remains without disposition. Phase 1 depends on D01, D02, D03, D04, D05, D06, D13 and D15. All have one. D13 is deferred to P01-T04 admission, with CSV and mock contracts in the meantime.
- The ambiguity named in the first report is removed: D08, D10 and D11 are explicitly deferred, and the D02 hold is explicitly approved.
- DECISIONS.md:46 states that G0 and Phase 1 authorization remain pending. The record does not approve the gate.

Limit of this verification: the reviewer read the record. Whether each row matches what the owner decided is for the owner to confirm, most simply by signing G0 with a reference to this table.

### 4.4 P0-REQ-005 · Redacted copy of the first report — VERIFIED

The reviewer compared the author-prepared copy with the private original.

- Both files have 915 lines. Seven lines differ: 1, 7, 200, 201, 210, 211 and 363. This equals the author's statement.
- Lines 1 and 7 identify the edition. Lines 200, 201, 210 and 211 are in section 8.1. Line 363 is the evidence line of P0-DATA-001. In each, a value or percentage derived from individual records is replaced by a bracketed "withheld" marker. No finding, severity, correction, acceptance criterion, verdict or condition is altered.
- All 29 findings are present with the same IDs and severities: 17 MEDIUM, 9 LOW, 3 INFORMATIONAL.
- From line 840 to the end, which holds Appendices A and B, the files are identical.
- The copy is not ignored, appears in the dry run, and every relative link to it resolves. No committable file links to an ignored file.
- None of the eight withheld values appears in any committable file.

**The reviewer confirms this copy as a faithful redacted edition of the first report.** It is pinned by the hash in section 2. The correction in R2 asked the reviewer to issue the edition. The owner authorized the author to prepare it instead. Line-level comparison by the reviewer gives the same assurance.

What the copy still says about the supplied file: byte size and hash, header names, row and weekday counts, date range, the dates of four holiday-dated rows, the file line and date of the single zero-range row, and aggregate counts. It contains no price and no per-record change, range or gap figure. That matches the redaction rule stated on its line 7 and the level of detail already present in PHASE_0_SUMMARY.md. A stricter rule is the owner's choice.

One observation from a wider scan. The reviewer compared every numeric token in the 40 committable Markdown files with all 16,080 price strings in the supplied file. One token matched: a constant in the synthetic fixtures of Appendix A. The reviewer wrote it as a made-up value, it is also in the private original, and it has no date or field label. For the fixture concerned the chance of such a collision is roughly one in six. It is a coincidence and not a quotation. The value is not named here, because naming it would confirm a file value. No action is needed. If the owner wants a literal zero-match scan, a later edition can change that constant.

## 5. Regression checks

| Check | Result |
|---|---|
| Relative links in the 40 committable Markdown files | 234, 0 broken. Equal to the author's count |
| Requirement, matrix, task and test joins | Unchanged. 47 requirements, 47 matrix rows, 30 tasks, 47 test and criterion pairs, 3 DONE and 27 TODO |
| Mermaid blocks | 9. The one changed line (DATA_DICTIONARY.md:32) has the same form as its neighbours. Rendering not executed, see section 9 |
| Ignored paths | `data/raw/`, `docs/DATA_QUALITY_REPORT.md`, `docs/reviews/V1_PHASE_0_REVIEW_REPORT.md`, each matched by its rule |
| `git add -A --dry-run` | 41 candidates before this report. Both new documents included. None of the three private paths |
| Index and history | 0 entries. No commit |
| C1 and P0-SEC-001 | Still hold |
| Author edits to the review index | Statuses set to RESOLVED and checklist ticks, which is the author's role. Conditions C2 and C6 were reworded to record status. Their meaning is preserved. No reviewer verdict, severity or finding text was altered |

## 6. New findings

None.

## 7. Reviewer notes carried to open findings

These are inputs to findings that are already open. They do not change any severity.

| Note | Carried to | Content |
|---|---|---|
| N1 | P0-DATA-003, P0-TEST-002 (C3, C5) | AC-011 requires a denied operation to be audited with its reason, in P01-T04. `audit_events` is not one of the eight Phase 1 tables, and the storage boundary assigns no phase to `audit_events`, `reports` or `ai_reports`. When the Phase 1 columns and criteria are written, state where the Phase 1 denial record is kept (a table or a structured log) and give those three tables a phase |
| N2 | Pre-P05 review (D12) | SECURITY.md:9 and 15 and the permission column of API_DESIGN.md:13–37 still describe four permission levels and per-principal limits. The C2 allocation governs. Reconcile both documents with the profile when D12 is decided |
| N3 | P0-DOC-001, Phase 2 part | Brief section 8 asks for thirteen attributes per method. Limitations and output shape are stated only indirectly (D07, the risk register, "proposed" labels). Add them when the method documents are revised before Phase 2 |
| N4 | P0-ROADMAP-001 | The source of the roadmap items beyond PLAN §31 is now traceable to brief section 5, and D14 approves those boundaries subject to separate release gates. Two brief items, cross-asset intelligence (V4) and cross-asset investment research (V5), are covered only implicitly. Confirm at release planning |

A further clarification for the owner record, not a finding: six decisions, D07 to D12, are deferred to a "pre-Pnn review". The development plan defines review gates at the end of each phase. State once that each deferred decision is taken at the gate of the preceding phase, so the two vocabularies meet.

## 8. Status of all findings

| ID | Severity | Status after R3 | Note |
|---|---|---|---|
| P0-SEC-001 | MEDIUM | VERIFIED (R2) | Still holds |
| P0-ARCH-001 | MEDIUM | **VERIFIED (R3)** | Section 4.1. Migration check carried to the Phase 1 gate |
| P0-REQ-002 | MEDIUM | **VERIFIED (R3)** | Section 4.2 |
| P0-DATA-003 | MEDIUM | OPEN | Table list now stated. Column-level definitions absent. Note N1 |
| P0-DATA-002 | MEDIUM | OPEN | Import contract unchanged |
| P0-DOC-001 | MEDIUM | OPEN | No glossary. Note N3 |
| P0-REQ-001 | MEDIUM | OPEN | Register and plan unchanged |
| P0-DATA-001 | MEDIUM | OPEN | No session profile |
| P0-QUANT-001 to 005 | MEDIUM | OPEN | Method documents unchanged. D07 deferred to the pre-P02 review |
| P0-TEST-001 | MEDIUM | OPEN | Testing strategy unchanged |
| P0-TEMPORAL-001 | MEDIUM | OPEN | D08 deferred to the pre-P03 review |
| P0-BACKTEST-001, 002 | MEDIUM | OPEN | D09 deferred to the pre-P04 review |
| P0-QUANT-006 to 008 | LOW | OPEN | Method documents unchanged |
| P0-ARCH-002, P0-BACKTEST-003, P0-AI-001, P0-TEST-002, P0-REQ-004 | LOW | OPEN | Unchanged. Note N1 on P0-TEST-002 |
| P0-REQ-003 | LOW | **VERIFIED (R3)** | Section 4.3 |
| P0-REQ-005 | LOW | **VERIFIED (R3)** | Section 4.4 |
| P0-SEC-002 | LOW | OPEN | Ignore rules unchanged. Due in P01-T01 |
| P0-DATA-004 | INFORMATIONAL | OPEN | D02 hold approved. No rights-cleared source yet |
| P0-ROADMAP-001 | INFORMATIONAL | OPEN | Note N4 |
| P0-QUANT-009 | INFORMATIONAL | VERIFIED | Unchanged |

## 9. Conditions

| ID | Condition | Status after R3 |
|---|---|---|
| C1 | Ignore rules or relocation of restricted material before any commit | Met. Verified in R2, still holds |
| C2 | Owner records the V1 operating profile, a disposition for D01–D15 and the status of the brief | **Met.** Verified in section 4 |
| C3 | Column-level definitions and table list for Phase 1 before the first migration | Outstanding. The table list is stated, the columns are not |
| C4 | Finality rule for date-only files before the importer | Outstanding |
| C5 | Phase 1 glossary terms and observable Phase 1 acceptance criteria before implementation | Outstanding |
| C6 | Synthetic fixtures only until actual source rights and a session exception list are approved | Standing rule. D02 hold approved by the owner. No real data was ingested |
| C7 | No Phase 2, 3 or 4 start before the named method findings are resolved and re-reviewed | Standing rule. Consistent with the D07, D08 and D09 deferrals |

C3 to C5 are documentation tasks that precede Phase 1 code. Whether they are completed before the G0 signature, or as the first authorized step after it and before any code, is the owner's decision. In either case the first report requires an independent review of them before the first migration.

A first commit of the 41 committable paths, plus this report and the updated index, remains safe with respect to restricted material, provided nothing is added with a forced add.

## 10. Not verified

- The owner's selections and dispositions themselves. The reviewer read their record in DECISIONS.md and PROGRESS.md.
- Byte identity of the archived brief with the owner's original attachment.
- Mermaid rendering by execution. No renderer was available to the reviewer and none was downloaded. The author reports rendering all nine diagrams.
- Byte identity of the unchanged documents with their R2 content. Inferred from modification times earlier than R2.
- Items listed as NOT_VERIFIED in the first report, other than the brief. None was revisited.

## 11. Verdict

**APPROVED WITH CONDITIONS, unchanged.**

The corrections for P0-ARCH-001, P0-REQ-002, P0-REQ-003 and P0-REQ-005 are verified. Conditions C1 and C2 are met. The findings scheduled for G0 are closed, so the G0 decision now rests with the owner alone. Conditions C3 to C5 must be met and independently reviewed before Phase 1 code. C6 and C7 continue to apply.

This verdict is a recommendation. It does not sign G0 and does not authorize Phase 1. Only the project owner can approve the gate, and only the owner can accept risk on a material finding.
