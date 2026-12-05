# Fibonacci levels and persistent setups

V1 proposal · pending independent review · [Documentation index](INDEX.md)

Defines exact price geometry and proposed selection rules. Only eligible [swings](SWING_DETECTION_METHODOLOGY.md) enter automated confirmed setups.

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

## Anchor policy

`select(confirmed_legs, horizon, cutoff, config, incumbent)` returns anchor IDs, rank, reason, excluded candidates and invalidation boundary. Proposed lookback in bars by short/medium/long horizon (default medium) is 20/60/200 daily, 13/26/52 weekly and 6/12/36 monthly. Use available contiguous history up to the cap. Require adjacent accepted alternating A,B in window, |B−A| ≥ 2×positive ATR14 at B, both confirmed and no completed close through A since B (UP ≤ A, DOWN ≥ A). Otherwise no eligible pair. Filter against known invalidations. For automatic discovery rank greatest |B−A|/ATR[B], then newest B, newest A, stable anchor key ascending. C is the immediate next accepted point if valid. A blocked C does not remove AB.

Use one active automated slot per lineage, timeframe, horizon and strategy. Store setup ID, direction, orientation, anchor IDs, levels (kind/ratio/value/unit/eligibility), rationale, versions, creation/confirmation knowledge times, predecessor ID, invalidation reason and append-only transitions. Manual slots are separate per owner and selection. A user can compare multiple slots.

## Setup lifecycle

```mermaid
stateDiagram-v2
    [*] --> CANDIDATE
    CANDIDATE --> ACTIVE: eligible and selected
    CANDIDATE --> INVALIDATED: anchor fails
    ACTIVE --> INVALIDATED: origin breached
    ACTIVE --> SUPERSEDED: successor activated
    SUPERSEDED --> ARCHIVED
    INVALIDATED --> ARCHIVED
```

At each new completed timeframe close evaluate old targets first. Apply origin invalidation before replacement. A close at or through A invalidates even without a successor. A wick alone does not. On confirmed swing, BOS/CHoCH, completed structure sequence or explicit alternative request, rerun selection. An incumbent survives window aging. First promote a newly valid C for its AB (evaluate incumbent AB independently of the discovery window) by an immutable successor. Otherwise replace only with a newer B and strictly higher normalized amplitude, or a newer B aligned to a newly confirmed opposite structure on that step. Rank qualifying successors as above. Do not reactivate terminal setup IDs. With no incumbent choose the best qualified pair. No relevant event or unchanged anchors → retain ID and levels. Invalidation may leave the slot empty. Gaps suspend use, require a fresh continuity segment and never erase prior events. Archiving is a visibility flag over terminal state.

A successor points back to its predecessor. Supersession alone never cancels an issued scenario or moves a target. Example UP 100→150, next close 142 leaves AB unchanged. Later confirmation of C=120 creates a successor with X(1)=170. A subsequent close 100 invalidates it. Assert exactly one active slot after concurrent retries and retrieval of both original versions as of their own dates. Test lookbacks, amplitude and replacement policy out of sample.
