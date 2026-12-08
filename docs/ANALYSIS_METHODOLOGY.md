# Calculation contract and trend classification

V1 proposal · contract M2 · owner selections of 2026-12-07 applied · pre-P02 design verified in the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md) · [Documentation index](INDEX.md)

Shared numerical rules for indicators and independent 1D, 1W and 1M summaries. [Structure and scenarios](MARKET_STRUCTURE_METHODOLOGY.md) use these outputs. [Backtesting](BACKTESTING_METHODOLOGY.md) defines labels and denominators.

M2 replaces the unimplemented M1 proposal. The [method decision package](PHASE_2_METHOD_DECISIONS.md) records every change with its old and new behaviour, the owner's selections O1 to O8 and the technical defaults that still await the independent reviewer. A reference to M1 in a document that has not been revised yet means this contract. No result was stored under M1, so no migration arises. A later change needs a new method version and a paired replay under D07.

## Contract M2 (proposed)

Keep analysis horizon (short/medium/long lookback) separate from outcome horizon H (scheduled daily sessions). Carry both in the configuration and all comparisons. Use a single instrument, price basis, source, calendar and methodology per stream. Take the ordered eligible prefix under [Data sources](DATA_SOURCES.md) and the [revision rules](DATA_DICTIONARY.md). A bar index counts completed observations of the specified timeframe inside one continuity segment. Current unfinished periods have a separate preview. A known missing expected bar breaks continuity and the gap rule below applies. Backfill creates a separate replay. A verified holiday does not break continuity.

Each output carries instrument, series, timeframe, end, availability, manifest ID, method/algorithm version, parameters/hash, unit, value(s), status and reason. Missing history → NULL/INSUFFICIENT_DATA with required and available counts. Undefined ratios → NULL/UNDEFINED unless a convention below applies. Propagate missing dependencies, suppress affected signals and retain independent results. Never backfill warm-up. Final values are confirmed at input availability, immutable within their lineage. Revisions trigger recomputation from the earliest affected dependency through the end. Candidate signals never feed confirmed calculations.

Source quotes and Fibonacci use exact finite decimals. Reject inputs exceeding declared precision. For recursive statistics use ordered float64 operations, pinned libraries and finite checks. Compare price levels as decimals. A float statistic enters a price comparison only through the conversion steps below. Use exact sign on stored values and strict comparisons unless specified. No display rounding in predicates. Synthetic fixtures below use absolute plus relative tolerance `1e−10 + 1e−10 × abs(expected)` for floating values and exact equality for discrete results. A boundary flip fails even within tolerance.

### Gap rule

1. A gap exists when an expected session of the series' session profile has no eligible completed bar at the cutoff: missing, partial only, withdrawn or rejected. A closure listed in the profile is not expected and is not a gap. On 1W and 1M a period with a missing expected session never becomes final, so that period is a gap on that timeframe.
2. A continuity segment is a maximal run of expected sessions that all have eligible bars. Bar counts restart at 1 in each segment.
3. Indicators. Every window and recursion restarts in the new segment and first-valid indices apply inside it. Until then the value is NULL with status INSUFFICIENT_DATA, reason CONTINUITY_GAP and the required and available counts. Values of the earlier segment stay as computed.
4. Crossings. The remembered sign is cleared. No event pairs a spread before the gap with one after it.
5. Swings. Confirmed swings before the gap stay CONFIRMED. The pending candidate becomes INVALIDATED with reason CONTINUITY_GAP. Discovery restarts without a direction and no leg spans a gap. See [swing detection](SWING_DETECTION_METHODOLOGY.md).
6. Divergences and structure. No divergence compares swings across a gap. The structure context restarts as UNKNOWN and a break attempt in progress is cancelled with reason CONTINUITY_GAP.
7. Fibonacci setup. The incumbent becomes INVALIDATED with reason CONTINUITY_GAP on the first bar after the gap and does not resume. The slot reports NO_ACTIVE_SETUP with reason CONTINUITY_GAP until a leg of the new segment is eligible. See [setups](FIBONACCI_METHODOLOGY.md).
8. Zones, trend and cards. Zones are rebuilt from evidence of the current segment. A prior week, month or year with a gap supplies no extreme. The trend class is INSUFFICIENT_DATA with reason CONTINUITY_GAP until S, A and M are available again. Unresolved targets and cards already issued are censored and earlier hits are kept.
9. Repair. When the missing bar is imported later or the calendar is corrected, analysis at later cutoffs runs on the repaired history as a separate replay. Outputs published before the repair are not rewritten.

