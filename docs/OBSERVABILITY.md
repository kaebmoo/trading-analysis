# Operational checks

V1 proposal · pending independent review · [Documentation index](INDEX.md)

V1 monitoring and incident evidence for [deployment](DEPLOYMENT.md). Targets below are proposals to benchmark in Phase 9.

Emit structured UTC logs with correlation, work/import/run IDs, phase, mode, elapsed time, counts and safe error code. Keep IDs out of metric labels. Bound labels to provider, role, timeframe, operation and outcome. Audit profile changes, revisions, writes, live publication, authentication failures and delivery decisions under [Security](SECURITY.md).

| Signal | Trigger and operator response |
|---|---|
| Provider latency, final-bar age, quota, rejects and gaps | Compare with scheduled close + provider grace, never wall-clock weekends alone. Alert on missed finality, freeze dependent signals and check receipt |
| Job queue age, lease conflicts, retries, run duration | Alert on expired claim or backlog beyond schedule grace. Check DB locks and replay by idempotency key |
| Snapshot integrity, stale revision, coverage, ambiguous outcomes | Digest mismatch or future reference stops publication. Inspect pinned manifest and prior head. Track warm-up and ambiguity separately from failures |
| API latency, errors, auth denials | Probe liveness and database/migration readiness separately. Sustained errors → check rollout, saturation and scope enforcement |
| LLM validation failures, usage, fallback rate | Disable provider on cost cap or repeated invalid claims. Keep deterministic reports |
| Delivery unknowns, failures, duplicates prevented | Surface UNKNOWN immediately, reconcile before any resend |
| Backup age, disk growth, restore duration | Alert after 24 h without success or low free space. Verify restore before retention cleanup |

Proposed benchmark on a declared 4-core / 8 GiB host, local database, 10,000 synthetic daily bars, one instrument. Record cold import and replay wall time and peak memory. Warm latest-snapshot read p95 ≤500 ms over 100 requests at concurrency 5. Single-day update ≤10 s excluding external calls. No accepted jobs lost in worker restart. Measure SQLite and PostgreSQL separately. Tune or formally revise budgets before release. No benchmark was run in Phase 0.
