# Independent C7 re-review of the Phase 2 entry criteria

**8 December 2026, Asia/Bangkok · APPROVED for the pre-P02 portion of C7.** An independent Codex reviewer checked the working tree on `70be814`. The two R2 findings pass their design retests. The owner’s Phase 1 exit decision and separate Phase 2 scope authorization remain pending. C6 continues to govern source admission.

## R2 findings and retests

| R2 item | Independent check | Disposition |
|---|---|---|
| AC-020c zone role, MEDIUM | With ATR 4 the maximum cluster width is 2. Greedy grouping gives [100,102] and [103,103]. The first has center 101 and two distinct families. The range [102,105] intersects the first zone inclusively. A close of 104 gives SUPPORT and signed distance −3. Changing only the close to 102 gives IN_ZONE and −1. An intersection can start a visit. A counted reaction requires a subsequent qualifying departure. The criterion and worked example now agree. [AC-020c](../ACCEPTANCE_CRITERIA.md) · [Zone and reaction rules](../MARKET_STRUCTURE_METHODOLOGY.md) | VERIFIED |
| AC-023f manifest identity, LOW | Applied the revised per-output predicate to two outputs on each of three synthetic runs with input IDs A, B, A. Matching IDs passed throughout. Four negative controls failed as required: universally missing IDs, a constant A, replay returning B, and a single output from the wrong manifest in the second run. Equal content alone cannot satisfy this criterion. [AC-023f](../ACCEPTANCE_CRITERIA.md) · [Common output contract](../ANALYSIS_METHODOLOGY.md) | VERIFIED |
| O2 recording | The Fibonacci lifecycle contract explicitly links its sixth state COMPLETED to the recorded D07 selection of option B and the refinement to PLAN §10.4. [Lifecycle rule](../FIBONACCI_METHODOLOGY.md) · [D07](../DECISIONS.md#d07-owner-selections-for-m2) | VERIFIED |

## Scope of the gate decision

| Finding or requirement | Entry evidence accepted | Evidence still due |
|---|---|---|
| P0-QUANT-001–005 | F fallback and conditional class availability, anchor replacement and exhaustion including the positive mirror, spacing-eligible B2 output, post-seed indicator fixtures and wrong variants, projected cards and horizons. The two earlier independent reviews document the numerical recomputations. O8 daily remeasurement spans 2.61–4.93% empty, 29–35 median and 77–117 p90 against approved maxima of 10%, 60 and 180. Weekly and monthly are report-only. | Execute the registered task cases on the delivered engines, including trend availability on every eligible timeframe and horizon. |
| P0-QUANT-006–008 and method portion of P0-DOC-001 | Sign-carrying crossings, STRONG class cap and ADX qualifier, display-only fixed pivots, method definitions and worked cases. R2 accepted technical defaults 1–9 and 11. The zone correction completes default 10. | Later documentation and executable engine checks retain their own gates. |
| Pre-P02 portions of P0-REQ-001 and P0-TEST-002 | Independently expanded the matrix ranges and compared them with every unique TC/AC suffix pair. The sets match. Parent counts from 012 through 023 are 4, 7, 6, 7, 3, 6, 3, 5, 4, 4, 4, 6, totaling 59. | Execute the cases at task delivery. Later phases require their own coverage. |
| P0-TEST-001 | D07 and the testing strategy agree on owner-approved staging. AC-023b–e specify availability-based prefixes, batch and incremental agreement, gaps, incomplete periods and the one-bar shift in each of seven stages. | CI must detect each applicable mutation at every P02 task delivery and pass the complete clean and mutation checks at Phase 2 exit. Runtime evidence is outstanding. |
| P0-BACKTEST-001 | AC-022c specifies minimum target distance, the equality boundary, and quote and ATR distances at arming. | Implement and test at P02-T04. Distance bands and distance-matched baseline remain with Phase 4. |

The quantitative results above rely on the [first independent review](V1_PRE_P02_C7_M2_REVIEW.md) and its [R2 remeasurement](V1_PRE_P02_C7_M2_REVIEW_R2.md). R3 used independent Python checks for the zone examples, manifest predicate and traceability sets, plus a read-through of D07 and the CI contract. No Phase 2 engine or CI harness ran. C7 continues at the later gates for temporal integrity and backtesting.

## Evidence identity

SHA-256 of the reviewed working-tree files before the gate ledger update:

| File under docs | SHA-256 |
|---|---|
| ACCEPTANCE_CRITERIA.md | `c0d687993ee738c5015dac6dd2eb6fd8965185fc72866ed0a2f578db19f25807` |
| MARKET_STRUCTURE_METHODOLOGY.md | `e066dc68112f5d94b48c0e9d2a22df94cc60b71b0d01dc858ff954ade27facdf` |
| FIBONACCI_METHODOLOGY.md | `774a4d2b30783124603e08e9cb860edba7c8e67c64f352c05cdb5be24ce343bd` |
| DECISIONS.md | `007d4593f825c97648fbbe134d817af2de4db7ac07fc6b6a05df951cb1a82d7c` |
| REQUIREMENTS_TRACEABILITY.md | `5fb08ec6787499ebbfe3dddf9ec29f9a12d14b55a56e693e68f82c2089da4b33` |
| TESTING_STRATEGY.md | `15d4eb7aea27d3f893a6f2068596d11e9359e1bfffc5d123112122414ac2d07b` |