Eight expected sessions with session 5 missing and closes 10, 12, 14, 16, missing, 20, 22, 24 give SMA3 = 12 and 14 at sessions 3 and 4, NULL at sessions 6 and 7 with 1 of 3 and 2 of 3 bars, and 22 at session 8. If session 5 is a verified closure the same prices give 50/3 at session 6 and 58/3 at session 7. A spread of −1 at session 4 and +1 at session 6 across the gap emits no crossing.

### Statistical value in a price comparison

1. Compute the statistic, for example ATR14, in float64 with the pinned operation order.
2. Convert it to a decimal through the shortest decimal text that reads back as the same float64.
3. Build the boundary in exact decimal arithmetic from that decimal and the price.
4. Compare the decimal price with the decimal boundary, strictly or not as the rule states. Never round either side to the display scale.

An ATR computed as 0.1 + 0.2 in float64 has the shortest text 0.30000000000000004. With k = 2 and a low of 100.00 the boundary is 100.60000000000000008. A close of 100.60 does not satisfy C ≥ boundary although both display as 100.60.

## Indicator definitions and fixture assertions

C, H, L denote close, high, low. All windows end at t inclusively. Subscript −1 means the previous eligible bar. Periods are positive integers, volatility n ≥ 2 and MACD fast < slow. Configure periods, pairs, band multiplier and alert thresholds. The formulas are conventional. Seeds, zero cases and signal rules are explicit implementation choices.

| Output and default | Definition and first valid observation (1-based) | Synthetic acceptance example |
|---|---|---|
| SMA 5,10,20,50,100,200 | Mean of last n closes at n | 2,4,6 → SMA3 = 4 |
| EMA 9,12,20,26,50,100,200 | Seed SMA at n, then E = αC + (1−α)E₋₁, α = 2/(n+1) | Append 10 to preceding example → EMA3 = 7 |
| MA diagnostics | Current, previous, one-bar difference, C−MA and 100(C/MA−1). Crossings follow the crossing rule below. Track C vs each MA and configured pairs. Golden/death = SMA50 crossing SMA200 up/down | Spreads −1,0,1 → one up event on third bar. 1,0,1 → no event. No prior pair → no event |
| RSI14 | Wilder mean W of gains max(ΔC,0) and losses max(−ΔC,0). W seeds with n-sample mean then W = ((n−1)W₋₁+x)/n. RSI = 100G/(G+D) at n+1. Both zero → 50 | 10,12,11 → RSI2 = 66⅔. All gains/losses → 100/0. Updates after the seed in fixture A1 |
| MACD 12/26/9 | Line = E12−E26 at 26, signal = EMA9 of valid line at 34, histogram = line−signal. Use spread crossing rule on histogram | 1,2,3,4 with 2/3/2 → line 0.5 at 3 and 4, signal 0.5 and histogram 0 at 4. Later bars in fixture A3 |
| Stochastic 14/3/3 | Raw K = 100(C−min L)/(max H−min L) over 14, slow K = SMA3(raw), D = SMA3(slow K). First 14/16/18. Flat range → undefined, restart smoothing | Range [8,12], C=11 → raw 75. Five such raw readings → K=D=75 |
| ROC12 | 100(C/C[t−n]−1) at n+1 | 80 → 88 over n bars gives 10% |
| ATR14, ATR% | TR = max(H−L, abs(H−C₋₁), abs(L−C₋₁)). Omit first bar. ATR = W(TR) at n+1. Percent = 100 ATR/C | Prior C=10, H=14,L=12 → TR=4. TRs 2,4 → ATR2=3, at C=12 → 25%. Updates after the seed in fixture A2 |
| +DI, −DI, DX, ADX14 | u=H−H₋₁, v=L₋₁−L. +DM=u if u>max(0,v), else 0. −DM mirrored. DI±=100 W(DM±)/ATR. DX=100 abs(DI+−DI−)/(DI+ + DI−). Zero denominators give 0. DI/DX at n+1, ADX=W(DX) at 2n | Four bars with H=L=C=10,11,12,13, n=2 → DI+=100, DI−=0 at 3, ADX=100 at 4. Equal expansions give both DM=0. Down, inside and outside bars in fixture A2 |
| Bollinger 20, k=2 | Middle SMA, lower/upper = middle ∓ k × population standard deviation of C at n | 2,4 with n=2 → middle 3, bands 1 and 5 |
| Rolling volatility 20 | Sample standard deviation (n−1 divisor) of n log returns ln(C/C₋₁), per-bar fraction at n+1, no implicit annualization | 1,2,2 with n=2 → ln(2)/√2 |
| Volume SMA20, optional | Mean of n reliable source volumes only, first at n | 1,3 → SMA2=2. One NULL → unavailable, price signals unchanged |

