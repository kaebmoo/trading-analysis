# Verification strategy

V1 proposal · contract M2 · owner selections of 2026-12-07 applied · pre-P02 design verified in the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md) · [Documentation index](INDEX.md)

Turns the [acceptance cases](ACCEPTANCE_CRITERIA.md) into independent, repeatable checks. Implementation checks begin only after G0.

## Evidence by layer

| Layer | Oracle and evidence |
|---|---|
| Phase 0 | Source hashes, two local CSV reads, source documentation, manual design audit and automated Markdown/ID checks. No application test suite yet |
| Unit | Parameterized pytest against hand tables in the four technical method documents. Use exact decimals and M2 float tolerances. Test zero, tie, threshold ± one tick, seed boundary, missing prior reading, invalid config and gap |
| Property and regression | Random valid bars with fixed seeds. Scale price-unit results with positive price scaling, preserve dimensionless signals where thresholds scale too. Mirror signed extensions and events. Compare full/incremental/restarted state |
| Data and persistence | Synthetic multi-feed fixtures, SQL constraints, migrations both ways or restore, import and aggregation recipes, concurrent lock contention, transaction failures and attempted snapshot updates on SQLite and PostgreSQL |
| Service and presentation | Frozen clock and transport mocks, contract parity across API/CLI/UI, evidence authorization, report golden files in both languages, browser controls, keyboard labels, previews and partial bars |
| Operations | Worker crash before/after commit and send, duplicated schedules, quota/outage, malicious file and prompts, image/dependency scans, timed restore and workload budgets |
| Release | Private, permitted actual-file exercise and isolated synthetic incremental upload. External live checks require credentials, applicable rights and explicit authorization. No live sends in CI |

## Independent quantitative oracle

Reviewer derives expected rows with hand arithmetic or a separate scalar implementation/spreadsheet using the exact seed conventions. Store signed synthetic fixtures, source references, revision and expected event times. Never regenerate expected values from production code. For RSI/ATR/ADX include ≥2 smoothing updates after the seed. Fixtures A1 to A4 in the [calculation contract](ANALYSIS_METHODOLOGY.md) and the [Fibonacci document](FIBONACCI_METHODOLOGY.md) carry them. Three deliberately wrong variants must fail on the bar stated there: a rolling-mean RSI, a Wilder mean with the EMA factor 2/(n+1) and a directional movement that keeps both moves on an outside bar. Check vendor/library disagreements by first-valid index, variance divisor, tie rules and seed origin before changing an expectation.

Mandatory Phase 2 prefix-equivalence procedure

Cases TC-023b to TC-023e of the [acceptance register](ACCEPTANCE_CRITERIA.md), specified in the [method decision package](PHASE_2_METHOD_DECISIONS.md). For every cutoff T, what the pipeline reports as known at T must not depend on any bar that became available after T.

1. Scope. Every pure Phase 2 output on 1D, 1W and 1M: indicator fields, crossing and alert events, swing candidates and confirmed swings, divergences, structure labels and break events, Fibonacci setups with transitions and levels, zones, trend components with class and flags, and scenario cards with bounds, predicates, targets and eligibility.
2. Inputs. Hand fixtures B1, B2, F-002, the record-close cards, the gap fixture and one bar that becomes available two sessions late. At least four seeded synthetic series of 2,520 daily bars stored with their SHA-256, two without drift and two with +0.05% per day, with at least one verified closure. Run each series once more with one missing expected session.
3. Procedure. Run the pipeline on the bars available at or before T. Append the later bars, run on the extended history as of T and compare. Feed the same bars one at a time and compare the state at T. With T on the last session of a week, that week's bar is in both outputs and no output may reflect the following Monday.
4. Cutoffs. Every bar of each hand fixture. At least 200 per seeded series, including every bar of the last 60, the bars before, at and after each of the first 20 swing confirmations, the last session of at least 20 weeks and 12 months and the session after each, and the bars around the first valid index of each indicator, each setup transition, each card issue, the gap and the closure.
5. Comparison. Exact equality for statuses, classes, event types and order, bar references, availability and confirmation times, decimal levels, identifiers and reasons. M2 tolerance for floating statistics, and a boundary flip fails. Surrogate identifiers are compared through canonical content keys.
6. Mutations. Inject each look-ahead alone through a test-only switch and require a failure: a one-bar shift in each stage (indicators, swings, structure, setups, zones, trend, cards), a swing reported as known at its extreme bar, a weekly or monthly bar built from an unfinished period, anchor selection that uses a swing confirmed after T, and a prefix cut by session date instead of availability. A mutation that survives is a defect of the test.
7. Pass rule. Zero differences without mutation and at least one under every mutation. Run the harness at the gate of each task P02-T01 to P02-T04 for the stages delivered so far and in full at the Phase 2 gate. Record fixture hashes, cutoff and comparison counts and the command.
8. Evidence timing. On 2026-12-08 the owner decided that this reviewed design is accepted before Phase 2 starts, that the executable test with its mutations must run and pass in CI when each task is delivered, and that the full run is required before Phase 2 closes. A task without that evidence is not DONE.

Mandatory TC-027 procedure

1. Pick T before, at and after a pivot confirmation, period close, publication delay and correction. Freeze profile, parameters, methodology, state origin and eligible revision IDs.
2. Run on a physically truncated archive of knowledge events ≤T. Run on full archive querying as-of T. Compare selected evidence, candles, indicators, confirmations, setups, scenarios and ledger through T.
3. Compare semantic fields with documented tolerances, exact decisions and statuses. Verify digest of every earlier stored snapshot before/after appending later facts. Add a future extreme and a correction to an old row with new availability. Neither may leak into T.
4. Repeat across batch sizes with identical availability schedules. A changed publication schedule is a separate experiment. Switch deliberately to event-time-only filtering and verify the fixture fails.

For metrics build a second event ledger by hand, tally denominators independently, test N=0 and all ambiguous. Reconcile card vs target populations and overlapping folds. Require a test exposing any financial defect before accepting its fix.

## Gate evidence

Every implementation phase runs applicable pytest unit, regression and integration suites, Ruff lint/format checks, mypy, schema/secret and dependency checks. Record test ID, environment/lock, input hashes, expected/observed, command, exit status, counts, exclusions and reviewer. Block on failed mandatory checks. Track branch coverage of financial event paths. Require a fixture for each lifecycle transition and conflicting-event priority. CI uses synthetic licensed-for-test fixtures only. Preserve minimized failing inputs when permitted.
