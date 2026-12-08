# Fibonacci levels and persistent setups

V1 proposal · contract M2 · owner selections of 2026-12-07 applied · pre-P02 design verified in the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md) · [Documentation index](INDEX.md)

Defines exact price geometry and proposed selection rules. Only eligible [swings](SWING_DETECTION_METHODOLOGY.md) enter automated confirmed setups. Changes from M1 and the owner's selections are recorded in the [method decision package](PHASE_2_METHOD_DECISIONS.md).

## Geometry

Inputs are ordered extremes A then B, optional C, from one series, timeframe, detector and lineage. Reject nonfinite, nonpositive, equal-price AB, equal/reversed times, mismatched type/direction or unavailable anchors. UP = low A to high B. DOWN = high A to low B. Ratio r is a decimal string, unique within kind.

| Kind | Formula | Ratios |
|---|---|---|
| Retracement, `FROM_B_TOWARD_A` | B + r(A−B). UP = H−r(H−L). DOWN = L+r(H−L). | 0, .236, .382, .500, .618, .786, 1, optional .886 |
| Extension, `SIGNED_AB_FROM_C` | C + r(B−A) | .618, 1, 1.272, 1.414, 1.618, 2, 2.618 |

Require C later than B, opposite type, strictly between A and B. Without C return retracements alone. A candidate C can illustrate a provisional projection in preview only. Nonpositive spot projections are out of domain, flagged and excluded from targets. Support configured ratios in [0,1] for retracement and >0 for extension. Compute exact decimal products and sums with precision sized to operands, trap truncation. Display to instrument scale using half-even. Never round comparisons. Geometry does not predict whether a price will be reached.

### Hand fixtures

| A,B,C | R(0) | R(.382) | R(.618) | R(1) | X(1) | X(1.618) |
|---|---:|---:|---:|---:|---:|---:|
|100,150,120|150|130.90|119.10|100|170|200.90|
|150,100,130|100|119.10|130.90|150|80|49.10|

Assert monotonicity in each direction and identical labels in chart, API and report. C=100 or 155 in the first row fails. A manual numerical calculator may omit times for preview only. Saved user anchors require timestamped, validated same-series observations and explicit user identity. Flag unconfirmed overrides, never feed automated signals.

Fixture A4 uses two-decimal quotes with A = 1810.37 (low), B = 2075.11 (high) and C = 1984.52. All values are exact decimals.

| Ratio | Retracement | Ratio | Extension |
|---|---:|---|---:|
| 0.236 | 2012.63136 | 0.618 | 2148.12932 |
| 0.382 | 1973.97932 | 1 | 2249.26 |
| 0.5 | 1942.74 | 1.272 | 2321.26928 |
| 0.618 | 1911.50068 | 1.414 | 2358.86236 |
| 0.786 | 1867.02436 | 1.618 | 2412.86932 |
| 0.886 | 1840.55036 | 2 | 2514 |
| | | 2.618 | 2677.60932 |

Binary floating point gives 2321.2692800000004 for the 1.272 extension and must fail this fixture.

## Anchor policy

`select(confirmed_legs, horizon, cutoff, config, incumbent)` returns anchor IDs, rank, reason, excluded candidates and invalidation boundary. Proposed lookback in bars by short/medium/long horizon (default medium) is 20/60/200 daily, 13/26/52 weekly and 6/12/36 monthly. Use available contiguous history up to the cap.

A leg is two adjacent confirmed ZigZag swings A then B in one continuity segment. Its size is abs(B−A) and its normalized amplitude is its size divided by ATR14 at B's extreme bar. Its exhaustion boundary is B + q(B−A), signed, where q is the largest enabled extension ratio, 2.618 by default. Beyond that price every level the setup can show is behind the market, because C lies strictly between A and B. A leg is eligible at a cutoff when all five conditions hold:

1. E1. A and B are confirmed at or before the cutoff, lie in the same continuity segment and the leg is not flagged INVERTED.
2. E2. Both extreme bars lie inside the lookback window, the last W completed bars.
3. E3. ATR14 at B is positive and the size is at least 2×ATR14 at B.
4. E4. Not breached: no completed close after B's extreme bar is at or through A (UP ≤ A, DOWN ≥ A).
5. E5. Not exhausted: no completed close after B's extreme bar is at or beyond the exhaustion boundary (UP ≥ boundary, DOWN ≤ boundary).