Each row defines named scalar fields, including each line or band separately. Price differences use quote units, DI/ADX/RSI/Stochastic are index points. Validate n−1/n boundaries and the exact first-valid indices. Averages and ADX lag, recursive values depend on seed origin, oscillators can saturate and dispersion bands imply no coverage probability. Use a stable variance algorithm. Store the warm-up origin even when displaying a short chart.

### Crossing rule

1. Keep one remembered sign per tracked spread and continuity segment, initially none.
2. On each bar take the sign of the stored spread: +1, 0 or −1.
3. Sign 0 emits nothing and keeps the remembered sign.
4. A non-zero sign with no remembered sign is remembered and emits nothing.
5. A non-zero sign equal to the remembered sign emits nothing.
6. A non-zero sign opposite to the remembered sign emits one event on this bar, UP for +1 and DOWN for −1, and is remembered.
7. A continuity gap clears the remembered sign.

The rule applies to C against each MA, configured MA pairs, RSI against 30 and 70 and the MACD histogram against zero. Events always alternate.

| Spreads | Events as direction @ bar |
|---|---|
| −1, 1, 0, 1 | UP @2 |
| 1, 0, 1 | none |
| −1, 0, 1 | UP @3 |
| 0, 0, 1 | none |
| 1, 0, −1 | DOWN @3 |
| 1, −1, 0, −1, 2 | DOWN @2, UP @5 |
| −1, 0, 0, −1 | none |
| 0, −2, 0, 3 | UP @4 |

### Reference fixtures with updates after the seed

Exact fractions derived from the definitions above, independently of any implementation. Bars are numbered from 1. Every recursive indicator fixture holds at least two updates after its seed.

A1 · Wilder RSI with n = 3. G and D are the Wilder means of gains and losses.

| Bar | Close | Gain | Loss | G | D | RSI3 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 10 | — | — | — | — | — |
| 2 | 11 | 1 | 0 | — | — | — |
| 3 | 10 | 0 | 1 | — | — | — |
| 4 | 12 | 2 | 0 | 1 | 1/3 | 75 |
| 5 | 11 | 0 | 1 | 2/3 | 5/9 | 600/11 ≈ 54.545455 |
| 6 | 13 | 2 | 0 | 10/9 | 10/27 | 75 |
| 7 | 12 | 0 | 1 | 20/27 | 47/81 | 6000/107 ≈ 56.074766 |

A2 · ATR, DI, DX and ADX with n = 3. Bar 2 is an up bar, bar 3 a down bar, bar 4 an inside bar and bar 5 an outside bar. W(x) is the Wilder mean of x.

| Bar | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| High | 10 | 12 | 11 | 10 | 13 | 14 | 13 | 12 |
| Low | 8 | 9 | 7 | 8 | 7 | 11 | 9 | 8 |
| Close | 9 | 11 | 8 | 9 | 12 | 13 | 10 | 11 |
| TR | — | 3 | 4 | 2 | 6 | 3 | 4 | 4 |
| +DM | — | 2 | 0 | 0 | 3 | 1 | 0 | 0 |
| −DM | — | 0 | 2 | 0 | 0 | 0 | 2 | 1 |
| ATR3 = W(TR) | — | — | — | 3 | 4 | 11/3 | 34/9 | 104/27 |
| W(+DM) | — | — | — | 2/3 | 13/9 | 35/27 | 70/81 | 140/243 |
| W(−DM) | — | — | — | 2/3 | 4/9 | 8/27 | 70/81 | 221/243 |
| +DI3 | — | — | — | 200/9 | 325/9 | 3500/99 | 3500/153 | 1750/117 |
| −DI3 | — | — | — | 200/9 | 100/9 | 800/99 | 3500/153 | 425/18 |
| DX3 | — | — | — | 0 | 900/17 | 2700/43 | 0 | 8100/361 |
| ADX3 = W(DX) | — | — | — | — | — | 28200/731 | 18800/731 | 19494700/791673 |

