# Phase 1 exit · independent follow-up on R2-001

**7 December 2026 · R2-001 remains open, MEDIUM.** The revised handoff correctly describes all three generations of the recovery example when Friday remains partial. Two instructions still give an operator the wrong acceptance decision. Phase 1 exit recommendation remains **APPROVED_WITH_CONDITIONS** within C6. Phase 2 remains **NOT_READY** pending C7, D07 and separate owner authorization. V1-G1-004 remains with the owner for the field-retention decision.

## Evidence and disposition

| Handoff location | Observed result | Required edit |
|---|---|---|
| Rule 3, line 84, and recovery step 1, line 90 | The old writer read page one from edition A (20, 24) and page two from B (21, 25). Its receipt had the same canonical checksum as separately constructed edition C (20, 25), which the writer never read. In generation 2 a fresh sync of B had B's checksum, rejected Thursday with `FINAL_VALUE_CONFLICT`, and still returned (20, 25) at watermark 2. | Describe equality as evidence that the canonical input bars for the range agree. Physical edition provenance remains undetermined by that digest. Continue through stored dispositions, revision IDs, finality and read-back at the relevant watermark even on a match. |
| Recovery step 4, line 93, and the example at line 104 | With the same verified edition B and the same Thursday predecessor, a correction without trusted capture left Friday PARTIAL and UNCHANGED. With a trusted post-close capture, Friday legitimately advanced from PARTIAL to FINAL and was UPDATED. Both runs returned (21, 25) at generation 3 and (20, 25) at watermarks 1 and 2 and at the original cutoff. | Require each row's disposition and resulting revision to match its independently expected state. Keep Friday UNCHANGED in the worked example and specify the input condition that produces it. |

These are two corrections to the existing R2-001 documentation finding. The checks confirm the handoff's new warning that a fresh receipt or generation can coexist with an unchanged disputed price. They also confirm its instruction to exclude unverified sessions from affected cutoffs. [Reviewed rule and worked example](../PHASE_1_AUDIT_REMEDIATION_HANDOFF.md#effect-on-earlier-sealed-history) · [R2 acceptance case](V1_GATE_1_RE_REVIEW_R2.md)

## Predecessor behavior

The CLI accepts a session date, reference and reason for `--correction`. The Python CSV service can also record an expected predecessor. A preview with a well-formed but incorrect predecessor still planned UPDATED. The administrative planner explicitly rejects a mismatched predecessor under P1-D11. These observations support the handoff's disclosure and call for no change to the current CLI contract. [CLI import arguments](../../src/trading_analysis/cli/data.py) · [Revision planner](../../src/trading_analysis/domain/revisions.py) · [P1-D11](../DECISIONS.md)

For a CSV recovery, read the target revision at the preview generation, compare it with the intended predecessor and supply that generation on the distinct correction request. The writer rejected a stale expected generation in the reviewer's test. After commit, verify the stored `previous_id`, each resulting revision and the pinned reads. A mismatch leaves the data unverified. [Receipt writer](../../src/trading_analysis/services/importing.py)

## Independent execution

Reviewer Codex inspected the working-tree handoff (SHA-256 `db5344feed1a66b3bf92396c21ac306dcbeda76daaa267757b2d297d0fc743c2`) and progress ledger (`864d03aa05e953a16afd632880f98495459478a2cde531d70d00e7b90d7982dc`). Local `master` and its remote-tracking reference pointed to `c681331`. Source, migrations and tests matched that commit. The reviewer carried forward the historical [R2 report](V1_GATE_1_RE_REVIEW_R2.md) and added this report and its index entry.

The reviewer ran three new synthetic cases per engine, starting with fresh SQLite files and isolated schemas on a newly initialized PostgreSQL 16.4 cluster. The archived `7cc500d` source wrote each generation 1. The current services performed the recovery. In a single run, all **16 targeted cases passed** with zero skips. Six were the new recovery probes, six were the existing administrative-predecessor unit cases and four were the two existing stale-preview integration cases across both engines. The reviewer verified the PostgreSQL data directory on loopback port 54329 before testing and removed the cluster after shutdown. The full-suite result of 1,882 belongs to R2.

**Acceptance for closure.** A reader following the revised text must keep generation 2's disputed Thursday out of calculations even when B's checksum matches, confirm generation 3 for both documented Friday outcomes, and still reproduce the old cutoffs. The earliest action for R2-001 is a handoff and progress-ledger edit using those criteria, followed by independent confirmation.
