# Calculation contract and trend classification

V1 proposal · pending independent review · [Documentation index](INDEX.md)

Shared numerical rules for indicators and independent 1D, 1W and 1M summaries. [Structure and scenarios](MARKET_STRUCTURE_METHODOLOGY.md) use these outputs. [Backtesting](BACKTESTING_METHODOLOGY.md) defines labels and denominators.

## Contract M1 (proposed)

Keep analysis horizon (short/medium/long lookback) separate from outcome horizon H (scheduled daily sessions). Carry both in the configuration and all comparisons. Use a single instrument, price basis, source, calendar and methodology per stream. Take the ordered eligible prefix under [Data sources](DATA_SOURCES.md) and the [revision rules](DATA_DICTIONARY.md). A bar index counts completed observations of the specified timeframe. Current unfinished periods have a separate preview. A known missing expected bar breaks continuity. Restart recursive seeds, windows, swing discovery and structural context after the gap, suspend dependent active setups and mark crossing evaluations unresolved. Backfill creates a separate replay. A verified holiday does not break continuity.

Each output carries instrument, series, timeframe, end, availability, manifest ID, method/algorithm version, parameters/hash, unit, value(s), status and reason. Missing history → NULL/INSUFFICIENT_DATA with required and available counts. Undefined ratios → NULL/UNDEFINED unless a convention below applies. Propagate missing dependencies, suppress affected signals and retain independent results. Never backfill warm-up. Final values are confirmed at input availability, immutable within their lineage. Revisions trigger recomputation from the earliest affected dependency through the end. Candidate signals never feed confirmed calculations.

Source quotes and Fibonacci use exact finite decimals. Reject inputs exceeding declared precision. For recursive statistics use ordered float64 operations, pinned libraries and finite checks. Compare price levels as decimals, convert finite statistical boundaries by round-trip text. Use exact sign on stored values and strict comparisons unless specified. No display rounding in predicates. Synthetic fixtures below use absolute plus relative tolerance `1e−10 + 1e−10 × abs(expected)` for floating values and exact equality for discrete results. A boundary flip fails even within tolerance.

## Indicator definitions and fixture assertions

C, H, L denote close, high, low. All windows end at t inclusively. Subscript −1 means the previous eligible bar. Periods are positive integers, volatility n ≥ 2 and MACD fast < slow. Configure periods, pairs, band multiplier and alert thresholds. The formulas are conventional. Seeds, zero cases and signal rules are explicit implementation choices.

| Output and default | Definition and first valid observation (1-based) | Synthetic acceptance example |
|---|---|---|
| SMA 5,10,20,50,100,200 | Mean of last n closes at n | 2,4,6 → SMA3 = 4 |
| EMA 9,12,20,26,50,100,200 | Seed SMA at n, then E = αC + (1−α)E₋₁, α = 2/(n+1) | Append 10 to preceding example → EMA3 = 7 |
| MA diagnostics | Current, previous, one-bar difference, C−MA and 100(C/MA−1). Crossing up when previous spread ≤0 and current >0, down mirrored. Track C vs each MA and configured pairs. Golden/death = SMA50 crossing SMA200 up/down | Spreads −1,0,1 → one up event on third bar. No prior pair → no event |
| RSI14 | Wilder mean W of gains max(ΔC,0) and losses max(−ΔC,0). W seeds with n-sample mean then W = ((n−1)W₋₁+x)/n. RSI = 100G/(G+D) at n+1. Both zero → 50 | 10,12,11 → RSI2 = 66⅔. All gains/losses → 100/0 |
| MACD 12/26/9 | Line = E12−E26 at 26, signal = EMA9 of valid line at 34, histogram = line−signal. Use spread crossing rule on histogram | 1,2,3,4 with 2/3/2 → line 0.5 at 3 and 4, signal 0.5 and histogram 0 at 4 |
| Stochastic 14/3/3 | Raw K = 100(C−min L)/(max H−min L) over 14, slow K = SMA3(raw), D = SMA3(slow K). First 14/16/18. Flat range → undefined, restart smoothing | Range [8,12], C=11 → raw 75. Five such raw readings → K=D=75 |
| ROC12 | 100(C/C[t−n]−1) at n+1 | 80 → 88 over n bars gives 10% |
| ATR14, ATR% | TR = max(H−L, abs(H−C₋₁), abs(L−C₋₁)). Omit first bar. ATR = W(TR) at n+1. Percent = 100 ATR/C | Prior C=10, H=14,L=12 → TR=4. TRs 2,4 → ATR2=3, at C=12 → 25% |
| +DI, −DI, DX, ADX14 | u=H−H₋₁, v=L₋₁−L. +DM=u if u>max(0,v), else 0. −DM mirrored. DI±=100 W(DM±)/ATR. DX=100 abs(DI+−DI−)/(DI+ + DI−). Zero denominators give 0. DI/DX at n+1, ADX=W(DX) at 2n | Four bars with H=L=C=10,11,12,13, n=2 → DI+=100, DI−=0 at 3, ADX=100 at 4. Equal expansions give both DM=0 |
| Bollinger 20, k=2 | Middle SMA, lower/upper = middle ∓ k × population standard deviation of C at n | 2,4 with n=2 → middle 3, bands 1 and 5 |
| Rolling volatility 20 | Sample standard deviation (n−1 divisor) of n log returns ln(C/C₋₁), per-bar fraction at n+1, no implicit annualization | 1,2,2 with n=2 → ln(2)/√2 |
| Volume SMA20, optional | Mean of n reliable source volumes only, first at n | 1,3 → SMA2=2. One NULL → unavailable, price signals unchanged |

