# Independent pre-P02 review of the revised M2 acceptance criteria

8 December 2026 · Codex · working tree on `70be814`. **C7 OPEN.** The revised mirror, B2, owner dispositions and new P2 replacement example pass design review. Two acceptance details need correction before the register can be signed off. Phase 1 exit and authorization of a defined Phase 2 scope remain owner decisions.

## M2 arithmetic and coverage

Expanded the traceability ranges and checked exact set equality against unique matching TC/AC suffixes. Counts for parents 012 through 023 are 4, 7, 6, 7, 3, 6, 3, 5, 4, 4, 4 and 6. All 59 pairs map. The earlier 28 counted the original slice. The 31 additional rows include regular divergence and structure breaks.

Reran the independent A1–A4 fraction calculations, the trend lattice and score rows, crossing table, target distances, decimal boundary and gap examples. B1 and B2 agreed at every prefix. B2 yielded 104 with spacing 1 and 99 with spacing 2. For F-002 the UP boundary at 280.90 exhausted the leg. Reflecting the first 46 bars and closing at 0.01 retained DOWN 150→100. For TC-019d, branch from F2 at bar 29. Use replacement S4 at extreme 33, confirmation 35, ATR 5 and closes at 30–35 of 140, 150, 160, H−1, H−5, H−11. With H=190 the new amplitude was 14 and the selected leg was 120→190. With H=170 the amplitude tied 10 and 100→150 survived. Both closes and the window keep the competing legs eligible. These are selection inputs with supplied swings.

## O8 and look-ahead tests

Reran the ten daily medium paths using the independent classified-break instrument, the seeds, warm-up and denominator of the [first review](V1_PRE_P02_C7_M2_REVIEW.md). Empty share ranged from 2.61% to 4.93%, median age from 29 to 35 bars and nearest-rank p90 from 77 to 117. Each path passes all three approved limits (10%, 60, 180). Weekly and monthly remain report-only. The recorded owner decision accepts the look-ahead test design at entry and requires executable mutation evidence in CI per delivered task and in full at exit. No Phase 2 engine or CI result is claimed.

## Remaining acceptance discrepancies

1. **AC-020c, zone role (MEDIUM).** The row says a bar touching 102 is IN_ZONE. For zone [100,102], a bar with low 102, high 105 and close 104 touches the upper edge but its role at the close is SUPPORT, with distance −3. The overlap can count as a visit. A close of exactly 102 is IN_ZONE. State both cases in the row and clarify the same shorthand in the method's worked example. [Acceptance register](../ACCEPTANCE_CRITERIA.md) · [Zone classification and visits](../MARKET_STRUCTURE_METHODOLOGY.md)
2. **AC-023f, missing lineage assertion (LOW).** The common M2 output contract requires the manifest ID. The new metadata checklist omits it. Two runs can both omit this link and still produce equal hashes. Require the emitted manifest reference to match the input manifest for the run. Check that replay with the original manifest still identifies that input. [Common output contract](../ANALYSIS_METHODOLOGY.md) · [Acceptance register](../ACCEPTANCE_CRITERIA.md)

For the eleven technical defaults in §16, this review accepts items 1–9 and 11 at design level with the preceding evidence and the first review. Item 10's zone example needs the close/visit distinction above. Also correct the historical-status sentence in the current Fibonacci contract saying O2 still awaits recording. D07 already records it. Retest the two acceptance changes, record the pre-P02 dispositions, then obtain the owner's Phase 1 exit and separate Phase 2 scope. C6 continues to govern data access.

## Reviewed working-tree inputs

- `ACCEPTANCE_CRITERIA.md` — `9425cf1fcd057dc25e49f69bf503b2fd23e1b0bf64240b159482328bdec15cf1`
- `REQUIREMENTS_TRACEABILITY.md` — `5fb08ec6787499ebbfe3dddf9ec29f9a12d14b55a56e693e68f82c2089da4b33`
- `FIBONACCI_METHODOLOGY.md` — `10da3e7cc07a024772b40b0fda95bcc0b5cdbbf5675d019e36fe15e3a9d7744c`
- `SWING_DETECTION_METHODOLOGY.md` — `0f697fc969405b7da390b12bd1417e5d4fcefb20baa894f1da662c70a5072dba`
- `TESTING_STRATEGY.md` — `15d4eb7aea27d3f893a6f2068596d11e9359e1bfffc5d123112122414ac2d07b`
- `DECISIONS.md` — `007d4593f825c97648fbbe134d817af2de4db7ac07fc6b6a05df951cb1a82d7c`
- `PHASE_2_METHOD_DECISIONS.md` — `10a550bb52097a8aed328408f6de41da9f953b341c7eca8ebaf135460510710e`
