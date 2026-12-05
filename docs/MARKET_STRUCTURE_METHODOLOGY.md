# Structure, zones and conditional scenarios

V1 proposal · pending independent review · [Documentation index](INDEX.md)

Proposed heuristics over M1 completed bars and [confirmed legs](SWING_DETECTION_METHODOLOGY.md). The outcome ledger below is shared by continuous analysis and [backtests](BACKTESTING_METHODOLOGY.md).

## Structure

Compare consecutive accepted highs for HH (>), LH (<), EQH (=) and lows for HL (>), LL (<), EQL (=). Allow configurable equality tolerance in quote units, default zero. Label differences inside ±tolerance equal. Latest HH+HL gives UP, LH+LL DOWN, otherwise RANGE. Fewer than two highs or two lows gives UNKNOWN. A confirmed break against trend sets TRANSITION until a fresh high and low confirmed after the break allow reclassification. A CHoCH alone cannot certify reversal.

Freeze last confirmed high/low and prior regime for each break attempt. Use levels known by the bar open. In a first bulk import, historical shape labels can be computed at receipt. Prior strict break events require evidence of earlier availability. Only labeled reconstruction can assign modeled past times. A wick strictly beyond the level is PENETRATION. A close strictly beyond the raw level gives CLOSE_BREAK. Confirm on k consecutive closes strictly beyond level ± b×ATR14 (up/down), default k=2, b=0. Optional b>0 freezes positive ATR known before attempt. Equality or failure of buffered predicate resets the count. Start at the first raw close break, cancel if the raw close returns inside/on the boundary. An in-progress attempt keeps its reference even if a new swing confirms. Use the latest eligible reference when idle. Suppress inverted bounds.

At confirmation emit BOS in prior trend direction, CHoCH against it, RANGE_BREAKOUT from RANGE. UNKNOWN/TRANSITION emit unclassified breaks only. Deduplicate by level ID and direction, retire confirmed level. Return inside/on original raw boundary within f=3 subsequent bars → append FAILED_BREAKOUT, linked to confirmation. Keep original event. Count unconfirmed rejections separately. Evaluate breaks on previously known levels before folding new swing labels into the next regime. Record event index, level ID, thresholds, consecutive count, prior/resulting regime, availability and reasons.

Synthetic checks — highs 110,115 and lows 95,100 → UP. H=116,C=114 only penetrates. Closes 116,117 confirm upward BOS at second close. Next 115 flags failure. From UP, closes 99,98 below 100 confirm CHoCH. From RANGE the same pair is a downward range breakout. b=.5, ATR=4, upper=115 requires C>117. Confirmation delays detection and can miss fast reversals.

## Support, resistance and confluence

At cutoff collect accepted swing prices in horizon, eligible active retracements/extensions, available current MAs, previous completed week/month/year extrema and historical reaction prices. Prior periods are strictly before the containing period and require complete daily coverage. Historical reaction seed = high or low of an isolated strict 2-left/2-right pivot whose close two bars later is at least one pivot ATR away inward. Require known confirmation. Defaults use the selected horizon window. Treat price turns, prior extrema and reaction seeds as one family, Fibonacci as a second and all MAs as a third.

1. Require positive current ATR14. Sort prices ascending then evidence key. Greedily append only while cluster max−min ≤ τ = 0.5×ATR. No transitive chaining. Keep singleton levels. Bounds are min/max, center their midpoint.
2. Price above upper → SUPPORT, below lower → RESISTANCE, otherwise IN_ZONE. Signed distance = center−C, also report percent of C. Deduplicate by source reference. Strength = number of distinct families after collapsing evidence with identical origin (e.g. ratio 0 and the B swing count once as a turn). Confluence requires ≥2 families. The count does not assert statistical independence.
3. Count prior disjoint visits within the lookback: a contiguous sequence of bars intersecting the zone counts once if the first subsequent disjoint bar closes ≥τ outside either edge by cutoff. This descriptive retrospective count never changes historic events. Emit bounds, center, role, member IDs, methods, timeframes, distances, count and strength. Rebuild per snapshot. Alert only on crossing a previously frozen outer boundary by close. Optional cross-timeframe overlay uses the base ATR and eligible completed periods, never feeds back into individual scores.

At ATR=4, prices 100 (MA),101 (MA),102 (Fib interior),103 (turn) give [100,102] and [103,103]. At C=104 first zone is support, distance −3 and strength 2. Touching 102 is IN_ZONE. Change τ and rerun sensitivity. Without ATR or evidence return empty zones with reason.

