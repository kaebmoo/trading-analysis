# Phase 1 exit audit remediation handoff

Submitted for independent re-review · 2026-12-07 (Asia/Bangkok) · base `7cc500d`, committed as `80d85cb` and `a1e6143`, merged into `master`, present on `origin` through pushes Claude did not make · [Gate ledger](PROGRESS.md#phase-1-exit-audit-and-remediation-of-v1-g1-001-to-v1-g1-005--2026-12-07) · [Documentation index](INDEX.md)

Author's handoff for findings V1-G1-001 to V1-G1-005 of the [independent exit audit](reviews/V1_GATE_1_AUDIT_REPORT.md). The audit, its [checklist](reviews/V1_GATE_1_CHECKLIST.md) and the [readiness report](reviews/V1_PHASE_2_READINESS_REPORT.md) are unchanged. This document is not a review and approves nothing. Phase 1 stays unapproved and Phase 2 stays unauthorized.

## Authority and independence

The owner authorized the correction of the five findings inside Phase 1 on 2026-12-07 and excluded Phase 2, real market data, real provider connections, commits and pushes. [Verbatim record and limits](PROGRESS.md#phase-1-exit-audit-and-remediation-of-v1-g1-001-to-v1-g1-005--2026-12-07)

Claude wrote these changes, tests and measurements in one session. Claude also planned and accepted the earlier Phase 1 work and wrote P1-R1. Nothing here is independent evidence. A different reviewer must repeat the checks. The independent [re-review R2](reviews/V1_GATE_1_RE_REVIEW_R2.md) of 2026-12-07 repeated them and raised R2-001 against the third recovery rule. The [follow-up R3](reviews/V1_GATE_1_RE_REVIEW_R3.md) kept it open on two points. Both are corrected below and await the reviewer's confirmation.

## Findings

Paths are under `src/trading_analysis/`. “Before” is the audited source `7cc500d` and “after” is this worktree, each on SQLite and on PostgreSQL 16.4. The regression cases are in `tests/regression/test_gate1_audit.py` unless a file is named. [Decision records P1-D29 to P1-D33](DECISIONS.md)

| Finding | Root cause | Correction and files | Before → after | Residual risk |
|---|---|---|---|---|
| V1-G1-001 · HIGH · TC-007k | The evaluator chose a later-row witness during preparation. Revision planning later rejected that witness against the stored final and nothing revisited the choice. | LATER_ROW bars carry their boundary and rows carry witness eligibility. `plan_revisions` plans the latest session first and keeps LATER_ROW only with an accepted witness. `domain/finality.py`, `domain/revisions.py`, `services/csv_import.py`, `services/syncing.py`. | Thursday's line was `INSERTED/LATER_ROW`, the completed daily read returned Thursday and Friday, and the week was final. Now Thursday is `INSERTED/PARTIAL` in preview and receipt, the completed read returns Friday only, and week and month are incomplete with `(Thursday, PARTIAL)`. The positive control with an accepted Monday row is final at (17.125, 28, 13.75, 24, 1250) before and after. | Receipts already written keep their state. See the classification rules below. |
| V1-G1-002 · HIGH · TC-008f | Preparation checked the capture against one clock reading. The writer took a second reading for `imported_at`, and recovery compared the marker only with that second reading. | The batch carries the validation instant and the writer stores it. The unchanged recovery rule then pauses publication until the clock reaches it. The writer rejects a capture later than the stored instant. `services/importing.py`, `services/csv_import.py`, `services/syncing.py`. | With capture and validation at 08:00:02 and storage at 08:00:00, a read at 08:00:00 returned both bars with `available_at` 08:00:00, through CSV and through sync. Now the call raises `PUBLICATION_PAUSED`, the receipt holds `imported_at` 08:00:02 with no marker and every read is empty. A retry at 08:00:03 replays the one receipt. Cutoffs just before, at and after 08:00:03 give 0, 2 and 2 daily bars and 0, 1 and 1 final weeks. | A clock that is wrongly ahead at validation delays publication until real time reaches it. An unpublished receipt blocks later imports of that series, as P1-D13 already specifies. |
| V1-G1-003 · HIGH · TC-010g | The CSV adapter reloads its bytes for each page. The continuation token bound the request and the session labels, and sync hashed the concatenated pages. | The token binds every field of every bar the source holds. A changed source rejects the continuation while sync is still fetching. `data/providers/base.py`. | Page size 1 with editions (20, 24) and (21, 25) committed (20, 25). A volume-only change committed (1200, 60). Now sync fails with `INVALID_PROVIDER_REQUEST`, zero receipts, bars and revisions, generation 0. The rerun commits (21, 25) once. An unchanged two-page file commits once and its retry replays. | The sync service does not compare editions itself. An external adapter must bind its own edition or vintage at D13 admission. The error code is the one a label shift already used, exit 2, although the right operator action is to rerun. |
| V1-G1-004 · MEDIUM · TC-007m | The parser kept the percentage on the parsed row. Building the batch passed OHLCV only. | The batch carries the percentages by source line and the writer stores them in `data_imports.evidence` when the CSV profile keeps the column. `services/csv_import.py`, `services/importing.py`. | The evidence had no percentage. Now it holds `{"unit": "percentage_points", "rows": [[2, "-1.25"], [3, "0.5"], [4, null], [5, "0"]]}` for the test file and no key under a profile that does not keep the column. A version 1 receipt without the key replays unchanged. CLI output and the rights log contain no percentage. | Earlier receipts cannot gain the values: identical bytes replay the old receipt. Owner confirmed the retention rule for synthetic Phase 1 imports. [Owner decision](PROGRESS.md#v1-g1-004-owner-decision-on-change-percent) |
| V1-G1-005 · LOW · documentary | The status sentence was not updated when RW1–RW5 were delivered. | `docs/ACCEPTANCE_CRITERIA.md` states definition, delivery commits and audit re-review. Criteria rows and dated history are intact. | “defined, not yet implemented” → delivered and re-reviewed, with links. | None. |

## Evidence

Environment: macOS arm64, CPython 3.13.9, the locked `.venv`. PostgreSQL 16.4 from the installed binaries, a cluster created for this run at `127.0.0.1:54329` with its data directory in the session's temporary directory. `SHOW data_directory` returned that directory before first use. Port 5432 was never contacted. All inputs are synthetic.

**Before the fix.** The audited tree was extracted with `git archive 7cc500d src alembic alembic.ini` into a temporary directory and its `src` placed first on `PYTHONPATH`, with the final test files from this worktree. `tests/unit/test_revisions.py` was left out because its new case needs the new planner fields.

```sh
PYTHONPATH=$prefix/src TRADING_ANALYSIS_TEST_POSTGRES_URL=$pg_url .venv/bin/python -m pytest -q \
  tests/regression/test_gate1_audit.py tests/unit/test_provider_contract.py \
  -k "tc_007k or tc_007m or tc_008f or tc_010g"
```

Result: exit 1, **21 failed, 7 passed**, 17 deselected. Every failure occurred on both stores, plus three store-independent adapter cases. The seven passes are the controls: the witnessed positive control, the unchanged multipage file, the version 1 replay (two stores each) and the unchanged-edition adapter case.

| Case | Failure observed on `7cc500d` |
|---|---|
| `tc_007k` rejected witness | Thursday's row was `('INSERTED', None, 'LATER_ROW')`, expected `PARTIAL` |
| `tc_007k` completed reads | The completed daily read began with `(2024-03-28, 20, 1)`, expected Friday only |
| `tc_008f` CSV and sync | Two bars visible at cutoff `2024-04-02T08:00:00Z` with `available_at` 08:00:00, evidence kinds EXPORT and PROVIDER |
| `tc_008f` writer guard | No `FUTURE_CAPTURE` for a capture two seconds after the writer's clock |
| `tc_010g` sync | Stored closes (20, 25) and stored volumes (1200, 60): “mixed source editions” |
| `tc_010g` adapter | The continuation was served after a price, volume or calendar-flag change |
| `tc_007m` | `KeyError: 'change_percent'` in the stored evidence |

**After the fix.** Commands ran from the repository root. `$pg_url` is `postgresql+psycopg://ta_audit@127.0.0.1:54329/postgres`.

| Command | SQLite only (variable unset) | SQLite and PostgreSQL |
|---|---|---|
| `make check` | exit 0. Ruff lint and format on 106 files, mypy on 106 files, tracked secret scan. **1424 passed, 458 skipped**, 0 failed | exit 0. **1882 passed, 0 skipped**, 0 failed |
| `make migration-check` | exit 0. 330 passed, 230 skipped, 1322 deselected | exit 0. 560 passed, 1322 deselected |
| `pytest -q -k tc_007k` | 4 passed, 3 skipped | 7 passed |
| `pytest -q -k tc_007m` | 3 passed, 3 skipped | 6 passed |
| `pytest -q -k tc_008f` | 3 passed, 3 skipped | 6 passed |
| `pytest -q -k tc_010g` | 7 passed, 3 skipped | 10 passed |
| `make negative-control` | exit 0. Injected failure detected (1 failed, 1424 passed, 458 skipped), clean run passed, no leftover file | not run |
| `make audit` | exit 0. pip-audit: no known vulnerabilities, editable project skipped. Needed network access to the public advisory service | – |

Every skip is `BLOCKED: no disposable PostgreSQL instance`, the PostgreSQL parameter of a two-store test. The audited revision gave 1404 passed and 446 skipped, or 1850 on both stores. The difference is the 32 new cases. The tracked-file secret scan does not cover the new untracked test file, so `detect-secrets-hook --no-verify --baseline .secrets.baseline` was also run on every changed and new path: exit 0.

**Existing tests changed.** Two lines in `tests/unit/test_revisions.py`. The overlap case used a LATER_ROW bar with no witness to show that distinct evidence attaches as UNCHANGED. Such a bar can no longer be built, so the fixture uses PROVIDER evidence with the same assertion, and the new `tc_007k` unit case covers the witnessed LATER_ROW attach. The invalid-construction list builds its LATER_ROW base with a boundary and gains three boundary cases. No other existing test or expectation changed.

## Effect on earlier sealed history

No table, column, constraint, hash envelope or request identity changed, and nothing is rewritten. Phase 1 persists only receipts, issues, bars and revisions. Periods are computed on read, so no stored aggregate, digest or snapshot exists to invalidate. Under C6 every store so far is synthetic. No database file exists in the repository directory and none was inspected elsewhere.

| Item | Effect |
|---|---|
| Receipts and revisions written by the audited code | Stay as sealed. A bar finalized by a rejected witness, or a receipt marked before its capture, remains readable at its generation. Reads at an affected watermark reproduce that state faithfully. |
| Request digest and replay | Unchanged formula. Repeating an affected request replays the old receipt and does not re-plan it. Changing an affected final bar needs explicit correction authority, through a correction import or an administrative correction. An import or sync without it is rejected on that bar and adds a generation without a revision for that bar. The recovery rules below give the procedure for a V1-G1-003 receipt. |
| Content hash and `aggregate_ref` | Unchanged formulas. A period reference that contains an affected daily revision identifies the unverified input. |
| Watermarks | Unchanged meaning. Treat cutoffs and watermarks from an affected generation up to its correction as unverified for the sessions involved. |
| `imported_at` | New receipts store the validation instant. Earlier receipts stored the later commit-time reading. |
| Continuation tokens | Never stored. A token issued by the audited code is rejected and the read restarts. |
| Receipt evidence | Earlier receipts lack `change_percent` and stay valid. |

**Read-only rules for identifying affected receipts.** Rules 1 and 2 use stored facts only. Rule 3 also needs the operator's own record of the adapter and a retained edition. The author ran them on synthetic stores built by each tree: on `7cc500d` they flagged exactly the V1-G1-001 receipt and the V1-G1-002 receipt and none of four sound receipts, and on this worktree they flagged nothing. That script was temporary and is not in the repository.

1. **V1-G1-002.** A receipt is affected if its `evidence.captured_at` is later than `imported_at`, if a revision it wrote belongs to a bar whose `session_start` is later than `imported_at`, if a final source-row revision it wrote has scheduled end plus profile grace later than `imported_at`, or if a revision's `published_at` is later than `imported_at`. A receipt that passes all four is consistent with a receipt at its stored instant.
2. **V1-G1-001.** For each revision with `evidence_kind = LATER_ROW`, take its bar's scheduled end plus grace as the boundary. Look in the same receipt's `row_map` for another row with disposition INSERTED, UPDATED or UNCHANGED whose bar's `session_start` is at or after the boundary and no later than `imported_at`, or the capture when one is recorded. A revision with no such row is affected.
3. **V1-G1-003.** Stored data cannot show a mixture, because the checksum describes the combined pages. Only a sync receipt whose adapter reloads per page and whose `original` count exceeded that adapter's page size at the time could be affected. Neither fact is stored, so both come from the operator's own record of the adapter. Rebuild the canonical `provider-batch` checksum from a retained authoritative edition for the same range and compare. The hashed bars include the adapter's calendar partial flag, which is set at the adapter's clock reading when it loads the file, at or just before the stored `imported_at`. Rebuild the bars as of that reading. Only `imported_at` is stored, so a receipt taken across a session's finality boundary can show a false mismatch, which errs toward unverified. Equality shows only that the input bars hashed for that range agree with the edition. It does not show that the receipt was read from one file, and it does not show that any row was accepted, because the checksum is taken before revision planning. Whatever the comparison shows, always check the stored row dispositions, revision IDs, finality and the values read back at the receipt's watermark. A matching receipt is still unverified until those checks pass. A session passes when the receipt accepted its row, as INSERTED, UPDATED or UNCHANGED, the value read back at the receipt's watermark is the edition's, and its finality is what that row's evidence supports. Without a retained edition, or without equality, the receipt is unverified. A fresh sync does not settle it. Follow the recovery rules below.

**Recovering a series with an unverified V1-G1-003 receipt (R2-001).** Corrected on 2026-12-07 after [re-review R2](reviews/V1_GATE_1_RE_REVIEW_R2.md) and again after the [follow-up R3](reviews/V1_GATE_1_RE_REVIEW_R3.md). The first text said to supersede the receipt with a fresh sync. That is insufficient. A sync carries no correction authority. Where the stored bar is already final and the fresh price differs, the planner rejects the row with `FINAL_VALUE_CONFLICT` and keeps the stored revision. The sync still commits a receipt and a new generation, and that receipt carries the fresh edition's checksum. A new generation, a new receipt or a matching checksum therefore never shows that the readable prices changed. Only the row dispositions, the revision IDs, the finality and the prices read back show it. Unverified applies per session and watermark. An unverified session is left out of calculations at every watermark where the revision read has not passed these checks.

- **No authoritative source edition.** Record the receipt, its generation and every cutoff and watermark from that generation onward as unverified for the sessions it covers. Leave those sessions out of every calculation for that range. Another sync adds nothing that can be relied on.
- **Verified edition and correction authority.** Work in this order. Every step applies, whatever the checksums show. Before step 2, write down the outcome expected for each row and the predecessor to be replaced. That predecessor is the revision the suspect receipt wrote for the session, taken from its row map.
  1. Compare the edition's canonical checksum with the suspect receipt as in rule 3. A match means that the hashed input bars agree. It verifies neither the file the receipt was read from nor the acceptance of any row. Continue with the next steps in either case.
  2. Offer the verified edition to the series and read every row's disposition and evidence kind in the result's row map. A sync commits a receipt to do so. A CSV import can preview without writing, and `data sync` has no preview. A sync whose bars hash to an earlier receipt's checksum is an exact repeat: it returns that receipt with its original dispositions and writes nothing. UNCHANGED means the stored values and finality already equal what the request offers for that row, so that session is verified. REJECTED means the stored revision stays and is still what reads return, even when the new receipt carries the edition's checksum. `FINAL_VALUE_CONFLICT` is the rule when the stored final differs in value. `STALE_PARTIAL` or any other rule is equally a rejection. INSERTED or UPDATED means the request planned or wrote a new revision, to be confirmed as in step 4. Keep a rejected session out of calculations until it is corrected.
  3. For each rejected session use the existing authorized correction against the intended predecessor. That is a correction import of the verified edition with correction authority for the session, or an administrative correction through the writer. Either records the authority reference and reason in its receipt. Without correction authority the session stays unverified, as in the first bullet. A correction import does not compare a named predecessor, so guard it in three moves.
     - Preview the correction request and note its generation.
     - Read the session's stored revision ID at that generation, with a daily read pinned to that watermark that includes partial bars. Compare it with the intended predecessor and stop if they differ.
     - Commit the same request with that generation as `expected_generation`. If the series has moved on, the commit is refused as a stale preview and writes nothing. The service raises the rule `STALE_PREVIEW`. The console prints `INVALID_INPUT: The series generation has changed since preview` and exits 2.

     The correction must be a request that was never committed before. A request identical to a committed one is replayed whatever `expected_generation` says. It returns the earlier receipt, marked as a replay, and changes nothing.
  4. Confirm the result from stored facts, row by row, against the outcome written down beforehand from each row's own evidence. The corrected session is UPDATED and its new revision's `previous_id` is the intended predecessor. Another row is UNCHANGED on its earlier revision ID when the request offers the stored values with the stored finality. It is UPDATED, with a new revision linked to its earlier one, when its evidence legitimately changes its state, as when a trusted capture at or after the session's finality boundary, its close plus grace, turns a stored partial into a final at the same price. A REJECTED row has changed nothing, so its session stays unverified. Then the latest read returns the verified prices with the expected finality, and reads at every earlier watermark and at the original cutoff still return the earlier prices. Include partial bars in these reads.

  A mismatch at any point leaves the session unverified. A rejected session stays unverified from the suspect generation until step 4 passes for it. Watermarks and cutoffs before the correction stay unverified for that session afterwards, because they reproduce the old state by design.
- **Limits of the existing procedure.** An administrative correction whose named predecessor is not the current revision has its row rejected with `PREDECESSOR_MISMATCH`. The batch still commits a receipt and a generation, writes no revision and uses up its authorization reference, so a retry needs a new reference. A correction import can record a named predecessor in `authority.corrections` but does not compare it, which is why step 3 guards the generation and step 4 checks `previous_id`. The console's `--correction` option carries a reference and a reason code but no predecessor, and Phase 1 has no administrative command. Recording a named predecessor therefore needs the import service or the writer called from Python. The console can still apply the guard of step 3 with `data import --preview`, `data show --watermark N --include-partial` and `data import --expected-generation N`. It prints counts and issue lines only. Per-row dispositions, evidence kinds and `previous_id` are read from the receipt's `row_map` and the revision table, through the services or the database.

**Acceptance example for these rules.** All values are synthetic. Closes are given as (Thursday, Friday) and every read includes partial bars. A completed-only read returns Thursday alone while Friday is partial. The independent reviewer ran generations 1 to 3 on SQLite and PostgreSQL in R2, and both generation 3 outcomes in R3. Four test agents of the author repeated the example on SQLite, on PostgreSQL and through the console on 2026-12-07. That run is the author's and is not independent evidence. [Test record](PROGRESS.md#agent-team-test-of-the-r2-001-correction--2026-12-07) Generation 1 is written by the archived `7cc500d` source and the later generations by the corrected code.

| Generation | Input | Row dispositions | Latest read |
|---|---|---|---|
| 1 | Sync by the audited code with page size 1. Edition A (20, 24) served the first page and edition B (21, 25) the second | Both rows INSERTED. Thursday final by LATER_ROW, Friday partial | (20, 25), a mixture |
| 2 | Fresh sync of the verified edition B by the corrected code | Thursday REJECTED with `FINAL_VALUE_CONFLICT`, Friday UNCHANGED. Receipt `WITH_ISSUES` with valid 1 and rejected 1, carrying edition B's checksum | Still (20, 25) |
| 3, Friday still partial | Correction import of edition B with authority for Thursday against its generation 1 revision. No trusted capture, so nothing confirms Friday's close | Thursday UPDATED as revision 2 whose `previous_id` is that revision. Friday UNCHANGED on its first revision, still partial | (21, 25) |
| 3, Friday newly final | The same correction with a trusted capture at or after Friday's finality boundary, its close plus grace, under a profile that trusts it | Thursday UPDATED as above. Friday UPDATED from partial to final at 25, as revision 2 linked to its first | (21, 25) |

In both generation 3 outcomes a read pinned to watermark 1 or 2, or to the original cutoff, still returns (20, 25). Generation 2's disputed Thursday stays out of calculations although its receipt carries edition B's checksum. R3 also found that generation 1's receipt, read from editions A and B, has the checksum of an edition C (20, 25) that the writer never read. That is why rule 3 treats a match as agreement of the hashed bars and nothing more. C6 limits this to synthetic evidence. The example shows a limit of recovery and says nothing about any real store.

## Not verified and limits

- Independent repetition of any result here.
- Remote CI for these changes. The commits are on `origin` and their CI runs were not read. Local Python 3.12 is absent as before.
- Real data, real source files, vendor session exceptions, TLS and any live provider. C6, D02–D04 and D13 are unchanged.
- The PostgreSQL negative control. The SQLite control ran.
- Concurrency under the new rules beyond the existing `tc_008d` and `tc_009d` cases, which pass unchanged.
- A paged sync over a very large source re-hashes the whole source per page. No timing was measured.

## Open decisions for the owner

1. **V1-G1-004 resolved for synthetic Phase 1 imports.** On 2026-12-07 the owner confirmed that, once import and storage are permitted, the CSV profile's `keep_change_percent` controls retention in private receipt evidence. Real-source retention requires separate written rights. [Owner decision](PROGRESS.md#v1-g1-004-owner-decision-on-change-percent)
2. **Evidence version.** `change_percent` is an optional key in evidence version 1. Moving new receipts to version 2 would mark which rules produced a receipt, at the cost of two existing test expectations. Not done. Owner, 2026-12-07: evidence version 1 stays as the current contract.
3. **Error code for a changed edition.** It reuses `INVALID_PROVIDER_REQUEST` (exit 2). A dedicated retryable code (exit 4) is possible if preferred. Owner, 2026-12-07: exit code 2 stays as the current contract.
4. **Phase 1 decision.** After independent re-review, the owner alone records the Phase 1 outcome. C7 and D07 still precede Phase 2.

## Git state

The base is `7cc500db72adbe1401f038d19785ba11d06d69d8`. On the owner's instruction “commit” of 2026-12-07, branch `claude/gate1-audit-remediation` holds two local commits on top of it, `80d85cb` and `a1e6143`. On the owner's instruction “merge” of the same day, local `master` was fast-forwarded to `a1e6143`. The first is the auditor's four paths with their bytes unchanged: `docs/REVIEW_REPORT.md` (one index row) and the three audit documents under `docs/reviews/`. The second is this remediation. The local reflog shows the branch, `a1e6143` and the later merge record pushed to `origin`. Claude ran no push and the record of who did stays with the owner. [Commit record](PROGRESS.md#audit-remediation-evidence-and-handoff--2026-12-07)

| Path | Change |
|---|---|
| `src/trading_analysis/domain/finality.py` | `may_witness` predicate shared with the evaluator |
| `src/trading_analysis/domain/revisions.py` | Witness fields on `IncomingBar`, witness binding in `plan_revisions` |
| `src/trading_analysis/services/importing.py` | `received_at` and `change_percent` on the batch, stored receipt instant, capture guard, evidence key |
| `src/trading_analysis/services/csv_import.py` | Passes witness data, receipt instant and percentages |
| `src/trading_analysis/services/syncing.py` | Passes witness data and receipt instant |
| `src/trading_analysis/data/providers/base.py` | Continuation token bound to the source edition |
| `tests/regression/test_gate1_audit.py` | New. TC-007k, TC-007m, TC-008f, TC-010g on both stores |
| `tests/unit/test_revisions.py`, `tests/unit/test_provider_contract.py` | New unit cases, two fixture lines adjusted |
| `docs/ACCEPTANCE_CRITERIA.md`, `DEVELOPMENT_PLAN.md`, `REQUIREMENTS_TRACEABILITY.md`, `DECISIONS.md`, `DATA_DICTIONARY.md`, `DATA_SOURCES.md`, `RISK_REGISTER.md`, `PROGRESS.md`, `INDEX.md`, `PHASE_1_SUMMARY.md`, `PHASE_1_VERIFICATION_REPORT.md` | Authorization, acceptance pairs, task ledger, decisions, contracts and evidence |
| `docs/PHASE_1_AUDIT_REMEDIATION_HANDOFF.md` | New. This document |

**Earliest permitted action.** R2 and R3 have re-reviewed `7cc500d..a1e6143`. What remains is independent confirmation of the R2-001 correction in this document, then the owner's explicit Phase 1 decision.