ADX3 at bars 6 to 8 is approximately 38.577291, 25.718194 and 24.624687.

A3 · MACD 2/3/2 on closes 1, 2, 4, 7, 11, 16, 22.

| Bar | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|
| EMA2 | 3/2 | 19/6 | 103/18 | 499/54 | 2227/162 | 9355/486 |
| EMA3 | — | 7/3 | 14/3 | 47/6 | 143/12 | 407/24 |
| Line | — | 5/6 | 19/18 | 38/27 | 593/324 | 4453/1944 |
| Signal | — | — | 17/18 | 203/162 | 398/243 | 2015/972 |
| Histogram | — | — | 1/9 | 25/162 | 187/972 | 47/216 |

Three deliberately wrong variants must fail. A rolling-mean RSI gives 75, 50, 80, 50 at bars 4 to 7 of A1. A Wilder mean with the EMA factor 2/(n+1) gives RSI 75, 300/7, 1500/19, 1500/31 on A1 and ATR3 3, 9/2, 15/4, 31/8, 63/16 on A2. A directional movement that keeps both moves on the outside bar gives −DM = 1 and −DI3 = 175/9 at bar 5 of A2. Each first differs at bar 5.

### Divergence and alerts

Compare consecutive confirmed same-type swings of the same detector. Read RSI or MACD **line at the extreme indices**. Lower low with higher oscillator → regular bullish divergence. Higher high with lower oscillator → bearish. Equality, missing readings or a continuity break produce no event. Emit once when both swings are known, with both IDs, oscillator values and confirmation time. Lows 100→95 and RSI 25→31 qualify only after the second confirmation. This lagging heuristic cannot establish reversal. RSI alerts use spread crossings of 30/70 and MACD alerts use histogram zero crossings. Retain historical events after later counter-signals.

## Trend and timeframe outputs

Proposed heuristic, computed independently per completed timeframe and selected horizon. Let s(x) be −1/0/+1 by sign.

- S = +1 for UP structure, −1 for DOWN, 0 for RANGE or TRANSITION. Unknown is missing.
- A = [s(C−EMA20) + s(EMA20−EMA50)]/2.
- M = [s(RSI14−50) + s(MACD histogram)]/2.
- f1 = s(C−active AB midpoint), with midpoint (A+B)/2. It exists only while the [slot](FIBONACCI_METHODOLOGY.md) holds an ACTIVE setup.
- f2 = s(C−nearest zone center). It exists when at least one same-timeframe zone exists. Use minimum absolute center distance, then lower center and stable evidence key. Inside the zone f2 = 0.
- F = (f1+f2)/2 when both terms exist, the single term when exactly one exists, and absent when neither exists. Publish the basis of F as SETUP_AND_ZONE, ZONE_ONLY, SETUP_ONLY or NONE, and with no active setup also the slot reason.
- Direction score with F = 100(0.35 S + 0.25 A + 0.20 M + 0.20 F). Without F = 100(0.35 S + 0.25 A + 0.20 M)/0.80. Strength score = absolute direction score. Weights are nonnegative and sum to one.
- S, A or M missing → INSUFFICIENT_DATA, no score, with the component and its required and available bar counts. A missing setup or zone never yields INSUFFICIENT_DATA. Unused MA200 may be NULL.

| Score x | Class |
|---|---|
| x ≥ 60 | STRONG_BULLISH |
| 20 ≤ x < 60 | BULLISH |
| −20 < x < 20 | SIDEWAYS |
| −60 < x ≤ −20 | BEARISH |
| x ≤ −60 | STRONG_BEARISH |

