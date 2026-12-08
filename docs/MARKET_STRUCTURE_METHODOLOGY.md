# Structure, zones and conditional scenarios

V1 proposal · contract M2 · owner selections of 2026-12-07 applied · pre-P02 design verified in the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md) · [Documentation index](INDEX.md)

Proposed heuristics over M2 completed bars and [confirmed legs](SWING_DETECTION_METHODOLOGY.md). Changes from M1 and the owner's selections are recorded in the [method decision package](PHASE_2_METHOD_DECISIONS.md). The outcome ledger below is shared by continuous analysis and [backtests](BACKTESTING_METHODOLOGY.md).

## Structure

Compare consecutive accepted highs for HH (>), LH (<), EQH (=) and lows for HL (>), LL (<), EQL (=). Allow configurable equality tolerance in quote units, default zero. Label differences inside ±tolerance equal. Latest HH+HL gives UP, LH+LL DOWN, otherwise RANGE. Fewer than two highs or two lows gives UNKNOWN. A confirmed break against trend sets TRANSITION until a fresh high and low confirmed after the break allow reclassification. A CHoCH alone cannot certify reversal. A continuity gap resets the context to UNKNOWN and cancels a break attempt in progress with reason CONTINUITY_GAP. No level from before the gap is used after it.

Freeze last confirmed high/low and prior regime for each break attempt. Use levels known by the bar open. In a first bulk import, historical shape labels can be computed at receipt. Prior strict break events require evidence of earlier availability. Only labeled reconstruction can assign modeled past times. A wick strictly beyond the level is PENETRATION. A close strictly beyond the raw level gives CLOSE_BREAK. Confirm on k consecutive closes strictly beyond level ± b×ATR14 (up/down), default k=2, b=0. Optional b>0 freezes positive ATR known before attempt. Equality or failure of buffered predicate resets the count. Start at the first raw close break, cancel if the raw close returns inside/on the boundary. An in-progress attempt keeps its reference even if a new swing confirms. Use the latest eligible reference when idle. Suppress inverted bounds.

At confirmation emit BOS in prior trend direction, CHoCH against it, RANGE_BREAKOUT from RANGE. UNKNOWN/TRANSITION emit unclassified breaks only. Deduplicate by level ID and direction, retire confirmed level. Return inside/on original raw boundary within f=3 subsequent bars → append FAILED_BREAKOUT, linked to confirmation. Keep original event. Count unconfirmed rejections separately. Evaluate breaks on previously known levels before folding new swing labels into the next regime. Record event index, level ID, thresholds, consecutive count, prior/resulting regime, availability and reasons.

Synthetic checks — highs 110,115 and lows 95,100 → UP. H=116,C=114 only penetrates. Closes 116,117 confirm upward BOS at second close. Next 115 flags failure. From UP, closes 99,98 below 100 confirm CHoCH. From RANGE the same pair is a downward range breakout. b=.5, ATR=4, upper=115 requires C>117. Confirmation delays detection and can miss fast reversals.

## Support, resistance and confluence

At cutoff collect accepted swing prices in horizon, eligible active retracements/extensions, available current MAs, previous completed week/month/year extrema and historical reaction prices. Prior periods are strictly before the containing period and require complete daily coverage. Historical reaction seeds follow the reaction-seed steps below. Defaults use the selected horizon window. Treat price turns, prior extrema and reaction seeds as one family, Fibonacci as a second and all MAs as a third.

1. Require positive current ATR14. Sort prices ascending then evidence key. Greedily append only while cluster max−min ≤ τ = 0.5×ATR. No transitive chaining. Keep singleton levels. Bounds are min/max, center their midpoint.
2. Price above upper → SUPPORT, below lower → RESISTANCE, otherwise IN_ZONE. Signed distance = center−C, also report percent of C. Deduplicate by source reference. Strength = number of distinct families after collapsing evidence with identical origin (e.g. ratio 0 and the B swing count once as a turn). Confluence requires ≥2 families. The count does not assert statistical independence.
3. Count prior visits within the lookback by the reaction-count steps below. This descriptive retrospective count never changes historic events. Emit bounds, center, role, member IDs, methods, timeframes, distances, count and strength. Rebuild per snapshot. Alert only on crossing a previously frozen outer boundary by close. Optional cross-timeframe overlay uses the base ATR and eligible completed periods, never feeds back into individual scores.

At ATR=4, prices 100 (MA),101 (MA),102 (Fib interior),103 (turn) give [100,102] and [103,103]. At C=104 first zone is support, distance −3 and strength 2. For the first zone, a bar with L = 102, H = 105 and C = 104 overlaps the zone and remains SUPPORT at the close. With the same range and C = 102 the role is IN_ZONE. Change τ and rerun sensitivity. Without ATR or evidence return empty zones with reason.

