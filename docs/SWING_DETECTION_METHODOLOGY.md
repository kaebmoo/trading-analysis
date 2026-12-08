# Swing detection and confirmation

V1 proposal · contract M2 · owner selections of 2026-12-07 applied · pre-P02 design verified in the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md) · [Documentation index](INDEX.md)

Proposed causal detectors for [structure](MARKET_STRUCTURE_METHODOLOGY.md) and [anchors](FIBONACCI_METHODOLOGY.md). Apply the shared M2 numerical and gap rules. Changes from M1 are recorded in the [method decision package](PHASE_2_METHOD_DECISIONS.md).

## Output and timing

Emit swing ID, instrument/series, timeframe, HIGH or LOW, extreme bar ID/end/price, confirmation bar ID/end and confirmation_timestamp (knowledge time), method, parameters, algorithm version, status and reason. Use max availability of the evidence prefix as earliest confirmation. Never expose confirmation at the extreme time. Render both markers. Append CANDIDATE, CONFIRMED or INVALIDATED facts. On movement invalidate the previous candidate and assign a new ID. Confirmation freezes the ID, price and timestamps. Data corrections fork a lineage. No following candle retracts a confirmed point. At a continuity gap the pending candidate becomes INVALIDATED with reason CONTINUITY_GAP, confirmed swings stay, discovery restarts without a direction in the new segment and no leg spans the gap. A leg is two adjacent confirmed ZigZag swings. A leg whose second swing lies on the wrong side of its first carries the flag INVERTED.

## Fixed pivot

Defaults left=5, right=5. High at i requires H[i] strictly greater than every other high in [i−left,i+right]. Low is strictly smaller than every other low. The left comparison opens a candidate. Any violation including equality invalidates it. Confirm only after bar i+right is available. If both qualify on the same bar, invalidate both as unordered. Use integer left/right ≥1. No left history → no candidate. Window latency and missed plateaus are intentional.

Keep confirmed raw pivots including consecutive same-type points. Fixed pivots are chart markers returned with detection method FIXED_PIVOT. No alternating leg sequence is derived from them. Fibonacci anchors, structure labels, break levels and divergences take ZigZag swings only, and a configuration that names fixed pivots as their source is rejected with a typed configuration error. Pivot-based legs need a superseding-pivot rule under a new method version. With left=right=1 and highs 8,10,9, lows 5,6,7 confirm high 10 only on bar 3. Change the last high to 10 → none. Highs 8,10,9 and lows 5,3,6 imply no ordered pair. Highs 100,110,107,109,120,112 with lows 95,104,105,106,111,107 confirm pivot highs 110 at bar 2 and 120 at bar 5 with no pivot low between them. Both are published and no leg is formed.

## Close-confirmed ZigZag

Default ATR14, multiplier k=2, minimum extreme spacing m=1. Alternative p=3% reversal. Require k>0, 0<p<1 as a fraction and m≥1. Threshold d at candidate i = k × ATR[i] or p × extreme price. Freeze at i, recompute only on a strictly more extreme replacement. ATR absent or zero → cannot seed or replace with an eligible ATR candidate. If an unusable threshold coincides with a new extreme, invalidate the candidate and restart discovery at the next eligible bar.

1. Initialize without a direction. From the first threshold-eligible bar maintain a running low and high with their own thresholds. Earliest wins ties. A low confirms on a **later** bar t with C[t] ≥ low+d. A high confirms with C[t] ≤ high−d. Update extremes before checking. If both qualify, discard both and restart on the next bar. If one qualifies discard the other and seek the opposite type.
2. When a swing with extreme bar i is confirmed on bar t, search the opposite type over bars i+1 to t, which are already known. A bar j is an acceptable candidate only if j−i ≥ m and its threshold is usable. Take the most extreme acceptable bar: least L seeking LOW, greatest H seeking HIGH, earliest on ties. Freeze its threshold at that bar. With no acceptable bar the candidate stays empty until the first acceptable bar arrives. Never confirm twice on one bar.
3. On each later bar u, an acceptable bar that is strictly more extreme than the candidate, or that meets an empty candidate, becomes the candidate with its own frozen threshold and suppresses reversal on that same bar. Otherwise apply the close test of step 1 to the candidate. After a confirmation continue with step 2. A wick alone never confirms. End of sample leaves the candidate pending.
4. No price condition against the last confirmed swing applies. With m ≥ 2 a confirmed HIGH can lie at or below the previous LOW, or a LOW at or above the previous HIGH. Keep such a swing, flag its leg INVERTED and never use the leg as a Fibonacci anchor. With m ≥ 2 a swing is the most extreme bar among those that satisfy the spacing, which need not be the true extreme of the move. With m = 1 the confirmation bar is always acceptable and lies on the correct side, so no leg inverts.

