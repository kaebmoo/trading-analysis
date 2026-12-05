# V1 · Phase 0 re-review R6

Independent re-review · 2026-12-05 (Asia/Bangkok) · [Review index](../REVIEW_REPORT.md) · [Documentation index](../INDEX.md)

Reviewer: independent AI reviewer (Claude), the same reviewer as the first review and R2 to R5. This is a delta review of the edits made after [R5](V1_PHASE_0_REVIEW_REPORT_R5.md): the record of the owner's G0 decision, the owner's amendment to rights logging, and the corrections for notes N11 and N12. The first report remains the baseline for every finding not discussed here.

This report contains no values from the supplied CSV and is intended to be committable.

## 1. Summary and verdict

**Verdict: APPROVED WITH CONDITIONS, unchanged.**

- The owner's approval of G0 for Phase 0 only is recorded consistently. Every document that states the gate also states that Phase 1 needs a separate owner authorization. This split is stricter than PLAN §31.1 and compatible with it.
- The rights logging amendment is recorded as an owner decision with old and new behaviour. It is carried through the security policy, the import contract, the matrix, the risk register and the acceptance cases. No statement of the R5 behaviour remains. The policy and the case table agree in every situation the reviewer encoded.
- Notes N11 and N12 are corrected and closed.
- Nothing in this round changes the Phase 1 tables, the finality rule, the task list or a fixture.
- No new finding, no new note and no change of status.

Counts are unchanged from R5: 0 CRITICAL, 0 HIGH, 17 MEDIUM (13 OPEN, 4 VERIFIED), 11 LOW (9 OPEN, 2 VERIFIED), 3 INFORMATIONAL (2 OPEN, 1 VERIFIED).

The planning package is complete, approved at G0 by the owner's record, and usable as the basis for Phase 1. No reviewer condition stands before Phase 1 work on synthetic fixtures. Phase 1 starts only on the owner's explicit instruction. This verdict is a recommendation and does not give that instruction.

## 2. Scope and evidence revision

In scope: the fourteen files edited since R5 and regression checks. Out of scope: implementation, edits to reviewed documents, commits. No code exists and no test has run.

Git `master` still has zero commits and an empty index, so state is pinned by hash.

| Item | SHA-256 |
|---|---|
| Committable set at R6, 44 paths from `git add -A --dry-run`, before this report was added | `69476cedf9f19c4a3655a175ecf8cbe9891b23567fed0b4967875e275f4f85c7` (hash of the sorted per-file hash listing) |
| Design revision, ten files, command at PROGRESS.md:91 | `9d9a0e4cb03c18fb10df32499567510c7899fa65251c5e863bc1f9ccfd362e6b`, equal to PROGRESS.md:118 |
| R5 input, 43 paths | `57d8cd87f6662774d0ff11f54a7ad05f52c5b581c80787209e6219e8a20a8e38`. Reproduced from the author's list at PROGRESS.md:126–137 and the two hashes in R5 section 2 |
| docs/PROGRESS.md | `2089bc27ede2f9d4ccff2632db522056aeab3925e044439916f10e8431d8b0b5` |
| docs/REVIEW_REPORT.md as submitted, before the R6 update | `b29eed95df2e7549bb2ec5db9e2bb2a63fd7bad06b3e997dcf5dc37253bae174` |
| R5 report | `3b7703ab041d1e932a2cf9711753ce66b38dc75cd19d31df5b7613ea8b0161d9`, equal to PROGRESS.md:116 |
| `.gitignore`, both editions of the first report, R2, R3, R4, archived brief | Unchanged |

The reproduced R5 digest shows that the 29 committable files not edited since R5 are byte-identical to the R5 input. The four original inputs listed in PHASE_0_SUMMARY.md still have their recorded hashes.

## 3. What changed since R5

| File | Change |
|---|---|
| PROGRESS.md | G0 record and Phase 1 status (3–15). Post-R5 handoff, evidence revisions and author checks (100–147). Earlier sections reworded to the past tense |
| DECISIONS.md | Dispositions confirmed at G0 (48). New section "Owner decisions after R5" with the G0 decision and the rights logging amendment (74–78). Two rows of outstanding decisions (86–87) |
| SECURITY.md | Rights enforcement section rewritten for the amendment (20–36). One table row (16) |
| ACCEPTANCE_CRITERIA.md | TC-003 result (28). TC-008e (102). TC-011b and TC-011c (114–115). New rights log cases (117–129). New TC-008e field table (148–164). Checklist introduction (9) |
| DATA_SOURCES.md | Reference to the logging policy (43). Finality steps 2 and 3 reworded for N11 (63–64) |
| DEVELOPMENT_PLAN.md | Gate status (11), Phase 0 gate wording (23), prerequisite of P01-T01 (31) |
| REQUIREMENTS_TRACEABILITY.md, RISK_REGISTER.md, DATA_DICTIONARY.md | One cell or sentence each for the amendment (72, 9, 9–11) |
| PRODUCT_ROADMAP.md, INDEX.md, README.md | Gate status (9, 12–15, 9) |
| AGENTS.md | Banner on line 3 only. Restoring the old banner reproduces the R5 hash |
| REVIEW_REPORT.md | New author section on lines 7–9. No reviewer text, status or severity was altered |