Reaction seed:

1. Bar i is a high candidate when H[i] is strictly greater than H[i−2], H[i−1], H[i+1] and H[i+2]. It is a low candidate when L[i] is strictly smaller than the four neighbouring lows.
2. A bar that is both a high and a low candidate is discarded for both.
3. The pivot ATR is ATR14 at bar i and must be positive.
4. A high is a seed when C[i+2] ≤ H[i] − ATR14[i]. A low is a seed when C[i+2] ≥ L[i] + ATR14[i].
5. The seed is known when bar i+2 is available and is never used at an earlier cutoff.
6. The seed price is H[i] or L[i] and belongs to the price-turn family.

Highs 100, 102, 108, 104, 103 at bars i−2 to i+2 with ATR14[i] = 4 put the threshold at 104. C[i+2] = 103.5 or 104 gives a seed at 108. C[i+2] = 104.5 gives none.

Reaction count:

1. Take the zone [lo, hi], its tolerance τ and the bars of the lookback up to the cutoff, in order.
2. A bar intersects the zone when L ≤ hi and H ≥ lo.
3. A visit is a maximal run of consecutive intersecting bars.
4. A visit counts when the first bar after the run exists at or before the cutoff and closes ≥ hi + τ or ≤ lo − τ.
5. The reaction count is the number of counted visits.

Zone [100,102] with τ = 2 and bars as (L, H, C): (104,106,105), (101,105,104), (99,103,100), (95,98,97), (97,99.5,99), (99,101,100.5), (102.5,105,103), (101.5,104,103.5). Bars 2 and 3 form visit 1, and bar 4 closes at 97 ≤ 98, so it counts. Bar 6 is visit 2, and bar 7 closes at 103, neither ≥ 104 nor ≤ 98, so it does not count. Bar 8 is visit 3 at the cutoff with no bar after it. The count is 1.

## Scenario issuance

Produce three conditional cards per timeframe and horizon. Freeze nearest strict SUPPORT and RESISTANCE by inner-edge distance (ties by stable key). Let S be support's **lower** edge and R resistance's **upper** edge. If exactly one bound is missing and ATR14 of the card's timeframe is positive at issue, project it as R = C + b×ATR14 or S = C − b×ATR14 with b = 2, frozen at issue with basis PROJECTED and method ATR_PROJECTION. A projected S must be positive. At most one bound of a card set is projected. If both bounds are missing or the projection cannot be computed, the cards are UNAVAILABLE with reason NO_TECHNICAL_BOUND. Require S<C<R. Unknown structure or missing eligible targets → show the affected card UNAVAILABLE with reason and no evaluable forecast. Freeze the following daily evaluation predicates even for weekly/monthly theses. All use the same source's completed daily bars.

| Card | Activation and confirmation | Invalidation from activation | Ordered targets |
|---|---|---|---|
| Bullish continuation | Close > R, then a second consecutive close > R | Low ≤ S | Eligible prices > R, ascending |
| Bearish continuation | Close < S, then a second consecutive close < S | High ≥ R | Eligible prices < S, descending |
| Sideways consolidation | Two consecutive closes strictly inside (S,R), first activates | Low ≤ S or High ≥ R | One midpoint (S+R)/2, direction from confirmation close toward midpoint |

Directional targets are deduplicated active Fib levels and zone outer edges from the issue snapshot, nearest three by default. Beyond a projected bound use eligible technical levels when they exist. If none exists add one projected target at the projected bound plus b×ATR14 in the card's direction, with basis PROJECTED. Sideways uses an explicit range midpoint projection with both zone references. Every bound and target carries its basis, TECHNICAL or PROJECTED.

At confirmation, when targets are armed, take the confirmation close and the daily ATR14 of the confirmation bar. For every ordered target record its distance in quote units, its distance in ATR14 units, the ATR14 value and the minimum in force. A directional level at or behind close is INELIGIBLE_BEHIND_CLOSE and an equal midpoint is suppressed. A target closer than the minimum distance, 0.5×ATR14 by default, is INELIGIBLE_BELOW_MIN_DISTANCE. A distance equal to the minimum is eligible. Missing or zero ATR14 makes every target INELIGIBLE_NO_ATR. The rule covers directional, midpoint and projected targets. Preserve ineligible targets with their reason and never score them. If none remain record NO_ELIGIBLE_TARGET. Success means a first eligible target touch before invalidation within the horizon. Sideways measures reversion to midpoint, not general range occupancy.

