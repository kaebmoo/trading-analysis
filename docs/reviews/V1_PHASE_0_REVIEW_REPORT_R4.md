# V1 · Phase 0 re-review R4

Independent re-review · 2026-12-05 (Asia/Bangkok) · [Review index](../REVIEW_REPORT.md) · [Documentation index](../INDEX.md)

Reviewer: independent AI reviewer (Claude), the same reviewer as the first review, R2 and R3. This is a delta review of the author's record made after [R3](V1_PHASE_0_REVIEW_REPORT_R3.md). The first report remains the baseline for every finding not discussed here.

This report contains no values from the supplied CSV and is intended to be committable.

## 1. Summary and verdict

**Verdict: APPROVED WITH CONDITIONS, unchanged.**

- The author submitted no finding as RESOLVED in this round. No finding changes status.
- Three documents were edited: DECISIONS.md, INDEX.md and PROGRESS.md. All edits are accurate. One open checklist item is closed: the timing of the deferred decisions is now stated.
- The author's check of the R3 evidence digest was reproduced independently. It also shows that the other 37 committable files are byte-identical to the R3 input.
- The author proposed three test cases for the C3 to C5 review. All three are sound and consistent with the existing contracts. Each exposes a point the contracts leave open. They are carried to open findings as notes N5 to N7.
- Two statements in R3 are corrected in section 5. The author was right that the collision estimate had no stated model. Neither correction changes a result.
- Conditions C1 and C2 remain met. C3 to C5 remain outstanding and precede Phase 1 code. C6 and C7 are standing rules.

Counts are unchanged: 0 CRITICAL, 0 HIGH, 17 MEDIUM (14 OPEN, 3 VERIFIED), 11 LOW (9 OPEN, 2 VERIFIED), 3 INFORMATIONAL (2 OPEN, 1 VERIFIED).

This verdict is a recommendation. It does not sign G0 and does not authorize Phase 1.

## 2. Scope and evidence revision

In scope: the three files edited since R3, the author's checks recorded in PROGRESS.md, the author's proposed test cases, and regression checks on links, traceability joins, ignore rules and restricted values. Out of scope: re-deriving results for unchanged documents, implementation, edits to reviewed documents, commits.

Git `master` still has zero commits and an empty index, so state is pinned by hash.

| Item | SHA-256 |
|---|---|
| Committable set at R4, 42 paths from `git add -A --dry-run`, before this report was added | `a9405b3c81bc8edccd69c12617c68432f3c83576d5930aceb9d574e9bfe24d42` (hash of the sorted per-file hash listing) |
| docs/DECISIONS.md | `6378e8a6d8197f0629351d1049750249d4d7c385add300ac0cf4b1c22c1f8e50` |
| docs/INDEX.md | `346b5ad1cd6edb52b3d5fb22185220b7da79632e74ee4eb8780baf403f313e0a` |
| docs/PROGRESS.md | `475af399d5331e2a438395ff23d875f6dc2da5f0298fefe5ba516a85b4f05adc` |
| R3 report | `fd3df95cb5cdfdda67c9c8afbda0f7f6f7895dd62bb8fc4a42eec879034f6385`, equal to the value in PROGRESS.md:53 |
| `.gitignore`, both editions of the first report, R2 report, archived brief | Unchanged. Equal to the values in R3 section 2 |

## 3. What changed since R3

| File | Change |
|---|---|
| docs/DECISIONS.md | One paragraph added at line 68 on when the deferred decisions are taken |
| docs/INDEX.md | Line 10 now says the redacted copy was confirmed in R3. Line 12 adds the R3 report |
| docs/PROGRESS.md | R3 result (lines 47–49), author checks (51–56), conditions table without C2 (58–66), author follow-up for the C3–C5 review (68–73) |

Not changed: every other committable file, including the review index and all earlier review reports. The author did not edit the reviewer's register.

## 4. Verification

### 4.1 Document edits

| Statement | Evidence | Result |
|---|---|---|
| DECISIONS.md:68. D07–D12 and the D15 operating budgets are decided at the exit gate of the preceding phase. D13 at P01-T04 admission. D03 real-data decisions at source admission | Agrees with the dispositions at DECISIONS.md:50–64, with the "Review gate" that ends every phase in DEVELOPMENT_PLAN.md, and with C7 | Accurate. Closes the clarification requested at the end of R3 section 7 |
| INDEX.md:10 and 12 | R3 section 4.4 and section 1 | Accurate |
| PROGRESS.md:49. Four findings VERIFIED, C1 and C2 met, 6 of 31 verified, 14 MEDIUM, 9 LOW and 2 INFORMATIONAL open, G0 pending | Register: 25 OPEN, 6 VERIFIED | Accurate |
| PROGRESS.md:62. C3–C5 need independent review before any Phase 1 code, including migrations | R3 section 9 | Accurate |
| PROGRESS.md:66. Summary of notes N1–N4 | R3 section 7 | Accurate |
| PROGRESS.md:73. Approval of the D01–D15 dispositions neither accepts residual risk nor authorizes implementation | DECISIONS.md:46, and the rule that only the owner sets ACCEPTED_RISK | Accurate |