Eight documents also changed their status line from "V1 proposal · pending independent review" to "V1 design · Gate and review status".

## 4. Verification

### 4.1 Record of the G0 decision

| Statement | Evidence | Result |
|---|---|---|
| PROGRESS.md:9. The owner approved G0 as stated in R5, for Phase 0 only, confirming D01–D15 and the D05/D06 amendment | Author record of the owner's reply. Consistent with R5 sections 4.1 and 10 | Recorded. See section 7 |
| PROGRESS.md:11. Phase 1 authorization pending, 27 tasks TODO, C6 and C7 in force | Plan statuses: 3 DONE, 27 TODO. 24 child tasks TODO | Accurate |
| PROGRESS.md:13. R5 verdict and counts | R5 section 1 and 8 | Accurate |
| Same gate status in README.md:9, AGENTS.md:3, DECISIONS.md:48 and 76, DEVELOPMENT_PLAN.md:11 and 31, PRODUCT_ROADMAP.md:9, INDEX.md:14 | Read in full | Consistent. No document says or implies that Phase 1 may start |
| G0 and the Phase 1 start are two decisions | PLAN §30 and §31.1 require explicit approval before Phase 1 | Compatible. The split adds a step and removes none |
| TC-003 result reworded | The original wording required an unsigned gate and would fail on any later recheck. The new wording keeps the original condition for the first submission | Acceptable. Recorded at PROGRESS.md:145 |

### 4.2 Rights logging amendment

The owner's selection is quoted at DECISIONS.md:78. Old behaviour: a durable event for every operation, and every operation blocked when the log cannot be written. New behaviour: a permitted read shown only in the owner's private local session needs no event and continues through a log outage. Denials, writes and exports still need a durable event first.

| Check | Result |
|---|---|
| Decision record | States who decided, the earlier behaviour, the new behaviour, the consequence that a successful local read leaves no trail, the tests to repeat, and that no schema change follows |
| Fail-closed rule in AGENTS.md | Kept. A missing, expired or revoked permission is refused in every case, including when the denial cannot be recorded (SECURITY.md:30 and 36) |
| A grant that requires an access record | Still logged (SECURITY.md:34). This covers a later licence that demands it |
| Scope of "local read" | Decided from the actual destination and effects of the request. A flag supplied by the caller is not enough (SECURITY.md:26). Output to a file, a pipe, another service or a persistent cache is an export |
| Propagation | DATA_SOURCES.md:43, DATA_DICTIONARY.md:11, REQUIREMENTS_TRACEABILITY.md:72, RISK_REGISTER.md:9, TC-011b, TC-011c and the case table agree with SECURITY.md:20–36 |
| Leftovers | No committable document outside the historical records still states that every operation is logged or blocked |
| Exit codes | Denial 3, log unavailable 4, as in API_DESIGN.md:49 |

The reviewer encoded the policy table independently and compared it with the five case groups at ACCEPTANCE_CRITERIA.md:121–129.

| Situation | Working log | Unavailable log | Case table |
|---|---|---|---|
| Permitted private local read | Access, exit 0, no event | Access, exit 0, no event | Same |
| Same read under a grant that requires a record | Event, then access | No access, exit 4 | Same |
| Missing, expired or revoked grant | Denial recorded, exit 3 | No access, exit 4 | Same |
| Local flag with an unknown destination | Denial recorded, exit 3 | No access, exit 4 | Same |
| Permitted import, sync, backup, file export, pipe or disclosure | Event, then one action | No action, exit 4 | Same |
| Grant revoked before display, commit or transmission | Denial at the recheck, exit 3 | No output, exit 4 | Same |
| Display-only grant with output redirected | Denial recorded, exit 3 | No access, exit 4 | Same |

The amendment satisfies AC-011 and the three conditions of R4 note N7. It answers the remark in R5 section 4.5.

One consequence for the owner, not a finding. Sending output to a file or to another program counts as an export. It needs a grant for that destination and a working log. The author stated this in the handoff.

