# Swing detection and confirmation

V1 proposal · pending independent review · [Documentation index](INDEX.md)

Proposed causal detectors for [structure](MARKET_STRUCTURE_METHODOLOGY.md) and [anchors](FIBONACCI_METHODOLOGY.md). Apply the shared M1 numerical and gap rules.

## Output and timing

Emit swing ID, instrument/series, timeframe, HIGH or LOW, extreme bar ID/end/price, confirmation bar ID/end and confirmation_timestamp (knowledge time), method, parameters, algorithm version, status and reason. Use max availability of the evidence prefix as earliest confirmation. Never expose confirmation at the extreme time. Render both markers. Append CANDIDATE, CONFIRMED or INVALIDATED facts. On movement invalidate the previous candidate and assign a new ID. Confirmation freezes the ID, price and timestamps. Data corrections fork a lineage. No following candle retracts a confirmed point.

## Fixed pivot

Defaults left=5, right=5. High at i requires H[i] strictly greater than every other high in [i−left,i+right]. Low is strictly smaller than every other low. The left comparison opens a candidate. Any violation including equality invalidates it. Confirm only after bar i+right is available. If both qualify on the same bar, invalidate both as unordered. Use integer left/right ≥1. No left history → no candidate. Window latency and missed plateaus are intentional.

Keep confirmed raw pivots including consecutive same-type points. For alternating-leg analysis consume in extreme order, accept first point, then only opposite types separated from last accepted extreme by at least m bars with the correct price direction. Record skipped IDs and reasons. Never replace the accepted point retrospectively. With left=right=1 and highs 8,10,9, lows 5,6,7 confirm high 10 only on bar 3. Change the last high to 10 → none. Highs 8,10,9 and lows 5,3,6 imply no ordered pair.

## Close-confirmed ZigZag

Default ATR14, multiplier k=2, minimum extreme spacing m=2. Alternative p=3% reversal. Require k>0, 0<p<1 as a fraction and m≥1. Threshold d at candidate i = k × ATR[i] or p × extreme price. Freeze at i, recompute only on a strictly more extreme replacement. ATR absent or zero → cannot seed or replace with an eligible ATR candidate. If an unusable threshold coincides with a new extreme, invalidate the candidate and restart discovery at the next eligible bar.

1. Initialize without a direction. From the first threshold-eligible bar maintain a running low and high with their own thresholds. Earliest wins ties. A low confirms on a **later** bar t with C[t] ≥ low+d. A high confirms with C[t] ≤ high−d. Update extremes before checking. If both qualify, discard both and restart on the next bar. If one qualifies discard the other and seek the opposite type.
2. After confirmation at t of extreme i, start the next search on the first bar j ≥ max(t,i+m) with a valid threshold and price strictly beyond the last confirmed price in the intended direction. Include the confirmation bar when eligible because it follows the extreme bar. Do not recover skipped intervening extremes. Never confirm twice on one bar.
3. Seeking HIGH, track greatest H starting at j. A strictly higher H replaces the candidate and suppresses reversal on that same bar. Otherwise use the later close test above. Mirror with least L when seeking LOW. A wick alone never confirms. End of sample leaves the candidate pending.

This is a heuristic variant. Close confirmation, spacing and skipping intervening extremes can delay or omit turns. No guarantee of matching a chart vendor's ZigZag.

## Acceptance vectors

- Seeking HIGH, established candidate 110, ATR=2 → d=4. Next H=112, C=106, ATR=3 replaces it without confirmation. Following H=111,C=106 confirms 112 with threshold 6. Appending H=120 cannot alter the confirmation.
- Seeking LOW at 100, p=.03. Later L=100,C=102.99 keeps the earlier low. Next L=101,C=103 confirms it. With m=3 and confirmation at i+2, opposite search cannot start before i+3.
- Run all detectors on every prefix, including tied extrema, gaps, outside bars and zero ATR. Full-history as-of results must match each prefix before, at and after confirmation.