## Scenario issuance

Produce three conditional cards per timeframe and horizon. Freeze nearest strict SUPPORT and RESISTANCE by inner-edge distance (ties by stable key). Let S be support's **lower** edge and R resistance's **upper** edge. Require S<C<R. Missing bounds, unknown structure or missing eligible targets → show the affected card UNAVAILABLE with reason and no evaluable forecast. Freeze the following daily evaluation predicates even for weekly/monthly theses. All use the same source's completed daily bars.

| Card | Activation and confirmation | Invalidation from activation | Ordered targets |
|---|---|---|---|
| Bullish continuation | Close > R, then a second consecutive close > R | Low ≤ S | Eligible prices > R, ascending |
| Bearish continuation | Close < S, then a second consecutive close < S | High ≥ R | Eligible prices < S, descending |
| Sideways consolidation | Two consecutive closes strictly inside (S,R), first activates | Low ≤ S or High ≥ R | One midpoint (S+R)/2, direction from confirmation close toward midpoint |

Directional targets are deduplicated active Fib levels and zone outer edges from the issue snapshot, nearest three by default. Sideways uses an explicit range midpoint projection with both zone references. At confirmation skip directional levels already at or behind close, and suppress an equal midpoint. Preserve skipped levels as ineligible. If none remain record NO_ELIGIBLE_TARGET. Success means a first eligible target touch before invalidation within the horizon. Sideways measures reversion to midpoint, not general range occupancy.

Store scenario ID, snapshot/time, timeframe, horizon, structure, bounds, typed predicates, target order/derivation, evidence for and against (signs of S/A/M/F trend components, higher timeframe agreement, data warnings), confidence text and expiry. For directional cards count signed alignment, for sideways count neutral components. All four aligned → “aligned”, otherwise “mixed”, missing components → “limited”. No numerical likelihood. Cards can be conditional even against the prevailing trend. Freeze confirmation count (integer ≥2, default 2), target cap and horizon per configuration.

## Daily event order

- Only consider bars starting at or after the decision became available and ending strictly later. A signal generated mid-session waits for the next full session. Evaluate for H=20 eligible scheduled daily sessions from issue (5/10/20/60 supported). No clock reset at activation. A missing expected bar censors unresolved outcomes. Do not treat truncated samples as expired.
- WAITING → ACTIVATED at first qualifying close. From the **next** bar check invalidation first, then confirmation streak. A broken streak without invalidation resets to WAITING. Invalidation is terminal. After confirmation keep evaluating invalidation through H, even if all targets have already hit. Close predicates are observed per completed session. In a delayed batch, replay the condition history of an already issued card but never assign pre-publication arming times. If confirmation occurs at expiry, log unarmed expiry. Otherwise on confirmation arm eligible PENDING targets at availability of the confirming decision. Never score a touch on the activation or confirmation bar. Do not apply intrabar invalidation retrospectively to the activation bar.
- For each armed target independently, upward reach is High ≥ T, downward Low ≤ T. Include jumps over T with a gap flag, without claiming a fill. Corresponding Close ≥ T or ≤ T also yields CLOSE_CONFIRMED. Append TOUCHED once, then close confirmation on the same or a later bar. First touch fixes the primary outcome.
- If first reach and invalidation occur in one bar, mark AMBIGUOUS, regardless of close. No first reach and invalidation → INVALIDATED. A prior unambiguous touch remains a hit if invalidated later. Close confirmation is tracked separately and suppressed on an invalidating bar. Stop tracking remaining targets on invalidation. Record ambiguity for affected targets individually.
- After processing the Hth bar expire unresolved targets and waiting/active cards. No bar after H counts. Preserve prior hits. Scenario primary result follows the first eligible ordered target. Keep invalidation and expiry events separate from primary success. Fully unactivated cards are reported separately. When all inputs arrive before the next open, end and availability can coincide with that open. If an outcome bar overlaps arming, exclude it and flag the lost interval for censoring. Store events with decision time, evidence revision and outcome basis. Stable issue IDs survive setup replacement.

Synthetic test — S=90,R=110, bullish target 120. Closes 111,112 with lows above 90 arm it. Next H=121,L=95,C=119 touches, later C=120 confirms if still valid. Replace 95 with 90 → AMBIGUOUS. H=118,L=90 → INVALIDATED. Sideways confirmed at 96 seeks 100 upward, H=101,L=93 hits. Mirror all directional tests. Daily OHLC cannot establish path, fills or economic value.