### 4.2 Author checks on the R3 package

| Author statement, PROGRESS.md:53–56 | Reviewer result |
|---|---|
| The 41-path R3 input digest was reconstructed and equals R3 section 2 | **Reproduced.** The reviewer restored its own record of the four files edited since (review index, DECISIONS.md, INDEX.md, PROGRESS.md), removed the R3 report and obtained the same digest |
| 42 eligible files after R3, 239 working links, joins reconciled, three private paths ignored, empty index | Equal to the reviewer's figures after R3 |
| Redacted copy differs from the original on seven lines, appendices match, one numeric token matches a synthetic constant | Equal to R3 section 4.4 |
| The C2 selections match the owner's session responses | Author evidence. Not reproducible by the reviewer. The owner confirms it by signing G0 |
| The archived brief equals the original attachment byte for byte | Author evidence. The reviewer has no access to the attachment |
| All nine diagrams rendered to SVG with Mermaid 11.12.0 | Author evidence. No renderer was available to the reviewer and none was downloaded |
| The probability quoted in R3 lacks a stated sampling model | Correct. See section 5 |

The last three "author evidence" rows were NOT_VERIFIED in R3. They now have a recorded author check. They are still not independently verified.

### 4.3 Author follow-up cases for the C3–C5 review

These are proposals in PROGRESS.md:70–72. They change no acceptance case yet. The reviewer checked each against the current contracts.

| Case | Contract it meets | Assessment |
|---|---|---|
| A file exported before the session close and first uploaded after close plus grace. Receipt alone must not finalize the last row. A repeat of the same bytes keeps it partial. A fresh confirmation finalizes unchanged values once | DATA_SOURCES.md:44–45: partial to final is a revision even at the same price, and an identical retry is a replay with zero writes. DATA_DICTIONARY.md:65: the import request digest covers bytes and interpretation | Sound. It shows that the example rule in the first report is not sufficient. See note N5 |
| A daily revision under a final week and month is withdrawn. Neither stale aggregate stays eligible at the new cutoff. The old cutoff still reproduces the original children. A crash between the daily and the derived write is tested | DATA_DICTIONARY.md:16: a withdrawal cannot resurrect an older final, and aggregates use the exact eligible children. DATA_SOURCES.md:54: a period is final only when every expected session is present and final | Sound. The contracts do not yet say how a stored aggregate loses eligibility or whether both writes share one generation. See note N6 |
| A use is denied before storage or disclosure, including in P01-T02. The sanitized reason and a correlation ID survive outside the rolled-back import. If the audit sink is unavailable, access stays denied | AC-011. D12: enforce data rights from P01. DEVELOPMENT_PLAN.md:27: gate all data by rights from the first import | Sound and fail-closed. It answers the first half of note N1 as a proposal. See note N7 |

## 5. Corrections to R3

R3 is not edited. These corrections apply to its section 4.4, last paragraph.

**Collision estimate.** R3 gave "roughly one in six" without a model. The model is this. Each synthetic constant is treated as an independent uniform draw on the 0.01 grid within a window around its own value. Its match probability is the share of grid points in that window that are price values in the supplied file. The chance of at least one match is one minus the product of the complements. For half-windows of 10, 25, 50 and 100 price units the per-constant share is between 5 and 6 percent.

| Set of constants | Constants | Chance of at least one match |
|---|---:|---|
| The line that holds the matching constant | 3 | 0.16 to 0.18, about one in six. This is the R3 figure |
| Every two-decimal constant in the committable set that lies inside the file's price range | 5 | 0.22 to 0.24, about one in four |

The second row is the better answer to "how likely was a match anywhere". The conclusion stands: one match among five such constants is unremarkable, and the constant has no date or field label.

**Count of price strings.** R3 said the scan covered "all 16,080 price strings". The file holds 8,040 distinct price values. The scan tested each in two written forms, with and without a thousands separator. The coverage of the scan is unaffected.

A remark on wording, not a finding: PROGRESS.md:55 names the fixture that holds the matching constant. Together with the redacted copy this narrows the match to a few undated values. The reviewer regards that as inside the redaction rule on line 7 of the copy. A stricter rule is the owner's choice.

## 6. Regression checks

