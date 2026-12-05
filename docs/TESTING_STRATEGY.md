# Verification strategy

V1 proposal · pending independent review · [Documentation index](INDEX.md)

Turns the [acceptance cases](ACCEPTANCE_CRITERIA.md) into independent, repeatable checks. Implementation checks begin only after G0.

## Evidence by layer

| Layer | Oracle and evidence |
|---|---|
| Phase 0 | Source hashes, two local CSV reads, source documentation, manual design audit and automated Markdown/ID checks. No application test suite yet |
| Unit | Parameterized pytest against hand tables in the four technical method documents. Use exact decimals and M1 float tolerances. Test zero, tie, threshold ± one tick, seed boundary, missing prior reading, invalid config and gap |
| Property and regression | Random valid bars with fixed seeds. Scale price-unit results with positive price scaling, preserve dimensionless signals where thresholds scale too. Mirror signed extensions and events. Compare full/incremental/restarted state |
| Data and persistence | Synthetic multi-feed fixtures, SQL constraints, migrations both ways or restore, import and aggregation recipes, concurrent lock contention, transaction failures and attempted snapshot updates on SQLite and PostgreSQL |
| Service and presentation | Frozen clock and transport mocks, contract parity across API/CLI/UI, evidence authorization, report golden files in both languages, browser controls, keyboard labels, previews and partial bars |
| Operations | Worker crash before/after commit and send, duplicated schedules, quota/outage, malicious file and prompts, image/dependency scans, timed restore and workload budgets |
| Release | Private, permitted actual-file exercise and isolated synthetic incremental upload. External live checks require credentials, applicable rights and explicit authorization. No live sends in CI |

## Independent quantitative oracle

Reviewer derives expected rows with hand arithmetic or a separate scalar implementation/spreadsheet using the exact seed conventions. Store signed synthetic fixtures, source references, revision and expected event times. Never regenerate expected values from production code. For RSI/ATR/ADX include ≥2 smoothing updates after the seed. Check vendor/library disagreements by first-valid index, variance divisor, tie rules and seed origin before changing an expectation.

Mandatory TC-027 procedure

1. Pick T before, at and after a pivot confirmation, period close, publication delay and correction. Freeze profile, parameters, methodology, state origin and eligible revision IDs.
2. Run on a physically truncated archive of knowledge events ≤T. Run on full archive querying as-of T. Compare selected evidence, candles, indicators, confirmations, setups, scenarios and ledger through T.
3. Compare semantic fields with documented tolerances, exact decisions and statuses. Verify digest of every earlier stored snapshot before/after appending later facts. Add a future extreme and a correction to an old row with new availability. Neither may leak into T.
4. Repeat across batch sizes with identical availability schedules. A changed publication schedule is a separate experiment. Switch deliberately to event-time-only filtering and verify the fixture fails.

For metrics build a second event ledger by hand, tally denominators independently, test N=0 and all ambiguous. Reconcile card vs target populations and overlapping folds. Require a test exposing any financial defect before accepting its fix.

## Gate evidence

Every implementation phase runs applicable pytest unit, regression and integration suites, Ruff lint/format checks, mypy, schema/secret and dependency checks. Record test ID, environment/lock, input hashes, expected/observed, command, exit status, counts, exclusions and reviewer. Block on failed mandatory checks. Track branch coverage of financial event paths. Require a fixture for each lifecycle transition and conflicting-event priority. CI uses synthetic licensed-for-test fixtures only. Preserve minimized failing inputs when permitted.
