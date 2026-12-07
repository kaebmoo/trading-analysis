# Risk register

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

Planning assessment linked to [decisions](DECISIONS.md). Probability and impact are qualitative estimates (L/M/H). Reassess at each gate.

| ID | Category and consequence | P/I | Mitigation and escalation trigger | Responsible role | Phase / release | Status |
|---|---|---|---|---|---|---|
| R01 | Rights, unauthorized storage or redistribution | H/H | D02 deny use until written scope covers each purpose. Successful private local reads may leave no access trail. Verify destination and any mandatory logging terms under TC-011. Restrict local evidence and do not stage raw files | Owner | P01–09 | HOLD |
| R02 | Source reliability, indicative quote mismatch or holiday artifacts | H/H | D03 reconcile each exception, flag flat/gapped observations, isolate series | Data | P01–04 | OPEN |
| R03 | External cost, rate changes or unavailable OHLC | M/H | D13 cap credits and retry, require approved sample, offline fallback | Data | P01,07–08 | OPEN |
| R04 | Numerical drift or mislabeled geometry | M/H | D07 independent arithmetic, exact boundary tests and pinned versions | Quant | P02–04 | OPEN |
| R05 | Look-ahead, vintage leakage or repainting. The exit audit at `7cc500d` demonstrated it in three input paths (V1-G1-001 to V1-G1-003) | H/H | D04,D08 prefix tests and modeled vs observed cohorts, reject future references. P1-D30 to P1-D32 correct the three paths with regression cases TC-007k, TC-008f and TC-010g on both stores. Independent re-review is pending. Receipts written by the audited code are identified by the read-only rules in the [remediation handoff](PHASE_1_AUDIT_REMEDIATION_HANDOFF.md). An external adapter must bind its own edition at D13 admission | QA | P01–04,V3–4 | OPEN |
| R06 | Overfit, correlated evidence or sparse mature cohorts | H/H | D09 sealed holdout, purging, counts, sensitivities and baseline comparison | Quant | P02–04,V4 | OPEN |
| R07 | OHLC collisions and late decisions overstate hit rate | H/H | Daily ledger, no pre-arm awards, ambiguity bounds and censoring | Quant | P03–04 | OPEN |
| R08 | AI hallucination, injection or unlicensed disclosure | M/H | D10 evidence catalog, adversarial tests, no tools and explicit destination rights | Security | P07,V4–5 | OPEN |
| R09 | Secret leakage, hostile inputs or unauthorized reads | M/H | Negative access tests, redaction, private networks, scans and key rotation | Security | All | OPEN |
| R10 | Infrastructure complexity, repeated manifests exhaust disk | M/M | D05,D06 profile growth, share prefixes, cap replay and job size | Architect | P03–09 | OPEN |
| R11 | Asset-specific assumptions or incompatible schema | M/H | D01,D14 units, profile contracts, migration/old-reader tests | Architect | P01,V2–5 | OPEN |
| R12 | Duplicate jobs, missed notifications or irrecoverable history | M/H | D11 fences, UNKNOWN state, timed restore and reconciliation | Operations | P08–09 | OPEN |
| R13 | Unsupported dependencies or platform differences. Per-job counts and audit output at 598d1ea remain unverified | M/M | D15 clean target install, dual-store CI and dependency audits. At b7b63b6 the Python 3.12 job and CI PostgreSQL service passed. The Python 3.13.9 job failed at interpreter setup. P1-D23 pins ubuntu-24.04. Both remote legs passed with that pin at `598d1ea` (corrected 2026-12-07). The reviewer read step conclusions only. The P1-R1 fixes are implemented and await independent re-review. Two clean installs on the reviewer machine remain outstanding. [P1-R1 evidence](PROGRESS.md#p1-r1-remote-ci-evidence) · [Reviewer evidence Y](PROGRESS.md#phase-1-evidence-log) | Platform | P01–09 | OPEN |
| R14 | Portfolio privacy or agent scope escalation | M/H | Read-only inputs, tenant isolation, per-tool grants, audit and kill switch | Security | V5 | DEFERRED |
| R15 | D13 blocks both candidates, P01-T04.5 and TC-010e. Live TLS behaviour and wire logging remain unverified | H/H | Keep CSV and mock paths available. Reviewer evidence X covers the in-process scripted transport. The data lead collects dated primary evidence and written rights. Reopening D13 requires an explicit project owner decision. See the [D13 admission record](DATA_SOURCES.md#d13-admission-record--2026-12-06) | Project owner and data lead | P01 | OPEN |

HOLD blocks the affected use, OPEN requires mitigation evidence, DEFERRED must reopen before its release. Record owner, residual impact and explicit acceptance for closure. Risk estimates do not override finding severity.