| Check | Result |
|---|---|
| Relative links in the 41 committable Markdown files | 240, 0 broken. Equal to the author's count. No link to an ignored file, no absolute link |
| Requirement, matrix, task and test joins | Unchanged. 47 requirements, 47 matrix rows, 30 tasks, 47 test and criterion pairs, 3 DONE and 27 TODO |
| Mermaid blocks | 9, in unchanged files |
| Dictionary | 39 tables, 27 ER entities, eight Phase 1 tables, unchanged |
| Dispositions | 15 rows, 8 APPROVED and 7 DEFERRED, unchanged |
| Ignored paths | `data/raw/`, `docs/DATA_QUALITY_REPORT.md`, `docs/reviews/V1_PHASE_0_REVIEW_REPORT.md`, each matched by its rule |
| `git add -A --dry-run` | 42 candidates before this report. None of the three private paths |
| Index and history | 0 entries. No commit |
| Restricted values | None of the eight withheld values in any committable file. The scan result of R3 is unchanged |

## 7. New findings and notes

No new finding.

Three reviewer notes are carried to findings that are already open. They do not change any severity.

| Note | Carried to | Content |
|---|---|---|
| N5 | P0-DATA-002 (C4) | The first report offered an example rule: a row is final when receipt is at or after session end plus grace. The author's stale-export case shows that this is necessary and not sufficient, because a date-only file carries no capture time. The rule written for C4 needs evidence that the export was taken after the close. Two kinds are available without new machinery: a later session row in the same file, or an explicit operator confirmation of the export time that is part of the import request digest, so that a fresh confirmation is a new import and a repeat is a replay. Read the first report's acceptance criterion "re-importing after the session end yields a final revision" as "re-importing a fresh export" |
| N6 | P0-DATA-003, P0-TEST-002 (C3, C5) | State how a derived weekly or monthly bar loses eligibility when a child is withdrawn or revised, and whether the daily and derived writes are published in one generation. If derived bars are computed at selection time from the eligible children, which DATA_DICTIONARY.md:16 already permits for replay, the stale-aggregate and crash cases pass by construction. Whether Phase 1 stores derived bars is then a C3 choice for the owner, because `aggregate_inputs` is in the approved allocation |
| N7 | P0-REQ-001, P0-TEST-002 (C5), with N1 | The matrix assigns TC-011 and NFR-RIGHTS-001 to P01-T04. The plan and D12 gate rights from the first import, which is P01-T02. Align the task mapping when Phase 1 tasks are split. A private structured log is a proportionate place for the Phase 1 denial record under the single-owner profile, provided its path is ignored (P0-SEC-002), it holds no source values and a write failure denies the operation. The second half of N1 is still open: `audit_events`, `reports` and `ai_reports` have no assigned phase |

One procedural point. The three cases exist only in PROGRESS.md. When C4 and C5 are written, move them into ACCEPTANCE_CRITERIA.md under TC-007, TC-008, TC-009 and TC-011 so that the matrix carries them.

## 8. Findings and conditions

No status changed. The table in R3 section 8 remains current. Register totals: 25 OPEN, 6 VERIFIED.

| ID | Condition | Status after R4 |
|---|---|---|
| C1 | Ignore rules or relocation of restricted material before any commit | Met. Still holds |
| C2 | Owner profile, D01–D15 dispositions and status of the brief | Met. Verified in R3 |
| C3 | Column-level definitions and table list for Phase 1 before the first migration | Outstanding. Notes N1, N6 |
| C4 | Finality rule for date-only files before the importer | Outstanding. Note N5 |
| C5 | Phase 1 glossary terms and observable Phase 1 acceptance criteria before implementation | Outstanding. Notes N6, N7 |
| C6 | Synthetic fixtures only until source rights and a session exception list are approved | Standing rule |
| C7 | No Phase 2, 3 or 4 start before the named method findings are resolved and re-reviewed | Standing rule. DECISIONS.md:68 now states the matching decision points |

A first commit of the 42 committable paths, plus this report and the updated index, remains safe with respect to restricted material, provided nothing is added with a forced add.

## 9. Not verified

- The owner's selections and dispositions themselves, and their match to the owner's session responses. Author evidence is recorded.
- Byte identity of the archived brief with the owner's original attachment. Author evidence is recorded.
- Mermaid rendering by execution. Author evidence is recorded.
- Items listed as NOT_VERIFIED in the first report, other than the brief. None was revisited.

Byte identity of the 37 files not edited since R3 is now verified by the reproduced digest.

## 10. Verdict

**APPROVED WITH CONDITIONS, unchanged.**

The author's record of R3 is accurate and the R3 evidence digest is reproducible. Conditions C1 and C2 are met. No reviewer finding stands between the owner and a G0 decision. Conditions C3 to C5 must be met and independently reviewed before Phase 1 code, including the first migration. The three cases proposed by the author belong in that work. C6 and C7 continue to apply.

This verdict is a recommendation. It does not sign G0 and does not authorize Phase 1. Only the project owner can approve the gate, and only the owner can accept risk on a material finding.
