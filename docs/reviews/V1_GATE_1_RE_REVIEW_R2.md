# Phase 1 exit audit remediation · independent re-review R2

**7 December 2026 · Codex, independent of the remediation author.** Phase 1 exit recommendation **APPROVED_WITH_CONDITIONS** for the authorized synthetic scope. Phase 2 readiness **NOT_READY**. The owner retains the Phase 1 decision and separate authority to start Phase 2. Product G1 remains outstanding.

The three HIGH findings that caused the earlier rejection are resolved for new batches. One MEDIUM owner disposition remains on private evidence and one new MEDIUM finding concerns instructions for reusing historical data. Neither invalidates the verified new-batch results. The former applies before relying on a field-retention permission, the latter before reusing any suspect historical generation.

## Evidence reviewed

The rejected implementation was `7cc500d`. The audit record is `80d85cb` and the remediation is `a1e6143`. Local `master` advanced during review to `c681331`, which changes just the progress and handoff documents. Production, migrations and tests at the two latter revisions are identical. The remediation branch points to `a1e6143`. Local `origin/master` points to `c681331`. Its reflog records pushes to `a1e6143` at 18:42:28 and `c681331` at 18:44:14, UTC+07:00. Those records establish ref updates. They do not identify the person who pushed or certify CI results. Two existing unstaged document edits to the handoff and progress ledger were present when this report was written. The reviewer changed only this report and the review index. The reviewer authored the earlier audit and none of the remediation.

| Independent execution | Result |
|---|---|
| `make check`, local Python 3.13.9, SQLite mode | 1,424 passed, 458 PostgreSQL cases skipped, exit 0. Ruff lint and format, mypy and tracked secret scan passed. |
| `make check`, SQLite and PostgreSQL 16.4 | 1,882 passed, zero skipped, exit 0. Four pytest warnings concerned JUnit output format for test properties. |
| `make migration-check`, both stores | 560 passed. |
| Cases in the full run named TC-007k / TC-007m / TC-008f / TC-010g | 7 / 6 / 6 / 10 passed, respectively. |
| Remediation author's regression module and provider unit module, filtered to the four IDs, with archived `7cc500d` source and migrations | 21 expected failures and 7 passing controls, 17 deselected. Reproduced the author's before-fix count. |
| Reviewer's synthetic probes, before and after | On the old source, the 13 selected cases yielded 10 expected failures and 3 passes. All 13 passed on the fixed source. The extended fixed-source run yielded 21 passes in total, including lifecycle, rollback and cross-version recovery. |

The old source was extracted with `git archive` into a temporary directory. The reviewer checked the imported module path in each probe run. Tests used per-test SQLite files and isolated schemas on a newly initialized PostgreSQL cluster. `SHOW data_directory` and `SHOW server_version` identified the reviewer's directory and PostgreSQL 16.4 on loopback port 54329 before any test ran. The cluster was stopped and removed. All observations and prices below are synthetic.

## Disposition of the five findings

| Finding | Independent observation | Disposition |
|---|---|---|
| V1-G1-001 · HIGH | A stale, rejected Friday row leaves Thursday PARTIAL in preview and commit. Completed daily returns only Friday. Both week and month are absent from completed reads. A separately accepted later witness restores both complete periods with OHLCV (17.125, 28, 13.75, 24, 1250). | Resolved for new batches. |
| V1-G1-002 · HIGH | CSV and sync each validated at 08:00:02 UTC. When the clock fell to 08:00:00, the receipt remained unpublished and the service returned `PUBLICATION_PAUSED`. Retrying at 08:00:03 published the original receipt ID. Inclusive-partial daily reads immediately before, at and after publication returned 0, 2 and 2 bars. The fixed-source suite also exercised completed daily and weekly boundaries. | Resolved for new batches. |
| V1-G1-003 · HIGH | Two files with the same dates and different bar values triggered `INVALID_PROVIDER_REQUEST` before persistence. The reviewer's probe found zero receipts, bars and revisions. A stable retry stored closes (21, 25) once. | Resolved for new batches. Historical recovery has a separate finding below. |
| V1-G1-004 · MEDIUM | Enabled retention preserved positive and negative percentage points and a blank as null against their original line numbers. Disabled retention omitted the key. TC-007m exercised legacy v1 replay, CLI output and rights-log canaries. P1-D33 equates the parser switch with permission. The handoff asks the owner to confirm that interpretation. | Storage and privacy behavior verified on synthetic fixtures. Owner disposition open. |
| V1-G1-005 · LOW | The acceptance checklist at line 128 identifies the five additions, delivery commits and earlier re-review. The original acceptance obligations remain traceable. | Resolved. |