Otherwise no eligible pair. E4 and E5 depend only on prices, so a breached or exhausted leg is never selected again. For automatic discovery rank greatest normalized amplitude, then newest B, newest A, stable anchor key ascending. C is the immediate next accepted point if valid. A blocked C does not remove AB.

Use one active automated slot per lineage, timeframe, horizon and strategy. Store setup ID, direction, orientation, anchor IDs, levels (kind/ratio/value/unit/eligibility), rationale, versions, creation/confirmation knowledge times, predecessor ID, invalidation reason and append-only transitions. An empty slot reports NO_ACTIVE_SETUP with reason NO_CONFIRMED_LEG, NO_ELIGIBLE_PAIR or CONTINUITY_GAP, the ID and end reason of the last setup, and every excluded candidate with its reason: OUTSIDE_WINDOW, AMPLITUDE_BELOW_MINIMUM, ATR_UNAVAILABLE, ORIGIN_BREACHED, LEG_EXHAUSTED or INVERTED_LEG. Manual slots are separate per owner and selection. A user can compare multiple slots.

## Setup lifecycle

```mermaid
stateDiagram-v2
    [*] --> CANDIDATE
    CANDIDATE --> ACTIVE: eligible and selected
    CANDIDATE --> INVALIDATED: anchor fails
    ACTIVE --> INVALIDATED: origin breached or continuity gap
    ACTIVE --> COMPLETED: leg exhausted
    ACTIVE --> SUPERSEDED: successor activated
    SUPERSEDED --> ARCHIVED
    INVALIDATED --> ARCHIVED
    COMPLETED --> ARCHIVED
```