After mapping the score apply two structure rules. A STRONG_BULLISH score with S ≠ +1 is published as BULLISH and a STRONG_BEARISH score with S ≠ −1 as BEARISH, each with flag STRONG_CAPPED_NO_STRUCTURE. A bullish class with S = −1 or a bearish class with S = +1 keeps its class and carries flag CLASS_AGAINST_STRUCTURE. Publish ADX14 separately as directionless strength with a qualifier: TRENDING at ADX14 ≥ 25, NOT_TRENDING below and UNAVAILABLE before bar 28. ADX never changes a score or a class. The value 25 is conventional, configurable and unvalidated.

| S | A | M | f1 | f2 | F | Score | Published class, basis and flags |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 1 | 0 | −1 | −1 | −1 | 40 | BULLISH, SETUP_AND_ZONE |
| 1 | 1 | 0 | absent | −1 | −1 | 40 | BULLISH, ZONE_ONLY |
| 1 | 1 | 0 | absent | 0 | 0 | 60 | STRONG_BULLISH, ZONE_ONLY |
| 1 | 1 | 0 | absent | +1 | +1 | 80 | STRONG_BULLISH, ZONE_ONLY |
| 1 | 1 | 0 | +1 | −1 | 0 | 60 | STRONG_BULLISH, SETUP_AND_ZONE |
| 1 | 1 | 0 | absent | absent | absent | 75 | STRONG_BULLISH, NONE |
| 1 | ½ | 0 | absent | absent | absent | 59.375 | BULLISH, NONE |
| 0 | 1 | 1 | +1 | +1 | +1 | 65 | BULLISH, STRONG_CAPPED_NO_STRUCTURE |
| −1 | 1 | 1 | +1 | +1 | +1 | 30 | BULLISH, CLASS_AGAINST_STRUCTURE |
| 0 | 0 | 0 | +1 | +1 | +1 | 20 | BULLISH |

Over S ∈ {−1, 0, 1} and A, M, F ∈ {−1, −½, 0, ½, 1} the 375 combinations give 25 STRONG_BULLISH, 101 BULLISH, 123 SIDEWAYS, 101 BEARISH and 25 STRONG_BEARISH. Two are capped and six carry CLASS_AGAINST_STRUCTURE.

S=1, A=1, M=0, F=−1 gives 40, BULLISH, strength 40. Test ±20 and ±60 exactly and reverse ADX alone without changing direction or class. Calculate weighted classifications from decimal weights and half-integer components exactly. Thresholds, component periods and weights are configurable and unvalidated. Correlation can exaggerate apparent agreement.

Return latest completed close/end, structure, active setup or slot status, MA configuration and values, RSI/MACD/ADX/ATR, zones, components with the basis of F, class, flags, strength, ADX qualifier, warnings and missingness per timeframe. Join backward by availability at a common cutoff. Keep conflicting directions visible. Overview changes use latest daily close vs the previous daily close and the last completed week/month close **preceding the week/month containing that daily label**, both absolute and percent. Missing reference → NULL. A partial monthly candle cannot supply a monthly trend.

## Phase 2 glossary

The Phase 1 terms are defined in the [data dictionary](DATA_DICTIONARY.md).

| Term | Meaning |
|---|---|
| Slot | The single place that holds at most one active automated Fibonacci setup for one lineage, timeframe, horizon and anchor strategy |
| Card | One conditional scenario for one timeframe and horizon with frozen bounds, predicates, targets and horizon |
| Bundle | All Phase 2 outputs for the three timeframes computed from one input prefix, cutoff, configuration and method version |
| Overlay | Optional display of zones from another timeframe on a chart. It never enters a score |
| Seed origin | The first bar of the continuity segment from which a recursive value was seeded |
| State origin | The first bar from which a stateful detector started: swing discovery, structure context, crossing sign and setup lifecycle |
| Lineage | The chain of outputs computed from one unbroken input history. A correction or a backfill starts a new lineage and never rewrites the old one |

## Output additions and known limitations

- Indicators and crossings add the remembered-sign state and the seed origin. Recursive values depend on the seed origin, averages and ADX lag, and no crossing is emitted until the spread has been on both sides.
- Trend adds the basis of F, the flags STRONG_CAPPED_NO_STRUCTURE and CLASS_AGAINST_STRUCTURE and the ADX qualifier. The score is a heuristic and not a probability. Weights and thresholds are unvalidated. A monthly class needs 50 completed months of continuous history for EMA50.
- After a gap every output is blank until its own warm-up completes in the new segment. One missing daily session also removes the week and the month that contain it.