## R2-001 · MEDIUM · A fresh sync can leave a mixed historical price in place

**Affected instruction.** The third read-only recovery rule tells an operator to supersede an unverified receipt with a fresh sync. The normal planner rejects a changed price on a previously final bar. A new generation alone cannot certify the resulting series. [Remediation handoff, historical recovery](../PHASE_1_AUDIT_REMEDIATION_HANDOFF.md#effect-on-earlier-sealed-history) · [Revision planner](../../src/trading_analysis/domain/revisions.py)

**Independent cross-version test on both engines.** The reviewer wrote generation 1 with the actual `7cc500d` sync service. The input changed between pages from edition A (20, 24) to edition B (21, 25), yielding stored closes (20, 25). The corrected service then read stable edition B against the same database. Generation 2 rejected Thursday with `FINAL_VALUE_CONFLICT` and marked Friday `UNCHANGED`. A latest read still returned (20, 25). Given the verified synthetic edition, a separately authorized correction import naming the predecessor produced generation 3 and closes (21, 25). Reads pinned to the earlier watermark or original cutoff still returned (20, 25).

**Required documentation correction and acceptance.** The data lead should revise the handoff at line 84 before anyone reuses a suspect generation. Keep the receipt and its affected cutoffs unverified if authoritative evidence is unavailable. With a verified edition, compare its canonical checksum and inspect row dispositions, actual revision IDs and values after synchronization. If a previously final row conflicts, use the existing authorized correction procedure when permission and source evidence are available. Verify the corrected latest view and replay of the old view. The three-generation case above is the acceptance example. C6 limits Phase 1 work to synthetic evidence. This test establishes a recovery limitation and makes no inference about actual user stores.

## Gate checklist and Phase 2 dependencies

| Criterion from the original exit audit | R2 evidence and decision |
|---|---|
| Accepted same-edition witness, point-in-time publication, coherent pages, idempotent retry and immutable history | The three previously failing checks now pass. The replay and recovery probes preserve old generations. Unverified historical inputs stay out of downstream calculations. |
| Receipt contract and rights | Technical V1-G1-004 acceptance passes. Owner should record whether the synthetic profile setting, together with an applicable import/storage grant, permits this field. Real-source retention still requires source-specific clearance under C6 and D13. |
| Migration, registry, CLI, aggregate arithmetic and regression evidence | Full suite and migration checks pass on both stores. The earlier audit supplies the unchanged architecture, scope and hand-calculation evidence. |
| Remote verification and provider admission | Exact-revision remote CI, Python 3.12, live providers, restricted source files and actual user stores were outside this run. The negative control and dependency audit for this remediation are author-reported. |
| Phase 2 entry | The new-batch defects no longer block synthetic daily and period inputs to P02-T01–T04. C7 method decisions and fixtures, independent method re-review, D07 and separate explicit owner authorization remain outstanding. Eligibility of any suspect legacy series requires the recovery checks above. |

**Other owner choices.** Evidence v1 with an optional field is compatible with the legacy replay test. A missing field alone cannot identify the producer revision or prove that retention was disabled. The current typed provider error and exit 2 satisfy the tested changed-edition contract. A distinct retryable exit code changes the CLI contract. Neither a version bump nor a new exit code is required to close the three HIGH findings.

The earliest permitted gate action is the owner's Phase 1 disposition on this evidence. R2-001 can be addressed through a Phase 1 documentation correction. The previous audit, its checklist and its task-by-task Phase 2 dependency matrix remain the dated records for `7cc500d`. [Original audit](V1_GATE_1_AUDIT_REPORT.md) · [Original checklist](V1_GATE_1_CHECKLIST.md) · [Phase 2 dependency matrix](V1_PHASE_2_READINESS_REPORT.md)