This is a heuristic variant. Close confirmation delays turns. With m ≥ 2 the spacing can exclude the true extreme of a move. On seeded synthetic walks in ATR mode with m = 1 the median confirmation lag was 3 daily bars and the longest 27 in the author's simulation, and 3 and 29 in the [independent C7 review](reviews/V1_PRE_P02_C7_M2_REVIEW.md). No guarantee of matching a chart vendor's ZigZag.

## Acceptance vectors

- Seeking HIGH, established candidate 110, ATR=2 → d=4. Next H=112, C=106, ATR=3 replaces it without confirmation. Following H=111,C=106 confirms 112 with threshold 6. Appending H=120 cannot alter the confirmation.
- Seeking LOW at 100, p=.03. Later L=100,C=102.99 keeps the earlier low. Next L=101,C=103 confirms it. With m=3 and confirmation at i+2, no bar before i+3 can be the opposite candidate.
- Run all detectors on every prefix, including tied extrema, gaps, outside bars and zero ATR. Full-history as-of results must match each prefix before, at and after confirmation.

Vectors B1 and B2 use percent mode with p = .03, so d = .03 × candidate price. Results are written as type price @ extreme bar (confirmation bar).

| B1 bar | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| High | 100.5 | 104 | 110 | 109 | 108.5 | 107 | 109 |
| Low | 100 | 100.4 | 105 | 107.5 | 100 | 104 | 104.5 |
| Close | 100.2 | 103.6 | 109 | 108 | 107 | 105 | 108.5 |

B1 with m = 1 or 2 gives LOW 100 @1 (2), HIGH 110 @3 (6) and LOW 100 @5 (7). Bar 2 confirms the first low because 103.6 ≥ 100 + 3. Bar 6 confirms the high because 105 ≤ 110 − 3.3 = 106.7, and the search for the low then covers bars 4 to 6 and takes 100 at bar 5. Bar 7 confirms it because 108.5 ≥ 100 + 3. The pending candidate is HIGH 109 at bar 7 with d = 3.27.

| B2 bar | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| High | 100.5 | 104 | 99 | 92 | 88 | 84 | 90 | 101 | 108 | 112 | 113 | 108 |
| Low | 100 | 100.4 | 90 | 85 | 80 | 79 | 83 | 89 | 100 | 107 | 109 | 103 |
| Close | 100.2 | 103.6 | 91 | 86 | 81 | 83 | 89 | 100 | 107 | 111 | 110 | 104 |

B2 with m = 1 gives LOW 100 @1 (2), HIGH 104 @2 (3), LOW 79 @6 (7) and HIGH 113 @11 (12), with pending candidate LOW 103 at bar 12 and d = 3.09. The tests are 103.6 ≥ 103, 91 ≤ 104 − 3.12 = 100.88, 89 ≥ 79 + 2.37 = 81.37 and 104 ≤ 113 − 3.39 = 109.61. B2 with m = 2 gives LOW 100 @1 (2), HIGH 99 @3 (4) with its leg flagged INVERTED, LOW 79 @6 (7) and HIGH 113 @11 (12), because bar 2 is only one bar after the low. The high 99 is the highest high among the spacing-eligible bars. The true extreme 104 at bar 2 is excluded by the spacing. Every prefix of B1 and B2 must return the confirmed swings of the full run filtered by confirmation bar.