Store scenario ID, snapshot/time, timeframe, horizon, structure, bounds with their basis, typed predicates, target order, derivation, basis and distance fields, evidence for and against (signs of S/A/M/F trend components, higher timeframe agreement, data warnings), confidence text and expiry. For directional cards count signed alignment, for sideways count neutral components. All four aligned → “aligned”, otherwise “mixed”, missing components → “limited”. No numerical likelihood. The confidence text states when a bound is projected. Cards can be conditional even against the prevailing trend. Freeze confirmation count (integer ≥2, default 2), target cap and horizon per configuration.

## Daily event order

- Only consider bars starting at or after the decision became available and ending strictly later. A signal generated mid-session waits for the next full session. Evaluate for H eligible scheduled daily sessions from issue. The default H by origin timeframe is 20 for 1D, 60 for 1W and 60 for 1M, frozen per card (5/10/20/60 supported). No clock reset at activation. A missing expected bar censors unresolved outcomes. Do not treat truncated samples as expired.
- WAITING → ACTIVATED at first qualifying close. From the **next** bar check invalidation first, then confirmation streak. A broken streak without invalidation resets to WAITING. Invalidation is terminal. After confirmation keep evaluating invalidation through H, even if all targets have already hit. Close predicates are observed per completed session. In a delayed batch, replay the condition history of an already issued card but never assign pre-publication arming times. If confirmation occurs at expiry, log unarmed expiry. Otherwise on confirmation arm eligible PENDING targets at availability of the confirming decision. Never score a touch on the activation or confirmation bar. Do not apply intrabar invalidation retrospectively to the activation bar.
- For each armed target independently, upward reach is High ≥ T, downward Low ≤ T. Include jumps over T with a gap flag, without claiming a fill. Corresponding Close ≥ T or ≤ T also yields CLOSE_CONFIRMED. Append TOUCHED once, then close confirmation on the same or a later bar. First touch fixes the primary outcome.
- If first reach and invalidation occur in one bar, mark AMBIGUOUS, regardless of close. No first reach and invalidation → INVALIDATED. A prior unambiguous touch remains a hit if invalidated later. Close confirmation is tracked separately and suppressed on an invalidating bar. Stop tracking remaining targets on invalidation. Record ambiguity for affected targets individually.
- After processing the Hth bar expire unresolved targets and waiting/active cards. No bar after H counts. Preserve prior hits. Scenario primary result follows the first eligible ordered target. Keep invalidation and expiry events separate from primary success. Fully unactivated cards are reported separately. When all inputs arrive before the next open, end and availability can coincide with that open. If an outcome bar overlaps arming, exclude it and flag the lost interval for censoring. Store events with decision time, evidence revision and outcome basis. Stable issue IDs survive setup replacement.

Synthetic test — S=90,R=110, daily ATR14=4, bullish target 120. Closes 111,112 with lows above 90 arm it at a distance of 8 = 2 ATR. Next H=121,L=95,C=119 touches, later C=120 confirms if still valid. Replace 95 with 90 → AMBIGUOUS. H=118,L=90 → INVALIDATED. Sideways confirmed at 96 seeks 100 upward, H=101,L=93 hits. Mirror all directional tests. Daily OHLC cannot establish path, fills or economic value.

Minimum distance — the same card confirmed at close 112 with daily ATR14 = 4 has a minimum of 2. Target 111 is INELIGIBLE_BEHIND_CLOSE. Target 113 at 0.25 ATR is INELIGIBLE_BELOW_MIN_DISTANCE. Target 114 at exactly 0.5 ATR is eligible and first. Target 120 at 2 ATR is eligible.

Record close — daily card, issue close 2000.00 above every earlier high, daily ATR14 = 20.00, support zone [1950.00, 1960.00] and no zone above. S = 1950.00 and R is projected at 2000.00 + 2×20.00 = 2040.00. Bullish activates above 2040.00, invalidates at Low ≤ 1950.00 and, with no technical level above, takes the projected target 2080.00. Bearish activates below 1950.00, invalidates at High ≥ 2040.00 and targets the snapshot levels 1920.00 and 1880.00. Sideways needs two closes inside (1950.00, 2040.00) and targets the midpoint 1995.00. With a minimum of 10.00, bullish confirmed at 2052.00 is 1.4 ATR from its target, bearish confirmed at 1941.00 is 1.05 and 3.05 ATR from its targets, sideways confirmed at 2004.00 is 0.45 ATR from the midpoint and records NO_ELIGIBLE_TARGET, and sideways confirmed at 2012.00 is 0.85 ATR and eligible. A record low mirrors this with S = C − 2×ATR14. With both bounds missing the cards are UNAVAILABLE with reason NO_TECHNICAL_BOUND.

Known limitations: a projected bound or target is an ATR distance and not a technical level, and later evaluation reports projected and technical cards separately. Reaction counts are descriptive. Family strength is not statistical independence. On a history of about ten years a 60-session horizon leaves too few blocks for an interval, so weekly and monthly card outcomes are reported without one.