Each row defines named scalar fields, including each line or band separately. Price differences use quote units, DI/ADX/RSI/Stochastic are index points. Validate n−1/n boundaries and the exact first-valid indices. Averages and ADX lag, recursive values depend on seed origin, oscillators can saturate and dispersion bands imply no coverage probability. Use a stable variance algorithm. Store the warm-up origin even when displaying a short chart.

### Divergence and alerts

Compare consecutive confirmed same-type swings of the same detector. Read RSI or MACD **line at the extreme indices**. Lower low with higher oscillator → regular bullish divergence. Higher high with lower oscillator → bearish. Equality, missing readings or a continuity break produce no event. Emit once when both swings are known, with both IDs, oscillator values and confirmation time. Lows 100→95 and RSI 25→31 qualify only after the second confirmation. This lagging heuristic cannot establish reversal. RSI alerts use spread crossings of 30/70 and MACD alerts use histogram zero crossings. Retain historical events after later counter-signals.

## Trend and timeframe outputs

Proposed heuristic, computed independently per completed timeframe and selected horizon. Let s(x) be −1/0/+1 by sign.

- S = +1 for UP structure, −1 for DOWN, 0 for RANGE or TRANSITION. Unknown is missing.
- A = [s(C−EMA20) + s(EMA20−EMA50)]/2.
- M = [s(RSI14−50) + s(MACD histogram)]/2.
- F = [s(C−active AB midpoint) + s(C−nearest zone center)]/2. Use same-timeframe zones, minimum absolute center distance, then lower center and stable evidence key. Inside the zone use zero for its term.
- Direction score = 100(0.35 S + 0.25 A + 0.20 M + 0.20 F). Strength score = absolute direction score. Publish ADX separately as directionless strength. Require all positively weighted components, weights nonnegative summing to one. Missing input → INSUFFICIENT_DATA, no score. Unused MA200 may be NULL.

| Score x | Class |
|---|---|
| x ≥ 60 | STRONG_BULLISH |
| 20 ≤ x < 60 | BULLISH |
| −20 < x < 20 | SIDEWAYS |
| −60 < x ≤ −20 | BEARISH |
| x ≤ −60 | STRONG_BEARISH |

S=1, A=1, M=0, F=−1 gives 40, BULLISH, strength 40. Test ±20 and ±60 exactly and reverse ADX alone without changing direction. Calculate weighted classifications from decimal weights and half-integer components exactly. Thresholds, component periods and weights are configurable and unvalidated. Correlation can exaggerate apparent agreement.

Return latest completed close/end, structure, active setup, MA configuration and values, RSI/MACD/ADX/ATR, zones, components, class, strength, warnings and missingness per timeframe. Join backward by availability at a common cutoff. Keep conflicting directions visible. Overview changes use latest daily close vs the previous daily close and the last completed week/month close **preceding the week/month containing that daily label**, both absolute and percent. Missing reference → NULL. A partial monthly candle cannot supply a monthly trend.