COMPLETED is a sixth state that refines PLAN §10.4. The owner selected it on 2026-12-07 as decision O2 of the decision package. The [D07 decision record](DECISIONS.md#d07-owner-selections-for-m2) records that selection.

At each new completed timeframe close apply these steps in order.

1. Evaluate old targets first.
2. Origin breach. A close at or through A makes the incumbent INVALIDATED with reason ORIGIN_BREACHED, even without a successor. A wick alone does not.
3. Exhaustion. Otherwise a close at or beyond the exhaustion boundary makes the incumbent COMPLETED with reason LEG_EXHAUSTED. A large DOWN leg whose boundary is not positive cannot be exhausted and ends only by step 2 or step 6.
4. Triggers. Continue only when on this bar a swing was confirmed, a BOS, CHoCH or range breakout was confirmed, step 2 or 3 fired, or the user asked for an alternative. Otherwise retain ID and levels. A new price alone never replaces a setup.
5. Promotion. If the incumbent has no C and the swing immediately after B is confirmed, of the opposite type and strictly between A and B, create an immutable successor with the same AB and that C, and stop. Evaluate the incumbent AB independently of the discovery window.
6. Replacement. A leg L replaces the incumbent I only if L is eligible, B of L is newer than B of I and one predicate holds. P2 larger leg: the normalized amplitude of L is strictly greater than that of I. P3 confirmed turn: the swing shape is opposite to the direction of I and L has the direction of the swing shape. Take the top-ranked qualifying leg. I becomes SUPERSEDED. An incumbent survives window aging.
7. Empty slot. With no incumbent after steps 2 to 6 select the top-ranked eligible leg, with its C when valid. Otherwise the slot reports NO_ACTIVE_SETUP.
8. Do not reactivate terminal setup IDs. A leg that is still eligible may return under a new setup ID. A continuity gap makes the incumbent INVALIDATED with reason CONTINUITY_GAP on the first bar after the gap, and the slot waits for an eligible leg of the new segment. Gaps never erase prior events. Archiving is a visibility flag over terminal state.

The swing shape is UP when the latest confirmed high is above the previous confirmed high and the latest confirmed low is above the previous confirmed low. It is DOWN when both are below, MIXED otherwise and UNKNOWN with fewer than two highs or two lows. The [structure](MARKET_STRUCTURE_METHODOLOGY.md) equality tolerance applies.

A successor points back to its predecessor. Supersession alone never cancels an issued scenario or moves a target. Example UP 100→150, next close 142 leaves AB unchanged. Later confirmation of C=120 creates a successor with X(1)=170. A subsequent close 100 invalidates it. A close at or beyond 150 + 2.618×50 = 280.9 completes it instead, and 280.89 does not. Assert exactly one active slot after concurrent retries and retrieval of both original versions as of their own dates. Test lookbacks, amplitude and replacement policy out of sample.

Lifecycle fixture F-002 uses the daily timeframe, window 60 and q = 2.618. Swings and ATR14 at each extreme bar are inputs of the selection function.

| Swing | Type | Price | Extreme bar | Confirmed at bar | ATR14 at extreme bar |
|---|---|---:|---:|---:|---:|
| S1 | LOW | 100 | 10 | 12 | 5 |
| S2 | HIGH | 150 | 20 | 22 | 5 |
| S3 | LOW | 120 | 26 | 29 | 5 |
| S4 | HIGH | 140 | 33 | 35 | 5 |
| S5 | LOW | 110 | 40 | 42 | 5 |

Closes from bar 21 to bar 46: 146, 139, 142, 136, 129, 123, 126, 128, 131, 134, 137, 138, 137, 133, 129, 126, 123, 121, 118, 112, 116, 121, 124, 131, 138, 141.

| Bar | Close | Evaluation | Result |
|---:|---:|---|---|
| 22 | 139 | S2 confirmed, no incumbent. Leg S1→S2 is UP with size 50 ≥ 2×5, amplitude 10, no close ≤ 100 and boundary 280.9 not reached | F1 ACTIVE: UP, A = 100, B = 150 |
| 23 | 142 | No trigger | F1 unchanged |
| 29 | 131 | S3 confirmed. Steps 2 and 3 pass. S3 follows B, is a low and lies strictly between 100 and 150 | F2 ACTIVE with C = 120 and X(1) = 170. F1 SUPERSEDED |
| 35 | 129 | S4 confirmed. Highs 150 then 140 are lower and lows 100 then 120 are higher, so the shape is MIXED. Amplitudes 6 and 4 are not above 10 | F2 retained |
| 42 | 121 | S5 confirmed. Highs lower and lows 120 then 110 lower, so the shape is DOWN. DOWN legs S2→S3 and S4→S5 both have amplitude 6 and the newest B wins | F3 ACTIVE: DOWN, A = 140, B = 110, boundary 31.46. F2 SUPERSEDED by P3 |
| 46 | 141 | 141 ≥ 140. S1→S2 is eligible with amplitude 10, S2→S3 with 6, S3→S4 was breached at bars 39 to 41 and S4→S5 is breached | F3 INVALIDATED, ORIGIN_BREACHED. F4 ACTIVE under a new ID: UP, A = 100, B = 150, C = 120 |

The mirrored fixture reflects every price through bar 46 to 250 − p. Its first leg is DOWN 150→100 with boundary 100 − 130.9 = −30.9. After bar 46 the mirror uses a positive tail close such as 0.01, which keeps the setup ACTIVE because a positive price cannot reach that boundary. The exhaustion test at 280.89 and 280.9 belongs to the UP fixture only. Every close of both fixtures is positive.

Larger-leg variant for TC-019d. Branch from F2 at bar 29 and replace S4 by a HIGH of price H at extreme bar 33, confirmed at bar 35, with ATR14 = 5. Closes at bars 30 to 35 are 140, 150, 160, H − 1, H − 5 and H − 11. With H = 190 the leg 120→190 has amplitude 70 / 5 = 14 > 10 and replaces the incumbent under P2. With H = 170 the amplitude is exactly 10 and the incumbent stays. The swing shape is UP in both runs, so P3 does not apply.

Known limitations: setups are sparse on weekly and monthly windows, an incumbent can outlive its window, and a large DOWN leg cannot be exhausted. On seeded synthetic walks with the daily medium window the slot was empty on 3–6% of bars with a median age of 27–33 bars since B in the author's simulation, and on 2.61–4.93% with a median age of 29–35 and a 90th percentile of 77–117 in the [independent C7 review](reviews/V1_PRE_P02_C7_M2_REVIEW.md). The owner approved the daily pass marks on 2026-12-08: empty on at most 10% of bars, median age at most 60 bars and 90th percentile at most 180 bars. Weekly and monthly figures are reported without a pass mark.
