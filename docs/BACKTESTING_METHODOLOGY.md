# Walk-forward evaluation

V1 proposal · contract M2 · owner selections of 2026-12-07 applied · pre-P02 design verified in the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md) · [Documentation index](INDEX.md)

Defines analytical outcomes for M2. Changes from M1 are recorded in the [method decision package](PHASE_2_METHOD_DECISIONS.md). Use the same [event rules](MARKET_STRUCTURE_METHODOLOGY.md) as continuous analysis and the same [knowledge-time filter](DATA_DICTIONARY.md). No performance is estimated in Phase 0.

## Replay protocol

```mermaid
flowchart LR
    A[Freeze manifests and folds] --> B[Advance decision clock]
    B --> C[Select available final revisions]
    C --> D[Score earlier eligible decisions]
    D --> E[Update features and confirmed state]
    E --> F[Store replay snapshot and new conditions]
    F -->|next release| B
    F -->|end| G[Censor incomplete windows]
    G --> H[Compare held-out cohorts with baselines]
```

Record source, instrument, parameters, methodology, code, seed, dependency lock, calendar, vintages, latency, observation and knowledge cutoffs at each step. Process availability batches in deterministic order, then session end and revision sequence. Evaluate newly visible outcome bars in session order. A delayed batch cannot issue signals at earlier closes. Missing expected sessions censor the affected windows. Evaluate the first accepted final revision, freeze outcome IDs and expose corrected results only in a separately labeled replay. A correction becoming known can affect future forecasts. Reconstruct state on its new input branch without rewriting prior forecasts or awards.

Issue once per new completed originating timeframe, not on every daily update of a weekly forecast. Evaluate on full daily sessions after availability. Record the first eligible session and decision price P (latest eligible daily close at issuance). Exclude stale inputs by pinned freshness rule. Historical production snapshots, strict walk-forward replay and assumed-final CSV reconstruction are distinct cohorts. The supplied file supports only the last for dates before ingestion. No current-vintage result establishes what was actually known then.

## Experiment design

Pre-register target population, measure, cadence, baseline, feature set, config grid, folds, latency and exclusion rules. Proposed split by unique daily sessions: first floor(.60N) development, through floor(.80N) validation, remainder sealed test. Use expanding training windows within development with successive chronological validation blocks. For example, train first 30%, predict next 10%, then train 40%, predict next 10%, then train 50%, predict next 10%. Fit transformations only on the training prefix. Warm recursive state from earlier known observations. Never shuffle or train on future survivors.

Purge origins whose label, failure window or confirmation knowledge crosses a fold boundary. Require at least H sessions of separation for H-session labels and f timeframe bars for breakout labels. Freeze candidates on development, choose on validation, freeze again before opening test once. Report all attempted configurations, cohort sizes and failed folds. If revising after test, require a fresh holdout. Insufficient folds → no out-of-sample claim.

Compare on shared origins against always-up, last H-session direction and no-change trend. For targets compare a fixed ±1 issuance ATR14 daily distance from confirmation close with identical activation, direction, invalidation and expiry. Report baseline coverage and paired differences. Predeclare sensitivity slices (ATR reversal 1.5/2/2.5, pivot 3/5/7, zone tolerance .25/.5/.75, confirmation delay, horizon, trend boundaries, anchor ranking and holiday assumptions). Include default and neighbors. No optimization on the sealed test.

## Denominators

Stratify by mode, vintage, origin timeframe, horizon H ∈ {5,10,20,60}, direction, target ordinal, basis of bound and target (TECHNICAL or PROJECTED) and fold. The default H is 20 for daily cards and 60 for weekly and monthly cards. Each armed target carries its distance in daily ATR14 units recorded at arming. A target recorded as ineligible, including one below the minimum distance, never enters N. Distance bands and a distance-matched baseline remain open under P0-BACKTEST-001 for the pre-P04 review. Primary rates use mature windows with H complete eligible daily sessions even when resolved early. Report partial early outcomes separately. An expected bar delayed within grace keeps the window pending. Missing beyond grace, an opportunity lost to unresolved latency, or an incomplete observation horizon is censored. Count censoring once per origin and publish reasons. Print issued, unavailable, activated, confirmed, skipped, never activated, censored and ambiguous counts. A missing denominator returns NULL. For overlapping observations use paired moving-block bootstrap by issuance date (block ≥ H sessions, 1,000 replicates, fixed seed, percentile 95% interval). Keep all related cards together. Omit intervals with fewer than 10 blocks and disclose dependence and sample limitations.

Let N be mature armed targets. Partition into h unambiguous first touches, i invalidated before first touch, e expired without touch, a ambiguous first outcomes. N=h+i+e+a. Let Q be mature cards with at least one armed target. Let U be mature available cards activated at least once, counted once even after resets.

| Measure | Numerator / population or estimator |
|---|---|
| Target hit rate | h/(N−a). Also report h/N and (h+a)/N as bounds |
| Close confirmation | Number with a nonconflicting close confirmation by H / N |
| Target expiration / ambiguity | e/N and a/N respectively |
| Conditional scenario success | First eligible target hit cards / (Q minus cards with ambiguous first target). Also give success/U and activation coverage U/mature available cards |
| Scenario invalidation | Cards with any invalidation event through H / U, including after a hit. Separately count preconfirmation failures |
| Mean / median time to target | Count full eligible daily sessions from arming through first touch for h hits, first full subsequent session = 1. Also show latency from issuance. Hit-only estimates omit failures |
| Directional accuracy | Correct sign of C_H−P / mature non-sideways, nonmissing trend forecasts. Collapse strong classes to sign. Zero realized move is a miss |
| Trend classification accuracy | Exact 5-class matches / mature forecasts with class and positive issuance daily ATR14. Realized z=(C_H−P)/(ATR14 × √H). Map z using the trend table on 40z, i.e. cut points ±0.5 and ±1.5. Report confusion matrix. These labels are heuristic |
| False breakout rate | Linked failures / confirmed BOS, CHoCH and range breaks with f complete subsequent **origin timeframe** bars. Separate from H-session cohort |
| MFE / MAE | Per mature armed card from confirmation close P₀ across all eligible daily bars after confirmation through H, even after a hit. Up MFE=max(0,max High−P₀), MAE=max(0,P₀−min Low). Down swaps formulas. Sideways uses midpoint direction. Report nonnegative price units and 100×distance/P₀, mean and median over cards with ≥1 post-confirmation bar |

Example h=2,i=1,e=1,a=1 → primary 50%, bounds 40–60%, ambiguity and expiry 20% each. Hit delays 1,3 → mean and median 2. Up P₀=100, extrema 108/97 → MFE 8, MAE 3. An unarmed card never enters N. Confirmation on H with no subsequent opportunity is logged as an unarmed expiry. Verify a hand ledger including late publication, collision, correction, zero move and right censoring.

## Optional strategy research

Disabled pending separate execution specification. Require explicit entry/exit timing, stop rules, gap and collision policy, costs, spread, slippage, financing, currency, position sizing, overlapping exposure, capital and execution venue. Only then calculate peak-to-trough equity drawdown, gross profit/absolute gross loss and frequency-consistent excess-return Sharpe with declared risk-free rate and annualization. Undefined denominators remain NULL. Analytical excursions and hit rates cannot establish investment returns.