### 4.3 Notes N11 and N12

| Note | Correction | Result |
|---|---|---|
| N11. "Partials are preview-only" | DATA_SOURCES.md:64 now says that a stored partial is returned by preview and latest queries with `is_final=false`, that completed-bar queries exclude it, and that an import preview writes no market rows | Closed |
| N11. "the two evidence types below" | DATA_SOURCES.md:63 names the two that apply to a date-only export and assigns the third to a feed with an explicit flag | Closed |
| N12. Canonical fields as test output | TC-008e asserts thirteen fields by name on D2 before and after the correction (ACCEPTANCE_CRITERIA.md:148–164). The reviewer compared the names with the list in PLAN §7 by script: thirteen in each, same set, no duplicate. The expected values agree with the eight-record fixture | Closed |
| N12. Exit code | AUDIT_UNAVAILABLE is CLI exit 4 in TC-011c and SECURITY.md:36 | Closed |

### 4.4 The author's record

| Statement, PROGRESS.md | Reviewer result |
|---|---|
| 102. Summary of R5 | Accurate |
| 104–110. Owners and checkpoints for the amendment and for notes N8 to N12 | Agree with R5 section 7 |
| 112. No reviewer finding was closed by the author | Confirmed. Register statuses are unchanged |
| 116–118. R5 hashes and the new design digest | Reproduced |
| 126–137. R5 input hashes of the changed paths | Equal to the reviewer's record |
| 144. 44 eligible paths, three private paths excluded, empty index, 14 files changed, AGENTS.md banner only | Reproduced |
| 145. 306 links and the joins | Equal to the reviewer's figures |
| 146. Fixtures recomputed, original hashes verified, one known scan match | Reproduced, except the comparison of the brief with the attachment, which is author evidence |

## 5. Regression checks

| Check | Result |
|---|---|
| Relative links in the 43 committable Markdown files | 306, 0 broken. No link to an ignored file, no absolute link |
| Requirement, matrix, task and test joins | Unchanged. 47, 47, 30 and 47. 24 child tasks and 36 child test pairs, no gap |
| Dictionary | 7 Phase 1 tables, 88 columns, 38 tables in all. Unchanged apart from two sentences |
| Fixtures and the fourteen finality cases of R5 | Same results after the rewording |
| Mermaid blocks | 9, in unchanged form |
| Dispositions | 15 rows, 8 APPROVED and 7 DEFERRED |
| Ignored paths, dry run, index | Three private paths ignored. 44 candidates before this report. 0 index entries, no commit |
| Restricted values | The only exact match is the known synthetic constant in the redacted copy |

## 6. New findings and notes

No new finding and no new note.

Closed in this round: N11 and N12. Open notes: N2 (pre-P05), N3 (before Phase 2), N4 (release planning), N8 (pre-P03), N9 (inside P01-T01 and P01-T02, checked at the Phase 1 gate) and N10 (real-data admission).

A remark, not a finding. ARCHITECTURE.md and DEPLOYMENT.md were part of the Phase 1 design verified in R5 and still carry the status line "pending independent review", as do the documents whose decisions are deferred. INDEX.md:5 already says that status labels describe the original handoff. Align the two lines at the next edit.

## 7. Not verified

- The owner's replies quoted at PROGRESS.md:9 and DECISIONS.md:78. They are author records of what the owner said in the author's session. The owner is the only party who can confirm them.
- Mermaid rendering by execution and byte identity of the brief with the owner's attachment. Unchanged since R5.
- Any behaviour of software. No code, migration or test exists.

## 8. Findings and conditions

No status changed. The table in R5 section 8 remains current. Register totals: 24 OPEN, 7 VERIFIED.

| ID | Condition | Status after R6 |
|---|---|---|
| C1 to C5 | Conditions before Phase 1 code | Met. Unchanged from R5 |
| C6 | Synthetic fixtures only until source rights and a session exception list are approved | Standing rule |
| C7 | No Phase 2, 3 or 4 start before the named method findings are resolved and re-reviewed | Standing rule |

A first commit of the 44 committable paths, plus this report and the updated index, remains safe with respect to restricted material, provided nothing is added with a forced add.

## 9. Verdict

**APPROVED WITH CONDITIONS, unchanged.**

The edits made after R5 are accurate and consistent. The plan is ready to use as the basis for Phase 1. Two things bound that use. Phase 1 needs the owner's explicit instruction naming its scope, and until C6 is lifted it runs on synthetic data only. Phases 2 to 4 each need their method findings resolved and re-reviewed first, under C7.

This verdict is a recommendation. Only the project owner can authorize Phase 1 and accept risk on a material finding.
