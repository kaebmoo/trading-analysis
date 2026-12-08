# Phase 2 method decisions · proposal for the pre-P02 review

V1 proposal · documentation only · pre-P02 design verified in the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md) · approves no phase · [Documentation index](INDEX.md)

Prepared on 2026-12-07 (Asia/Bangkok) by an implementation-side AI agent session at the owner's request. Evidence revision: working tree on `c681331`. Under each "Current rule" in §3 to §14 the quoted text and the line numbers are those of the M1 documents as committed at `c681331`. Six of those documents were revised to M2 on 2026-12-07 after the owner's authorization, see "Method documents revised" below. The package answers items 2 to 4 of "Decisions due before implementation" in the [Phase 2 readiness report](reviews/V1_PHASE_2_READINESS_REPORT.md), condition C7 in the [review register](REVIEW_REPORT.md) and the deferred decision D07 in the [decision log](DECISIONS.md).

## Current status · 2026-12-08

The dated records below describe each step as it stood at the time. Where an earlier record says that findings stay OPEN, that rows await review, that O2 is not yet recorded or that TC-019c is PENDING, this section supersedes it.

- D07: the owner's selections O1 to O8 and the decisions of 2026-12-08 are recorded in the [decision log](DECISIONS.md), including COMPLETED as the sixth setup state.
- Independent review: the first review recomputed the fixtures and measured O8. R2 repeated the daily measurements. The second found two acceptance discrepancies, AC-020c (zone role when a bar only touches the zone edge) and AC-023f (manifest identity of every output). The acceptance register carries both corrections. The structure document also clarifies the zone example. Both corrections passed the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md).
- Findings: the [review register](REVIEW_REPORT.md) records P0-QUANT-001 to 008 as VERIFIED for the pre-P02 design, and the pre-P02 parts of P0-TEST-001, P0-DOC-001, P0-REQ-001, P0-TEST-002 and P0-BACKTEST-001 as verified with later evidence still due. All eleven technical defaults of §16 are accepted for design.
- Tests: 59 TC/AC pairs are registered. None is implemented. Executable evidence, including the look-ahead mutations, is due at each delivered task and in full at Phase 2 exit.
- Gates: the pre-P02 part of C7 is met. Phase 1 exit and a separate Phase 2 scope still await the owner. Nothing in this document authorizes either.

## Status and limits

- This is a proposal. It does **not** decide D07, does **not** set any finding to RESOLVED or VERIFIED, does **not** approve the Phase 1 exit and does **not** authorize Phase 2. Those belong to the project owner and to an independent reviewer under [AGENTS.md](../AGENTS.md).
- No code, test or migration was written. When this package was prepared no other document was changed. The later revision of six method documents is recorded below. Every number is synthetic (condition C6). The restricted raw file, the private quality report and the private first-review report were not opened.
- Expected values were derived by hand and cross-checked with a throwaway calculation in exact rational arithmetic that is kept outside the repository. No project implementation exists to copy from.
- Sequence after this document: (1) the owner chooses, (2) the method documents are revised under an explicit documentation authorization, (3) a **different** reviewer re-reviews the revised methods and recomputes the fixtures, (4) only then can the owner consider a separate Phase 2 authorization. The author of this package must not be its reviewer.

## Owner response · 2026-12-07

Recorded by the author of this package. Only the owner can confirm it.

After the package was presented, the session asked the owner in Thai: "จะตอบข้อตัดสินใจ O1–O8 ตามที่แนะนำทั้งหมด หรือเลือกทีละข้อ?" (answer decisions O1 to O8 all as recommended, or one by one?). The owner replied **"ตามที่แนะนำ"** ("as recommended") in the same session on 2026-12-07 (Asia/Bangkok). The reply selects the recommended option of each owner decision in §16:

| # | Selected by the owner's reply |
|---|---|
| O1 | Strict restart after a missing expected session (§14, Option A) |
| O2 | Anchor replacement Option B, with COMPLETED as a sixth lifecycle state that refines PLAN §10.4 (§5) |
| O3 | No age limit for the Fibonacci grid now (§5, variant not adopted) |
| O4 | Trend class without a setup uses the zone term alone. Documented windows kept (§6, Option A) |
| O5 | STRONG needs a structure of the same direction. ADX is a qualifier only (§10, Option A) |
| O6 | Labelled 2 × ATR projection for one missing bound. Horizons 20, 60 and 60 daily sessions (§7, Option A) |
| O7 | Minimum target distance 0.5 × daily ATR14 at confirmation (§13) |
| O8 | Trend-class pass mark of 100% accepted. The setup-slot bounds stay **unapproved** until an independent reviewer has re-measured them, as the recommendation itself states |

Limits of this record:

- It is not yet the D07 disposition. That is written into the [decision log](DECISIONS.md) and the gate ledger in [Progress](PROGRESS.md) by a separately authorized documentation task. This task was not allowed to edit either file.
- It does not cover the eleven technical defaults of §16. Those go to the independent reviewer.
- It changes no finding status. P0-QUANT-001 to 008, P0-TEST-001, P0-DOC-001 and P0-BACKTEST-001 stay OPEN, and C7 is not met until the revised method documents have been independently re-reviewed.
- It does not authorize Phase 2 and does not record the Phase 1 exit decision.

## Method documents revised · 2026-12-07

Recorded by the author of this package. Only the owner can confirm it.

After the owner's reply above, the session asked in Thai: "ให้แก้เอกสารวิธีการเป็น M2 ตามคำตอบนี้ต่อเลยหรือไม่?" (revise the method documents to M2 according to this answer now?). The owner replied **"แก้เอกสารเลย"** ("revise the documents now") in the same session on 2026-12-07 (Asia/Bangkok). Under that authorization the author revised six documents in the working tree. Nothing was staged or committed at that step.

| Document | Revised to M2 |
|---|---|
| [ANALYSIS_METHODOLOGY.md](ANALYSIS_METHODOLOGY.md) | Contract renamed M2. Gap rule in nine steps (§14). Decimal conversion steps (§12). Sign-carrying crossing rule with its table (§9). Fixtures A1 to A3 and three wrong variants (§3). F without a setup, renormalization, STRONG cap, structure warning and ADX qualifier with fixture rows and lattice counts (§6, §10). Phase 2 glossary and limitations (§12) |
| [SWING_DETECTION_METHODOLOGY.md](SWING_DETECTION_METHODOLOGY.md) | ZigZag search from the bar after the extreme, spacing as an acceptance test, default m = 1, INVERTED flag, vectors B1 and B2 (§4). Fixed pivots for display only with the two-high fixture (§11). Candidate invalidated at a gap (§14) |
| [FIBONACCI_METHODOLOGY.md](FIBONACCI_METHODOLOGY.md) | Fixture A4 (§3). Eligibility E1 to E5, exhaustion boundary, lifecycle steps with P2 and P3, state COMPLETED, empty-slot report, fixture F-002 and limitations (§5). Setup ended by a gap (§14) |
| [MARKET_STRUCTURE_METHODOLOGY.md](MARKET_STRUCTURE_METHODOLOGY.md) | Reaction seed and reaction count as steps (§12). Projected bound and target with basis, default horizon 20, 60 and 60, record-close fixture (§7). Minimum target distance with recorded fields (§13). Structure context reset at a gap (§14) |
| [BACKTESTING_METHODOLOGY.md](BACKTESTING_METHODOLOGY.md) | Stratification by basis, default horizons, recorded distance and exclusion of ineligible targets from N (§7, §13). Distance bands and the matched baseline stay open for Phase 4 |
| [TESTING_STRATEGY.md](TESTING_STRATEGY.md) | Wrong-variant requirement (§3) and the mandatory Phase 2 prefix-equivalence procedure (§8) |

Limits of this record:

- The revised documents remain proposals. They apply the owner's selections O1 to O8 and also the eleven technical defaults of §16, which still await the independent reviewer. A default the reviewer rejects must be changed back or replaced before C7 can be met.
- No finding status was changed. The [review register](REVIEW_REPORT.md), the [decision log](DECISIONS.md), [Progress](PROGRESS.md) and the [documentation index](INDEX.md) were not edited. The acceptance register and the traceability matrix were extended in the next step, recorded below.
- PLAN §10.4 still lists five lifecycle states. The sixth state COMPLETED rests on the owner's selection O2 and is not yet recorded in the decision log.
- Phase 2 is not authorized.

## Acceptance register and traceability extended · 2026-12-07

Recorded by the author of this package. Only the owner can confirm it.

The session then asked in Thai: "ให้เพิ่มแถวทดสอบย่อย TC-012a ถึง TC-023e ลงทะเบียน acceptance และ traceability ต่อเลยหรือไม่?" (add the child test rows TC-012a to TC-023e to the acceptance register and the traceability matrix now?). The owner replied **"เพิ่มเลย"** ("add them now") in the same session on 2026-12-07 (Asia/Bangkok). Under that authorization the author made these insertions in the working tree. No existing line of either register was changed and nothing was staged or committed at that step.

- [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md): a new section "Phase 2 method checklist · M2 proposal · C7 slice" with the 28 TC/AC pairs of §15, each with its input and required observation.
- [REQUIREMENTS_TRACEABILITY.md](REQUIREMENTS_TRACEABILITY.md): a new section "Phase 2 method fixtures · C7 slice" that maps the children to their requirements, findings and tasks, and gives NFR-PIT-001 its Phase 2 cases TC-023b to TC-023e.
- [TESTING_STRATEGY.md](TESTING_STRATEGY.md): one sentence now cites the registered cases.

Limits of this record:

- The 28 pairs are defined, not implemented, and pending independent re-review. TC-019c keeps its bounds PENDING under O8.
- They are the C7 slice only. The complete Phase 2 expansion of TC-012 to TC-023 under P0-REQ-001 and P0-TEST-002 is still owed before implementation. FR-IND-004 and FR-STRUCT-001 gained no child.
- The parent rows of the acceptance register still say M1. The calculation contract states that such a reference means M2.
- No finding status was changed and Phase 2 is not authorized.

## Commit · 2026-12-07

Recorded by the author of this package. Only the owner can confirm it.

Asked who should record D07 in the decision log and the gate ledger ("ให้ใครบันทึก D07 ลง DECISIONS.md และ PROGRESS.md?"), the owner replied **"session หลัก"** (the main session). The author therefore did not edit either file. The owner then replied **"commit"** in the same session on 2026-12-07 (Asia/Bangkok).

The author committed this file and the eight documents named in the two records above together on `master`, the branch of the shared checkout, without switching branches because other sessions had uncommitted work in the same checkout. Nothing was pushed. The uncommitted files of other sessions were left out. Before the commit the eight tracked files were rebuilt from `c681331` plus the recorded replacements and matched byte for byte, the secret scan passed on the nine files and the 47 privacy-rule cases of TC-004b passed. No other test was run, because no code changed and no test reads these documents.

The commit is not an approval and changes no gate.

## Owner decisions after the independent C7 review · 2026-12-08

Recorded by the author of this package. Only the owner can confirm it.

The [independent C7 review](reviews/V1_PRE_P02_C7_M2_REVIEW.md) recomputed the M2 fixtures and measured O8 on ten walks of its own. The owner then wrote in the author's session: “อนุมัติเกณฑ์ O8 รายวันตามที่แนะนำ ส่วน test ข้อมูลอนาคตให้รันตอนส่งแต่ละส่วนและรันครบก่อนปิด Phase 2 แก้ AC-019a กับถ้อยคำ ZigZag B2 เติมเกณฑ์ที่ยังขาด”. The sentence ended with an unfinished clause that named no further action. Under that instruction the author changed the following in the working tree.

- O8: the daily medium bounds (empty at most 10%, median age at most 60 bars, 90th percentile at most 180 bars) are approved and are now the pass marks of TC-019c. Weekly and monthly stay report-only.
- P0-TEST-001: the reviewed test design is accepted before Phase 2. The executable test with its mutations runs at the delivery of each task and in full before Phase 2 closes. Recorded in the [testing strategy](TESTING_STRATEGY.md) and in TC-023d.
- AC-019a: the mirror of F-002 now reflects prices through bar 46 only and then uses a positive tail close of 0.01. The exhaustion test stays on the UP fixture. The sentence in §5 was corrected accordingly.
- ZigZag B2: the [swing document](SWING_DETECTION_METHODOLOGY.md) and AC-015b state that with spacing 2 the swing is the most extreme spacing-eligible bar, here 99, and not the true extreme 104.
- Coverage: 31 further TC/AC pairs for the remaining items of TC-012 to TC-023, including divergence (TC-016a–c) and structure (TC-017a–f), in the [acceptance register](ACCEPTANCE_CRITERIA.md) and the [traceability matrix](REQUIREMENTS_TRACEABILITY.md). Their expected values are the existing worked examples of the method documents.
- The [decision log](DECISIONS.md) carries the same decisions under D07.

Limits of this record: no finding status was changed, the corrected rows and the 31 new pairs have not been independently reviewed, [Progress](PROGRESS.md) and the [review register](REVIEW_REPORT.md) were not edited because another session had uncommitted changes there, and neither Phase 1 exit nor Phase 2 is approved by any of this.

## 1. Decision sheet

One row per decision. "Owner" means the choice changes what the product shows and needs the owner's recorded answer. "Reviewer" means a technical default that the independent reviewer can confirm and the owner only needs to accept. The recommended option follows the reviewer's proposed correction unless the row says otherwise. Details, examples and numbers are in the section named in the first column.

| § | Question in plain words | Options | Recommended | What changes for you if chosen | Decides |
|---|---|---|---|---|---|
| 3 | Should the check numbers for RSI, ATR, ADX and MACD go beyond the first value, so that a wrong formula cannot pass the tests? | A adopt the reviewer's four fixtures. B write a different set. C keep today's examples | A | Nothing visible. A wrong indicator can no longer pass | Reviewer |
| 4 | After a turning point is confirmed, should the system also look at the days it already knows when it searches for the next one? Should two turning points be allowed on consecutive days? | A look back from the day after the turn, and allow consecutive days. B look back, keep a two-day minimum. C keep today's rule | A | Turning points sit on the real highest and lowest prices. No price move disappears | Reviewer |
| 5 | When should the Fibonacci grid let go of an old swing and move to a newer one? | A only when a bigger swing appears. B also when the swing pattern confirms a turn against the grid. C whenever any newer opposite swing qualifies | B, with a new end state "completed" | The grid stays stable but is not left behind price. A finished grid is shown as completed, not as failed | Owner |
| 6 | Should the trend label be withheld when no Fibonacci grid is active? | A no, use the price position against zones alone. B widen the weekly and monthly windows. C keep today's rule | A | The monthly and weekly trend label appears whenever its other inputs exist. Today it would be blank most months | Owner |
| 7 | What should scenario cards show when price is at a record high or low, where no level exists on one side? How long is a card valid? | A use a labelled projection of 2 × ATR. B show "unavailable". Validity 20 / 60 / 60 daily sessions for daily, weekly and monthly cards, or 20 / 60 / 120, or 20 for all | A, and 20 / 60 / 60 | Three cards also at record prices, one bound marked "projected". Weekly and monthly cards stay open for about three months instead of one | Owner |
| 8 | Add a test that computes everything as of Friday, appends Monday and asks again what was known on Friday? | A add it for the whole pipeline. B keep it for swings only | A | Nothing visible. A calculation that peeks at later data fails the gate | Reviewer |
| 9 | Should a crossing alert fire when a line only touches the other line and turns back? | A no, alert only on a real change of side. B keep today's rule | A | No duplicate or false crossing alerts | Reviewer |
| 10 | May the label say STRONG when the swing pattern itself is not trending? | A no, cap it at BULLISH or BEARISH. B also require ADX of 25 or more. C keep today's rule | A | STRONG appears only with a trending swing pattern. ADX is shown beside it as a qualifier | Owner |
| 11 | Should fixed-window pivots be allowed to anchor Fibonacci grids and structure? | A no, display only. B yes, with a versioned-leg rule. C keep today's rule | A | Fixed pivots are chart markers. All anchors come from the default ATR ZigZag | Reviewer |
| 12 | Rewrite the remaining unclear rules as numbered steps with an example? | A adopt the wording in §12. B leave as is | A | Nothing visible. Two programmers would build the same thing | Reviewer |
| 13 | How close to the current price may a target be and still count? | Minimum distance 0.25, 0.5 or 1.0 × daily ATR | 0.5 | Targets closer than half a typical daily range are shown as not eligible and are never scored | Owner |
| 14 | What happens when an expected trading day is missing from the data? | A stop, restart every calculation after the gap and wait for the missing day or a calendar correction. B calculate across the hole with a warning | A (today's rule, stated in full) | After a missing day, long averages and trend labels are blank until history is repaired. Nothing is silently guessed | Owner |

Two further owner items follow from rows 5 and 6 and are listed in §16: the acceptance bounds for the property tests, and whether to add an age limit to the Fibonacci grid.

## 2. Conventions

- PLAN means the master specification [PLAN.md](../PLAN.md). R1 means the redacted first review linked below.
- Bars are numbered from 1 inside one continuity segment. H, L, C are high, low and close. "Confirmed at bar t" means known when bar t is complete and available.
- Fractions are exact. Decimal approximations are rounded to six places for reading only. Floating values are compared with the M1 tolerance `1e−10 + 1e−10 × abs(expected)`, and discrete results exactly.
- When this package was written the contract was "M1 (proposed)". The changes proposed here together form **contract M2 (proposed)**, which the [calculation contract](ANALYSIS_METHODOLOGY.md) now carries. Component labels such as "zigzag v2" are proposals. M1 was never implemented and no result was ever stored under it, so no data migration and no paired replay of stored results arise. The old and new behaviour is compared on the fixtures in each section. D07 requires a new method version for each later change.
- Test identifiers with a letter suffix were proposals for children of the existing cases in the [acceptance register](ACCEPTANCE_CRITERIA.md) when this package was written. They are listed in §15 and were added to that register on 2026-12-07.
- "Reference walks" are ten seeded synthetic daily series of 10,000 bars (five seeds, drift 0 and +0.05% per day), built as in Appendix B3 of the [R1 review](reviews/V1_PHASE_0_REVIEW_REPORT_R1_REDACTED.md): 24 log-normal intraday steps, daily volatility 1%, weekly and monthly bars from 5 and 21 daily bars, Wilder ATR14, ZigZag multiplier 2. Figures quoted from them are the minimum and maximum over the ten series, measured after bar 60. They show how a rule behaves on a random walk. They say nothing about gold and they are the author's own reading, to be re-measured independently.

## 3. P0-QUANT-004 · Indicator fixtures stop at the seed

**Current rule.** [ANALYSIS_METHODOLOGY.md](ANALYSIS_METHODOLOGY.md) lines 24, 25, 28 and 29 give these acceptance examples:

> 10,12,11 → RSI2 = 66⅔. All gains/losses → 100/0
>
> 1,2,3,4 with 2/3/2 → line 0.5 at 3 and 4, signal 0.5 and histogram 0 at 4
>
> Prior C=10, H=14,L=12 → TR=4. TRs 2,4 → ATR2=3, at C=12 → 25%
>
> Four bars with H=L=C=10,11,12,13, n=2 → DI+=100, DI−=0 at 3, ADX=100 at 4. Equal expansions give both DM=0

[TESTING_STRATEGY.md](TESTING_STRATEGY.md) line 21 already requires: "For RSI/ATR/ADX include ≥2 smoothing updates after the seed."

**Problem.** Every example ends on the first valid value, where Wilder smoothing, a rolling mean and an EMA-style smoothing give the same number: RSI2 on 10, 12, 11 is 66⅔ under all three. A wrong recursion or a wrong directional-movement rule would pass.

**Options.**

| Option | Consequence |
|---|---|
| A. Adopt the reviewer's Appendix A fixtures A1 to A4, re-derived independently here, and add mutation tests | Two independent derivations agree. Wrong variants fail on a named bar |
| B. Derive a different set | Same protection, but the cross-check against the reviewer's values is lost |
| C. Keep the seed-only examples | The finding stays open and C7 keeps Phase 2 blocked |

**Recommendation.** Option A. This is the reviewer's proposed correction.

**Proposed rule.**

1. Formulas, seeds, zero cases and first-valid indices of M1 do not change.
2. Add fixtures A1 to A4 below to the method document and to TC-013, TC-014 and TC-018.
3. Every fixture for a recursive indicator contains at least two updates after the seed.
4. Add three deliberately wrong variants. Each must fail on the bar stated below: a rolling-mean RSI, a Wilder mean that uses the EMA factor 2/(n+1) in place of 1/n, and a directional-movement rule that keeps both movements on an outside bar.
5. Store expected values as exact fractions. Never regenerate them from the code under test.

**Worked example · A1, Wilder RSI with n = 3.** Closes 10, 11, 10, 12, 11, 13, 12. G and D are the Wilder means of gains and losses. The seed is the mean of the first three changes, then W = (2 × previous W + new value) / 3.

| Bar | Close | Change | Gain | Loss | G | D | RSI3 = 100 G / (G + D) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10 | — | — | — | — | — | — |
| 2 | 11 | +1 | 1 | 0 | — | — | — |
| 3 | 10 | −1 | 0 | 1 | — | — | — |
| 4 | 12 | +2 | 2 | 0 | (1+0+2)/3 = 1 | (0+1+0)/3 = 1/3 | 100 × 1 / (4/3) = 75 |
| 5 | 11 | −1 | 0 | 1 | (2×1+0)/3 = 2/3 | (2×1/3+1)/3 = 5/9 | 100 × (6/9) / (11/9) = 600/11 ≈ 54.545455 |
| 6 | 13 | +2 | 2 | 0 | (2×2/3+2)/3 = 10/9 | (2×5/9+0)/3 = 10/27 | 100 × (30/27) / (40/27) = 75 |
| 7 | 12 | −1 | 0 | 1 | (2×10/9+0)/3 = 20/27 | (2×10/27+1)/3 = 47/81 | 100 × (60/81) / (107/81) = 6000/107 ≈ 56.074766 |

Bars 5 to 7 are three updates after the seed. The wrong variants agree at bar 4 only:

| Bar | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|
| Correct (Wilder) | 75 | 600/11 ≈ 54.545455 | 75 | 6000/107 ≈ 56.074766 |
| Wrong: rolling mean of the last three changes | 75 | 50 | 80 | 50 |
| Wrong: EMA factor 2/(n+1) = 1/2 | 75 | 300/7 ≈ 42.857143 | 1500/19 ≈ 78.947368 | 1500/31 ≈ 48.387097 |

**Fixture vectors.**

A1 is the table above.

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

Decimal approximations: ATR3 at bars 6 to 8 is 3.666667, 3.777778, 3.851852. +DI3 at bars 4 to 8 is 22.222222, 36.111111, 35.353535, 22.875817, 14.957265. −DI3 is 22.222222, 11.111111, 8.080808, 22.875817, 23.611111. DX3 is 0, 52.941176, 62.790698, 0, 22.437673. ADX3 at bars 6 to 8 is 38.577291, 25.718194, 24.624687. The ADX seed at bar 6 is the mean of DX at bars 4 to 6, and bars 7 and 8 are two updates after it.

Wrong variants on A2: with the EMA factor 1/2 the ATR3 row reads 3, 9/2, 15/4, 31/8, 63/16 and fails at bar 5 (4.5 against 4). With both movements kept on the outside bar, −DM at bar 5 is 1 instead of 0 and −DI3 at bar 5 is 175/9 ≈ 19.444444 instead of 100/9.

A3 · MACD 2/3/2. Closes 1, 2, 4, 7, 11, 16, 22.

| Bar | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|
| EMA2 | 3/2 | 19/6 | 103/18 | 499/54 | 2227/162 | 9355/486 |
| EMA3 | — | 7/3 | 14/3 | 47/6 | 143/12 | 407/24 |
| Line | — | 5/6 | 19/18 | 38/27 | 593/324 | 4453/1944 |
| Signal | — | — | 17/18 | 203/162 | 398/243 | 2015/972 |
| Histogram | — | — | 1/9 | 25/162 | 187/972 | 47/216 |

A4 · Fibonacci at two-decimal quote precision. A = 1810.37 (low), B = 2075.11 (high), C = 1984.52. All values are exact decimals.

| Ratio | Retracement B + r(A−B) | Ratio | Extension C + r(B−A) |
|---|---:|---|---:|
| 0.236 | 2012.63136 | 0.618 | 2148.12932 |
| 0.382 | 1973.97932 | 1 | 2249.26 |
| 0.5 | 1942.74 | 1.272 | 2321.26928 |
| 0.618 | 1911.50068 | 1.414 | 2358.86236 |
| 0.786 | 1867.02436 | 1.618 | 2412.86932 |
| 0.886 | 1840.55036 | 2 | 2514 |
| | | 2.618 | 2677.60932 |

A binary floating-point calculation gives 2321.2692800000004 for the 1.272 extension, which is why the fixture requires exact decimals.

**Old and new behaviour.** No formula and no output changes. Only the acceptance evidence becomes stronger. Component label: indicators v1 formulas with the M2 fixture set.

## 4. P0-QUANT-003 · ZigZag search start can drop an extreme or omit a leg

**Current rule.** [SWING_DETECTION_METHODOLOGY.md](SWING_DETECTION_METHODOLOGY.md) line 22:

> After confirmation at t of extreme i, start the next search on the first bar j ≥ max(t,i+m) with a valid threshold and price strictly beyond the last confirmed price in the intended direction. Include the confirmation bar when eligible because it follows the extreme bar. Do not recover skipped intervening extremes. Never confirm twice on one bar.

**Problem.** The bars between a turning point and its confirmation are already known, yet the search ignores them. The recorded low can then be a later, higher price than the real low of the move, and a whole move can vanish. The clause "price strictly beyond the last confirmed price" does not say which price of which bar.

**Options.**

| Option | Consequence |
|---|---|
| A. Search from the bar after the extreme over bars already known, apply the minimum spacing m as an acceptance test on the candidate, remove the "strictly beyond" clause, and set the default m to 1 | Every swing is the true extreme of its move. A leg can never be inverted. Two swings can fall on consecutive bars in a violent market |
| B. Same rule, keep the default m = 2 | No move is dropped. An extreme one bar after the previous swing still cannot be a swing, so a nearby lesser price is recorded and flagged |
| C. Keep the documented rule and list the defect as a limitation | Anchors, structure labels and divergences can rest on wrong or missing swings. The finding stays open |

**Recommendation.** Option A. The rule is the reviewer's proposed correction. The change of the default m from 2 to 1 is an addition by this package, for this reason: with m = 1 the candidate set always contains the confirmation bar, whose price is on the correct side of the previous swing, so an inverted leg is impossible and every swing is the extreme of all bars since the previous swing. With m ≥ 2 the true extreme can be excluded by the spacing itself, as vector B2 shows. The 2 × ATR close-confirmed reversal is already the noise filter. PLAN §9.4 asks only that the spacing be configurable, and it stays configurable.

**Proposed rule (zigzag v2).** Steps 1, 5 and 6 are unchanged from M1 and are repeated for completeness.

1. Start without a direction. From the first bar with a usable threshold keep a running low and a running high, each with its own threshold frozen at its bar. Update the extremes before testing. A low is confirmed on a later bar t when C[t] ≥ low + d. A high is confirmed when C[t] ≤ high − d. If both qualify on one bar, discard both and restart on the next bar. If one qualifies, discard the other.
2. When a swing with extreme bar i is confirmed on bar t, the search for the opposite swing covers bars i+1 to t, which are already known. A bar j is an acceptable candidate only if j − i ≥ m and its threshold is usable. Set the candidate to the most extreme acceptable bar in that range: the lowest L when seeking a low, the highest H when seeking a high. The earliest bar wins a tie. Freeze its threshold d at that bar. If no bar is acceptable yet, the candidate stays empty until the first acceptable bar arrives.
3. Nothing else is confirmed on bar t.
4. On each later bar u: if bar u is acceptable and strictly more extreme than the candidate, or the candidate is empty, bar u becomes the candidate with its own frozen threshold and no reversal is tested on bar u. Otherwise test the reversal: seeking a low, confirm when C[u] ≥ L[j] + d[j]. Seeking a high, confirm when C[u] ≤ H[j] − d[j]. After a confirmation continue with step 2.
5. A wick alone never confirms. The end of the sample leaves the candidate pending. Confirmed swings are never retracted.
6. The threshold is k × ATR14 at the candidate bar, or p × the candidate price in percent mode. An unusable threshold follows the existing M1 rule.
7. The clause "price strictly beyond the last confirmed price" is removed. With m ≥ 2 a confirmed high can lie at or below the previous low, or a low at or above the previous high. Such a leg is kept, flagged INVERTED and never used as a Fibonacci anchor. This cannot occur with m = 1.
8. Default m = 1. Require m ≥ 1.

**Worked example · vector B1.** Percent mode, p = 0.03, so d = 0.03 × candidate price. The result is the same for m = 1 and m = 2.

| Bar | H | L | C | What happens |
|---|---:|---:|---:|---|
| 1 | 100.5 | 100 | 100.2 | No direction. Running low 100 (d = 3). Running high 100.5 (d = 3.015). Nothing can confirm on its own bar |
| 2 | 104 | 100.4 | 103.6 | Running high becomes 104 (d = 3.12). Low test: 103.6 ≥ 100 + 3 = 103, so **LOW 100 at bar 1 is confirmed at bar 2**. Search for a high covers bar 2: candidate 104 at bar 2 when m = 1, empty when m = 2 |
| 3 | 110 | 105 | 109 | 110 is higher, or the first acceptable bar when m = 2. Candidate HIGH 110 at bar 3, d = 3.3. No test on a replacing bar |
| 4 | 109 | 107.5 | 108 | No new high. Test 108 ≤ 110 − 3.3 = 106.7 fails |
| 5 | 108.5 | 100 | 107 | No new high. Test 107 ≤ 106.7 fails |
| 6 | 107 | 104 | 105 | Test 105 ≤ 106.7 passes, so **HIGH 110 at bar 3 is confirmed at bar 6**. Search for a low covers bars 4 to 6 with lows 107.5, 100, 104. Candidate LOW 100 at bar 5, d = 3. The documented rule starts at bar 6 and takes 104 |
| 7 | 109 | 104.5 | 108.5 | No new low. Test 108.5 ≥ 100 + 3 = 103 passes, so **LOW 100 at bar 5 is confirmed at bar 7**. Pending candidate HIGH 109 at bar 7, d = 3.27 |

**Fixture vectors.** B1 is the table above. B2 uses these bars, p = 0.03:

| Bar | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| High | 100.5 | 104 | 99 | 92 | 88 | 84 | 90 | 101 | 108 | 112 | 113 | 108 |
| Low | 100 | 100.4 | 90 | 85 | 80 | 79 | 83 | 89 | 100 | 107 | 109 | 103 |
| Close | 100.2 | 103.6 | 91 | 86 | 81 | 83 | 89 | 100 | 107 | 111 | 110 | 104 |

B2 with m = 1, bar by bar: bar 2 confirms LOW 100 at bar 1 (103.6 ≥ 103), candidate HIGH 104 at bar 2. Bar 3 confirms HIGH 104 at bar 2 (91 ≤ 104 − 3.12 = 100.88), candidate LOW 90 at bar 3. Bars 4, 5 and 6 replace the candidate with 85, 80 and 79 (d = 2.37). Bar 7 confirms LOW 79 at bar 6 (89 ≥ 79 + 2.37 = 81.37), candidate HIGH 90 at bar 7. Bars 8 to 11 replace it with 101, 108, 112 and 113 (d = 3.39). Bar 12 confirms HIGH 113 at bar 11 (104 ≤ 113 − 3.39 = 109.61). Pending candidate LOW 103 at bar 12, d = 3.09.

| Vector | Rule and m | Expected swings as type price @ extreme bar (confirmation bar) |
|---|---|---|
| B1 | Documented, m = 1 or 2 | LOW 100 @1 (2) · HIGH 110 @3 (6) · LOW 104 @6 (7) |
| B1 | zigzag v2, m = 1 or 2 | LOW 100 @1 (2) · HIGH 110 @3 (6) · LOW 100 @5 (7) |
| B2 | Documented, m = 2 | LOW 100 @1 (2) · HIGH 113 @11 (12) |
| B2 | zigzag v2, m = 1 | LOW 100 @1 (2) · HIGH 104 @2 (3) · LOW 79 @6 (7) · HIGH 113 @11 (12) |
| B2 | zigzag v2, m = 2 | LOW 100 @1 (2) · HIGH 99 @3 (4), leg flagged INVERTED · LOW 79 @6 (7) · HIGH 113 @11 (12) |

The two existing acceptance vectors in lines 29 and 30 of the method document keep their results. The sentence "opposite search cannot start before i+3" is restated as "no bar before i+3 can be the opposite candidate". Every prefix of B1 and B2 must give the same confirmed swings as the full run filtered by confirmation bar. The throwaway calculation confirmed this for m = 1, 2 and 3.

**Old and new behaviour.** The table above is the comparison. On the reference walks with ATR mode and m = 1 no leg was inverted, the median distance between swings was 9 to 10 daily bars, the median confirmation lag was 3 bars and the longest was 27. With m = 2 none of 10,162 legs was inverted, so the flag is rare. Component label: zigzag v2.

## 5. P0-QUANT-002 · Anchor replacement rule, stale or empty slot

**Current rule.** [FIBONACCI_METHODOLOGY.md](FIBONACCI_METHODOLOGY.md) line 46:

> An incumbent survives window aging. First promote a newly valid C for its AB (evaluate incumbent AB independently of the discovery window) by an immutable successor. Otherwise replace only with a newer B and strictly higher normalized amplitude, or a newer B aligned to a newly confirmed opposite structure on that step.

Line 29 adds "Filter against known invalidations" without saying what is filtered.

**Problem.** The second clause can be read narrowly or generously, and the two readings give very different products: a grid that is hundreds of bars old and far from price, or a slot that is empty a quarter to half of the time. A setup whose price has run far beyond B never ends.

**Options.** Options A to C include the new end state and the eligibility rules of the proposed rule and differ only in step 6. The first row is today's rule in its narrow reading, for comparison. All rows use the proposed ZigZag of §4. Figures are from the reference walks at the default medium window. "Age" is bars since B.

| Option | Daily, window 60: slot empty · median age · 90th percentile age | Weekly, window 26: slot empty · median age | Monthly, window 12: slot empty · median age |
|---|---|---|---|
| Today's narrow reading, no end state | 0–5% · 205–4,266 · 679–8,225 | 0–32% · 40–638 | 0–84% · 9–232 |
| A. Sticky: replace only by a newer and larger leg | 0–2% · 163–403 · 517–1,710 | 7–32% · 32–117 | 0–88% · 6–232 |
| B. Follow confirmed turns: A, plus replace when the swing pattern has turned against the grid | 3–6% · 27–33 · 67–97 | 9–31% · 21–53 | 0–88% · 6–232 |
| C. Newest: A, plus replace by any newer qualifying leg in the opposite direction | 4–8% · 15–17 · 40–45 | 36–45% · 11–17 | 49–92% · 4–26 |

Under today's narrow reading the close lay more than one full leg beyond B on 3–92% of active daily bars. A variant "B with an age limit" is described after the rule.

**Recommendation.** Option B. It is the reviewer's proposed correction: the opposite-structure clause becomes explicit predicates and an exhausted setup gets a terminal state. On the reference walks it keeps the daily grid recent without emptying the slot.

The new state COMPLETED is a sixth lifecycle state. PLAN §10.4 lists five. Adding it is a refinement of the master specification and needs the owner's explicit approval in the D07 record. The fallback that needs no PLAN change is to record the same event as INVALIDATED with reason LEG_EXHAUSTED. That fallback shows a setup that played out as if it had failed, which is why it is not recommended.

**Proposed rule (anchor policy v2).**

Definitions:

- A leg is two adjacent confirmed ZigZag swings A then B in one continuity segment. It is UP when A is a low and B a higher high, DOWN when A is a high and B a lower low. Its size is abs(B − A). Its normalized amplitude is its size divided by ATR14 at B's extreme bar.
- The exhaustion boundary is B + q × (B − A), signed. q is the largest enabled extension ratio, 2.618 by default. Beyond that price every level the setup can show is behind the market, because C lies strictly between A and B.
- The swing shape is UP when the latest confirmed high is above the previous confirmed high and the latest confirmed low is above the previous confirmed low. It is DOWN when both are below. Otherwise it is MIXED, and UNKNOWN with fewer than two highs or two lows. The structure equality tolerance applies.

Eligibility of a leg at a cutoff. All five must hold:

1. E1. A and B are confirmed at or before the cutoff, belong to the same continuity segment, and the leg is not flagged INVERTED.
2. E2. Both extreme bars lie inside the lookback window of the horizon (the last W completed bars).
3. E3. ATR14 at B is positive and the size is at least 2 × ATR14 at B.
4. E4. Not breached: no completed close after B's extreme bar is at or through A (UP: close ≤ A. DOWN: close ≥ A).
5. E5. Not exhausted: no completed close after B's extreme bar is at or beyond the exhaustion boundary (UP: close ≥ boundary. DOWN: close ≤ boundary).

E4 and E5 are the meaning of "Filter against known invalidations". They depend only on prices, so a leg that was breached or exhausted can never be selected again.

Rank eligible legs by greatest normalized amplitude, then newest B, newest A, then stable anchor key.

Lifecycle, evaluated once at each completed close of the setup's timeframe, in this order:

1. Evaluate old targets first (unchanged).
2. T1 origin breach. If the incumbent's E4 fails on this close, it becomes INVALIDATED with reason ORIGIN_BREACHED. A wick alone does not count.
3. T2 exhaustion. Otherwise, if the incumbent's E5 fails on this close, it becomes COMPLETED with reason LEG_EXHAUSTED. If the boundary of a large DOWN leg is not positive, this step can never fire and the setup ends only by step 2 or step 6.
4. Triggers. Continue only if on this bar a swing was confirmed, a structure break was confirmed (BOS, CHoCH or range breakout), step 2 or 3 fired, or the user asked for an alternative. Otherwise keep the incumbent, its ID and its levels. A new price alone never replaces a setup.
5. P1 promotion. If the incumbent has no C and the swing that immediately follows B is confirmed, of the opposite type and strictly between A and B, create an immutable successor with the same A and B and that C. Stop.
6. Replacement. A leg L may replace the incumbent I only if L is eligible, B of L is newer than B of I, and at least one predicate holds:
   - P2 larger leg: the normalized amplitude of L is strictly greater than that of I.
   - P3 confirmed turn: the swing shape is opposite to the direction of I, and L has the direction of the swing shape.

   If several legs pass, take the top-ranked. The incumbent becomes SUPERSEDED and the successor points back to it. An incumbent is not removed merely because its anchors have left the window.
7. Empty slot. If there is no incumbent after steps 2 to 6, select the top-ranked eligible leg, with its C when valid. If none exists the slot reports NO_ACTIVE_SETUP with a reason (NO_CONFIRMED_LEG, NO_ELIGIBLE_PAIR or CONTINUITY_GAP), the ID and end reason of the last setup, and each excluded candidate with its reason (OUTSIDE_WINDOW, AMPLITUDE_BELOW_MINIMUM, ATR_UNAVAILABLE, ORIGIN_BREACHED, LEG_EXHAUSTED, INVERTED_LEG).
8. A terminal setup ID is never reactivated. A leg that is still eligible may be selected again later under a new setup ID. A continuity gap ends the incumbent as described in §14.

States: CANDIDATE, ACTIVE, SUPERSEDED, INVALIDATED (ORIGIN_BREACHED or CONTINUITY_GAP), COMPLETED (LEG_EXHAUSTED) and ARCHIVED.

Variant "B with an age limit": add P4 to step 6, "B of I has left the window", so that an aged incumbent is replaced by the top-ranked eligible leg as soon as one exists. On the reference walks this bounds age (daily 90th percentile 51–58 bars, weekly median 15–20, monthly median 6–30) and raises the empty share (weekly 21–38%, monthly 40–88%). It is not recommended as the default because the reviewer's correction does not ask for it and it trades stability for emptiness. It is the owner's choice, see §16.

**Worked example · lifecycle fixture F-002.** Daily timeframe, window 60, q = 2.618. Confirmed swings and ATR14 at each extreme bar are inputs of the selection function.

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
| 22 | 139 | S2 confirmed. No incumbent. Leg S1→S2 is UP, size 50 ≥ 2 × 5, amplitude 50 / 5 = 10, no close ≤ 100, boundary 150 + 2.618 × 50 = 280.9 not reached | F1 ACTIVE: UP, A = 100, B = 150. Retracements 150, 138.2, 130.9, 125, 119.1, 110.7, 100 for ratios 0, .236, .382, .5, .618, .786, 1 |
| 23 | 142 | No trigger | F1 unchanged, same ID and levels |
| 29 | 131 | S3 confirmed. Steps 2 and 3: 131 > 100 and 131 < 280.9. P1: S3 follows B, is a low and lies strictly between 100 and 150 | F2 ACTIVE: UP, A = 100, B = 150, C = 120. Extensions 150.9, 170, 183.6, 190.7, 200.9, 220, 250.9 for ratios .618, 1, 1.272, 1.414, 1.618, 2, 2.618. F1 SUPERSEDED |
| 35 | 129 | S4 confirmed. Shape: highs 150 then 140 are lower, lows 100 then 120 are higher, so MIXED and P3 fails. P2: leg S2→S3 has amplitude 30 / 5 = 6 and leg S3→S4 has 20 / 5 = 4, neither above 10 | F2 retained |
| 42 | 121 | S5 confirmed. Shape: highs 150 then 140 lower, lows 120 then 110 lower, so DOWN, opposite to F2. DOWN legs with a newer B: S2→S3 (amplitude 6, no close ≥ 150, boundary 120 − 78.54 = 41.46) and S4→S5 (amplitude 6, no close ≥ 140, boundary 110 − 78.54 = 31.46). Equal amplitude, newest B wins | F3 ACTIVE: DOWN, A = 140, B = 110. Retracements 110, 117.08, 121.46, 125, 128.54, 133.58, 140. F2 SUPERSEDED, reason P3 |
| 46 | 141 | Step 2: 141 ≥ 140. Step 7: S1→S2 eligible (amplitude 10), S2→S3 eligible (6), S3→S4 breached by the closes 118, 112 and 116 at bars 39 to 41, S4→S5 breached | F3 INVALIDATED, ORIGIN_BREACHED. F4 ACTIVE under a new ID: UP, A = 100, B = 150, C = 120, same levels as F2 |

After bar 46 the next swing to be confirmed is a high above 140, because the close is already 141. That makes the swing shape MIXED, so P3 does not act against F4.

Exhaustion check on F4, boundary 280.9: a close of 280.89 keeps it ACTIVE. A close of 280.9 or 281 makes it COMPLETED with reason LEG_EXHAUSTED. After that the leg S1→S2 fails E5 forever, and with every other leg breached the slot reports NO_ACTIVE_SETUP with reason NO_ELIGIBLE_PAIR.

**Fixture vectors.** F-002 as above for TC-019, with the six transitions: selection, no change, promotion, replacement by P3, origin breach with re-selection, and exhaustion at the boundary and one tick either side. Add the mirrored DOWN-first fixture by reflecting every price through bar 46 to 250 − p. In the mirror the first leg is DOWN 150→100 and its exhaustion boundary is 100 − 130.9 = −30.9. After bar 46 the mirror uses a positive tail close of 0.01, which keeps the setup ACTIVE, so the mirror asserts that step 3 never fires for such a leg while every close stays positive. This sentence was corrected on 2026-12-08 after the independent review. The existing example in line 48 of the method document (UP 100→150, close 142, C = 120 gives X(1) = 170, close 100 invalidates) keeps its results.

**Old and new behaviour.**

| Bar | Narrow reading of today's rule | Generous reading of today's rule | Proposed rule |
|---:|---|---|---|
| 35 | F2 retained | F2 replaced by DOWN 150→120, a newer opposite leg | F2 retained |
| 42 | F2 retained, because 6 is not above 10 | Replaced by DOWN 140→110 | Replaced by DOWN 140→110 |
| Close ≥ 280.9 | Setup stays ACTIVE without limit | Setup stays ACTIVE without limit | COMPLETED |

Component label: anchor policy v2.

## 6. P0-QUANT-001 · Trend class depends on an active setup

**Current rule.** [ANALYSIS_METHODOLOGY.md](ANALYSIS_METHODOLOGY.md) lines 47 and 48:

> F = [s(C−active AB midpoint) + s(C−nearest zone center)]/2.
>
> Require all positively weighted components, weights nonnegative summing to one. Missing input → INSUFFICIENT_DATA, no score.

[FIBONACCI_METHODOLOGY.md](FIBONACCI_METHODOLOGY.md) line 29 sets the lookback at "20/60/200 daily, 13/26/52 weekly and 6/12/36 monthly".

**Problem.** Component F needs an active Fibonacci setup, so the trend class is withheld whenever the slot is empty. With the default monthly window the slot is empty most of the time (R1 measured 90–94%, the reference walks under the rule of §5 up to 88%), so the monthly class would read INSUFFICIENT_DATA although enough history exists.

**Options.**

| Option | Consequence |
|---|---|
| A. Define F when no setup is active: use the zone term alone, and renormalize the weights if neither term exists. Report "no active setup" separately from insufficient history | The class is available whenever structure, moving averages and momentum are. The monthly Fibonacci panel is still often empty, but nothing else depends on it |
| B. Keep F mandatory and widen the weekly and monthly windows, for example weekly 26/52/104 and monthly 12/36/60 | On the reference walks the default slot is still empty on 4–13% of weekly and 4–39% of monthly bars, and the class is blank on those bars. New window numbers have no supporting evidence |
| C. Keep today's rule | The monthly trend, and often the weekly, is unavailable most of the time under defaults |

**Recommendation.** Option A, the first alternative of the reviewer's proposed correction. The windows stay as documented. Their sparsity is recorded as a known limitation and measured by the property test below.

**Proposed rule (trend v2, part 1).**

1. f1 = s(C − AB midpoint) exists only while the slot holds an ACTIVE setup. The AB midpoint is (A + B) / 2.
2. f2 = s(C − nearest zone center) exists when at least one same-timeframe zone exists. Inside the nearest zone f2 = 0.
3. If both exist, F = (f1 + f2) / 2. If exactly one exists, F is that term. If neither exists, F is absent.
4. With F: score = 100 × (0.35 S + 0.25 A + 0.20 M + 0.20 F). Without F: score = 100 × (0.35 S + 0.25 A + 0.20 M) / 0.80.
5. If S, A or M is missing, the class is INSUFFICIENT_DATA and the output names the component with its required and available bar counts. A missing setup or zone never produces INSUFFICIENT_DATA.
6. Every output carries the basis of F: SETUP_AND_ZONE, ZONE_ONLY, SETUP_ONLY or NONE. With no setup it also carries the slot reason from §5.
7. Map the score to a class with the existing table and then apply the STRONG rule of §10.

**Worked example.** S = 1 (UP structure), A = 1, M = 0.

| Case | f1 | f2 | F | Score | Class |
|---|---:|---:|---:|---|---|
| Setup active, close below the midpoint and below the nearest zone (documented example) | −1 | −1 | −1 | 100 × (0.35 + 0.25 + 0 − 0.20) = 40 | BULLISH |
| No setup, close below the nearest zone | absent | −1 | −1 | 40 | BULLISH. Today: INSUFFICIENT_DATA |
| No setup, close inside the nearest zone | absent | 0 | 0 | 100 × 0.60 = 60 | STRONG_BULLISH, boundary case |
| No setup, close above the nearest zone | absent | +1 | +1 | 100 × 0.80 = 80 | STRONG_BULLISH |
| Setup active, close above the midpoint and below the nearest zone | +1 | −1 | 0 | 60 | STRONG_BULLISH |
| No setup and no zone | absent | absent | absent | 100 × 0.60 / 0.80 = 75 | STRONG_BULLISH |
| No setup and no zone, A = ½ | absent | absent | absent | 100 × 0.475 / 0.80 = 59.375 | BULLISH |

**Fixture vectors.** The seven rows above for TC-021. Availability property test: on the reference walks, for every completed bar of each timeframe and horizon on which S, A and M are available, the class is one of the five trend classes. The proposed pass mark is 100% of such bars, because the rule makes it true by construction and any shortfall is a defect. The test also reports, without a pass mark, the first bar with a class and the share of bars with an empty slot per timeframe.

**Old and new behaviour.** Rows 2 to 4, 6 and 7 are INSUFFICIENT_DATA today and a class under the proposal. Rows 1 and 5 do not change. Warm-up does not change: A needs 50 completed bars of the timeframe for EMA50 and M needs 34 for the MACD histogram, so a monthly class still needs at least 50 completed months of continuous history. Component label: trend v2.

## 7. P0-QUANT-005 · Scenario cards at price extremes, one horizon for all timeframes

**Current rule.** [MARKET_STRUCTURE_METHODOLOGY.md](MARKET_STRUCTURE_METHODOLOGY.md) lines 29 and 43:

> Require S<C<R. Missing bounds, unknown structure or missing eligible targets → show the affected card UNAVAILABLE with reason and no evaluable forecast.
>
> Evaluate for H=20 eligible scheduled daily sessions from issue (5/10/20/60 supported).

**Problem.** At a record close every swing, average, prior-period extreme and retracement lies below the price, so no resistance exists and all three cards are unavailable exactly when the trend is strongest. R1 §6.2 counted 95 such sessions among 2,337 in the supplied history. One horizon of 20 daily sessions for daily, weekly and monthly cards lets most higher-timeframe cards expire before they can activate.

**Options.**

| Option | Consequence |
|---|---|
| A. When exactly one bound is missing, use a documented projection: issue close ± 2 × ATR14 of the card's timeframe, labelled as a projection. Give the horizon a default per origin timeframe: 20, 60 and 60 daily sessions | Three cards also at record prices. Projected bounds and targets are marked and reported separately from technical levels |
| B. Accept unavailability at extremes and report it with a specific reason. Horizons as in A | Simplest. At new highs or lows the user sees no scenario at all |
| C. Keep today's rule | No scenarios in strong trends. Weekly and monthly cards mostly expire unactivated |

For the horizon the alternative is 20, 60 and 120. A value of 120 is not in the supported set. R1 §10 shows that 60 sessions already leaves 8 blocks in the test fold of a history of that length, below the 10-block minimum, so weekly and monthly outcomes will be reported without an interval, as P0-BACKTEST-003 expects. A horizon of 120 would halve the blocks again.

**Recommendation.** Option A with horizons 20, 60 and 60. This is the reviewer's first proposed correction. PLAN §13 asks for three scenarios and allows a target that references "an explicitly documented projection method".

**Proposed rule (scenario v2, part 1).**

1. Find the nearest strict SUPPORT and RESISTANCE zones as today. S is the support's lower edge and R the resistance's upper edge.
2. If exactly one bound is missing and ATR14 of the card's timeframe is positive at issue, project it: R = C + b × ATR14 or S = C − b × ATR14, with b = 2 by default. Freeze it at issue with basis PROJECTED and method ATR_PROJECTION. A projected S must be positive.
3. If both bounds are missing, or the projection cannot be computed, the cards are UNAVAILABLE with reason NO_TECHNICAL_BOUND. At most one bound of a card set is projected.
4. Require S < C < R as today. Activation, confirmation and invalidation predicates are unchanged and use the projected bound like any other.
5. Targets beyond a projected bound: use eligible technical levels beyond it when they exist. If none exists, add one projected target at the projected bound plus b × ATR14 in the card's direction (bullish: R + 2 × ATR14), with basis PROJECTED.
6. Every bound and target carries its basis, TECHNICAL or PROJECTED. The confidence text states when a bound is projected. Later evaluation reports projected and technical cards separately.
7. Default evaluation horizon by origin timeframe: daily 20, weekly 60 and monthly 60 eligible scheduled daily sessions from issue. The value is frozen per card and stays configurable within 5, 10, 20 and 60.
8. The minimum target distance of §13 applies at confirmation.

**Worked example · record close.** Daily card. Issue close C = 2000.00, above every earlier high. Daily ATR14 at issue = 20.00. Nearest support zone [1950.00, 1960.00], so S = 1950.00. No zone above the close.

- Projected bound: R = 2000.00 + 2 × 20.00 = 2040.00. Check 1950.00 < 2000.00 < 2040.00.
- Bullish continuation: activates on a close > 2040.00 and confirms on a second consecutive close > 2040.00. Invalidation from activation: Low ≤ 1950.00. No technical level lies above 2040.00, so the target is projected: 2040.00 + 2 × 20.00 = 2080.00.
- Bearish continuation: activates on a close < 1950.00 and confirms on a second consecutive close < 1950.00. Invalidation: High ≥ 2040.00. Targets are the technical levels below 1950.00 from the issue snapshot, here the zone edges 1920.00 and 1880.00.
- Sideways consolidation: two consecutive closes strictly inside (1950.00, 2040.00). Invalidation: Low ≤ 1950.00 or High ≥ 2040.00. Target: the midpoint (1950.00 + 2040.00) / 2 = 1995.00.
- Horizon: 20 daily sessions from issue.

Distance checks at confirmation, with daily ATR14 = 20.00 and a minimum of 0.5 × ATR = 10.00: bullish confirmed at close 2052.00 gives 2080.00 − 2052.00 = 28.00 = 1.4 ATR, eligible. Bearish confirmed at 1941.00 gives 21.00 = 1.05 ATR to 1920.00 and 61.00 = 3.05 ATR to 1880.00, both eligible. Sideways confirmed at 2004.00 gives 9.00 = 0.45 ATR to 1995.00, not eligible, so the card records NO_ELIGIBLE_TARGET. Sideways confirmed at 2012.00 gives 17.00 = 0.85 ATR, eligible, direction down.

**Fixture vectors.** The record-close fixture above for TC-022, its mirror at a record low (S = C − 2 × ATR14), a fixture with both bounds missing (UNAVAILABLE, NO_TECHNICAL_BOUND), and a table check of the default horizon per timeframe.

**Old and new behaviour.** Today all three cards of the example are UNAVAILABLE, because every card uses both S and R. Under the proposal three cards are issued and one bound and one target are marked PROJECTED. Daily cards keep 20 sessions. Weekly and monthly cards change from 20 to 60. Component label: scenario v2.

## 8. P0-TEST-001 · Pipeline-level prefix-equivalence test

**Current rule.** [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md) lists the only Phase 2 cases that touch the subject:

> TC-015 · Run all swing vectors and append future outside bars
>
> TC-023 · Repeat fixed inputs, perturb each parameter and compare independent fixtures

The look-ahead requirement NFR-PIT-001 is traced only to P03-T03 and TC-027 in the [traceability matrix](REQUIREMENTS_TRACEABILITY.md).

**Problem.** At the Phase 2 gate only swings are tested against later data. A leak of future data into zones, structure, trend or scenarios would be found one phase late, after storage has been built on it.

**Options.**

| Option | Consequence |
|---|---|
| A. Add one pipeline-level test over every Phase 2 output, with injected look-ahead mutations that must make it fail | Any stage that uses later data fails at the gate where it is delivered |
| B. Add a separate prefix test to each stage only | Stages pass alone, but a leak through the hand-over between stages, such as a weekly bar built from an unfinished week, can remain |
| C. Keep TC-015 and wait for TC-027 in Phase 3 | The finding stays open and C7 keeps Phase 2 blocked |

**Recommendation.** Option A, the reviewer's proposed correction. It is a specification. No test code is written here.

**Specification.**

1. Purpose. For every cutoff T, what the pipeline reports as known at T must not depend on any bar that became available after T.
2. Scope. Every pure Phase 2 output on 1D, 1W and 1M: indicator fields, crossing and alert events, swing candidates and confirmed swings, divergences, structure labels and break events, Fibonacci setups with their transitions and levels, zones, trend components with class and flags, and scenario cards with bounds, predicates, targets and eligibility.
3. Inputs. All synthetic.
   - Hand fixtures: B1 and B2 (§4), F-002 (§5), the record-close fixture (§7), the gap fixture (§14), and one fixture in which a bar becomes available two sessions late.
   - Seeded series: at least four series of 2,520 daily bars (120 months of 21 sessions) built as the reference walks, two without drift and two with +0.05% per day, stored as fixture files with their SHA-256. The calendar contains at least one verified closure and each series is also run once with one missing expected session.
4. Procedure for a cutoff T, with Friday and Monday as the example. Let T be the availability of Friday's daily bar, the last session of its week.
   - Run a: give the pipeline only the bars available at or before T. Record the output set O_prefix(T).
   - Append Monday's bar, and in the seeded series every later bar.
   - Run b: give the pipeline the extended history and ask what was known as of T. Record O_asof(T).
   - Assert O_prefix(T) = O_asof(T) for every field in item 6.
   - Also feed the same bars one at a time and assert that the state after Friday equals run a.
   - In this example the week that ends on Friday is complete, so its weekly bar is in both outputs. The week that contains Monday is not complete, so no weekly bar, indicator, swing, zone or card may reflect Monday.
5. Cutoffs. Every bar of each hand fixture. For each seeded series at least 200 cutoffs that include: every bar of the last 60, the bar before, at and after each of the first 20 swing confirmations, the last session of at least 20 weeks and 12 months and the session after each, the bar before, at and after the first valid index of each indicator, each setup transition and each card issue, and the bars around the gap and the closure.
6. Fields compared. Exact equality for statuses, classes, event types and order, bar references, availability and confirmation times, decimal levels, setup and card identifiers and reasons. M1 tolerance for floating statistics, and a boundary flip fails even inside tolerance. If the implementation uses surrogate identifiers that cannot be equal across runs, the test compares the canonical content key of each object and says so.
7. Injected look-ahead mutations. Each is applied alone through a test-only switch, and the test must fail under each. A mutation that survives is a defect of the test.
   - M-1 one-bar shift, once per stage: the stage sees bar T+1 while computing T. Stages are indicators, swings, structure, setups, zones, trend and cards.
   - M-2 early confirmation: a swing is reported as known at its extreme bar.
   - M-3 partial period: the weekly or monthly bar is built from an unfinished period.
   - M-4 late selection: anchor selection may use a swing confirmed after T.
   - M-5 wrong clock: the prefix is cut by session date instead of availability, on the late-availability fixture.
8. Pass rule. Zero differences without mutation, at least one difference under every mutation, the mutation switch absent from production configuration, and the run recorded with fixture hashes, counts of cutoffs and comparisons, and the command.
9. Placement. The harness runs at the gate of each task P02-T01 to P02-T04 for the stages delivered so far, and in full at the Phase 2 gate.

**Worked example.** Vector B1 of §4 with T = bar 6 as the Friday and bar 7 as the Monday. O_prefix(6): confirmed swings LOW 100 at bar 1 and HIGH 110 at bar 3, candidate LOW 100 at bar 5, nothing else. After bar 7 is appended, the full run also holds LOW 100 at bar 5 confirmed at bar 7. Asked as of bar 6 it must return exactly O_prefix(6): the low at bar 5 is still a candidate, not a confirmed swing. Under mutation M-2 the as-of answer already contains the confirmed low at bar 5, the two sets differ and the test fails as required.

**Proposed identifiers.**

| Test | Criterion | Operation | Required observation |
|---|---|---|---|
| TC-023b | AC-023b | Items 4 and 6 at every cutoff of every hand fixture | Zero differences |
| TC-023c | AC-023c | Items 4 to 6 on the seeded series for 1D, 1W and 1M, batch and bar by bar | Zero differences over at least 200 cutoffs per series |
| TC-023d | AC-023d | Mutations M-1 to M-5, one at a time | Every mutation produces at least one difference. With the switch removed the test passes |
| TC-023e | AC-023e | Gap, verified closure and late-availability fixtures | Outputs follow §14 and agree between the two runs at every cutoff |

TC-023a is reserved for the existing parent procedure. NFR-PIT-001 would gain P02-T04 and these cases beside P03-T03 and TC-027 when the matrix is revised.

**Old and new behaviour.** No calculation changes. The Phase 2 gate gains a mandatory test. Component label: none, test evidence only.

## 9. P0-QUANT-006 · Crossing rule at zero

**Current rule.** [ANALYSIS_METHODOLOGY.md](ANALYSIS_METHODOLOGY.md) line 23:

> Crossing up when previous spread ≤0 and current >0, down mirrored.

**Problem.** A spread that touches zero and turns back fires an event although the sign never changed, and a sequence can produce two events in the same direction with none between them. The same rule drives RSI 30/70 and MACD alerts.

**Options.** A: carry the last non-zero sign and emit only on a change of sign. B: keep the rule and remove duplicates afterwards, which still leaves the event after a touch. C: keep. **Recommendation:** A, the reviewer's proposed correction.

**Proposed rule (crossing v2).**

1. For each tracked spread keep one remembered sign per continuity segment, initially none.
2. On each bar take the sign of the spread from the stored values: +1, 0 or −1.
3. Sign 0: emit nothing and keep the remembered sign.
4. Non-zero sign with no remembered sign: remember it and emit nothing.
5. Non-zero sign equal to the remembered sign: emit nothing.
6. Non-zero sign opposite to the remembered sign: emit one event on this bar, UP when the new sign is +1 and DOWN when it is −1, then remember the new sign.
7. A continuity gap clears the remembered sign (§14).

**Worked example.** Spreads −1, 1, 0, 1. Bar 1: sign −1, nothing remembered, remember −1, no event. Bar 2: sign +1, opposite, emit UP, remember +1. Bar 3: sign 0, no event. Bar 4: sign +1, equal, no event. Result: one UP at bar 2. Today's rule also emits UP at bar 4.

**Fixture vectors** for TC-012, events as direction @ bar:

| Spreads | Today's rule | Proposed rule |
|---|---|---|
| −1, 1, 0, 1 | UP @2, UP @4 | UP @2 |
| 1, 0, 1 | UP @3 | none |
| −1, 0, 1 | UP @3 | UP @3 |
| 0, 0, 1 | UP @3 | none |
| 1, 0, −1 | DOWN @3 | DOWN @3 |
| 1, −1, 0, −1, 2 | DOWN @2, DOWN @4, UP @5 | DOWN @2, UP @5 |
| −1, 0, 0, −1 | DOWN @4 | none |
| 0, −2, 0, 3 | DOWN @2, UP @4 | UP @4 |

**Old and new behaviour.** The table above. Events always alternate. A series that starts at or on the line gives no event until the spread has been on one side and then on the other. Component label: crossing v2.

## 10. P0-QUANT-007 · STRONG class without structure, role of ADX

**Current rule.** [ANALYSIS_METHODOLOGY.md](ANALYSIS_METHODOLOGY.md) line 48 and the class table:

> Direction score = 100(0.35 S + 0.25 A + 0.20 M + 0.20 F). Strength score = absolute direction score. Publish ADX separately as directionless strength.

**Problem.** The score can reach 65 with S = 0, so STRONG_BULLISH can appear while the swing structure is a range, and BULLISH can appear with a DOWN structure. ADX is published but the document does not say what role it has.

**Options.**

| Option | Consequence |
|---|---|
| A. STRONG needs a structure of the same direction. A class against the structure keeps its class and gets a warning. ADX is a published qualifier and never changes class or score | One combination on each side moves from STRONG to plain. Labels agree with the structure field |
| B. A, and STRONG also needs ADX14 ≥ 25 | More conservative. An unvalidated threshold enters the class and ADX needs 28 bars |
| C. State that today's behaviour is intended | Labels a reader may find inconsistent |

**Recommendation.** Option A, the reviewer's proposed correction.

**Proposed rule (trend v2, part 2).**

1. Compute the score and the class from the table as in §6.
2. If the class is STRONG_BULLISH and S is not +1, publish BULLISH with flag STRONG_CAPPED_NO_STRUCTURE. If the class is STRONG_BEARISH and S is not −1, publish BEARISH with the same flag.
3. If the published class is BULLISH or STRONG_BULLISH while S = −1, or BEARISH or STRONG_BEARISH while S = +1, keep the class and add flag CLASS_AGAINST_STRUCTURE.
4. Publish ADX14 with a qualifier: TRENDING when ADX14 ≥ 25, NOT_TRENDING when below, UNAVAILABLE before bar 28. The value 25 is a conventional, unvalidated and configurable threshold.
5. ADX never changes the direction score, the strength score or the class.

**Worked example.** S = 0, A = 1, M = 1, F = 1: score = 100 × (0 + 0.25 + 0.20 + 0.20) = 65, table class STRONG_BULLISH, S is not +1, published class BULLISH with STRONG_CAPPED_NO_STRUCTURE. S = −1, A = 1, M = 1, F = 1: score = 100 × (−0.35 + 0.65) = 30, class BULLISH with CLASS_AGAINST_STRUCTURE.

**Fixture vectors** for TC-021. Enumerate S ∈ {−1, 0, 1} and A, M, F ∈ {−1, −½, 0, ½, 1}, 375 combinations:

| Class | Today | Proposed |
|---|---:|---:|
| STRONG_BULLISH | 26 | 25 |
| BULLISH | 100 | 101 |
| SIDEWAYS | 123 | 123 |
| BEARISH | 100 | 101 |
| STRONG_BEARISH | 26 | 25 |

Exactly two combinations are capped: (0, 1, 1, 1) at 65 and (0, −1, −1, −1) at −65. Exactly six carry CLASS_AGAINST_STRUCTURE: (−1, 1, ½, 1) at 20, (−1, 1, 1, ½) at 20, (−1, 1, 1, 1) at 30 and their mirrors. Boundary rows: (1, 1, 0, 0) gives exactly 60 and stays STRONG_BULLISH. (0, 0, 0, 1) gives exactly 20 and is BULLISH. Reversing ADX alone changes only the qualifier.

**Old and new behaviour.** The table above. Scores do not change. Component label: trend v2.

## 11. P0-QUANT-008 · Fixed-pivot alternation

**Current rule.** [SWING_DETECTION_METHODOLOGY.md](SWING_DETECTION_METHODOLOGY.md) line 15:

> For alternating-leg analysis consume in extreme order, accept first point, then only opposite types separated from last accepted extreme by at least m bars with the correct price direction. Record skipped IDs and reasons. Never replace the accepted point retrospectively.

**Problem.** When two pivot highs follow each other with no pivot low between them, the first stays accepted and the later, higher one is skipped. A leg can then start from a price that is not the extreme.

**Options.**

| Option | Consequence |
|---|---|
| A. Restrict fixed pivots to display. No alternating leg sequence is derived from them. Anchors, structure and divergence use ZigZag swings only | Simplest. The fixed-pivot detector stays available and its raw pivots stay immutable |
| B. Let a later, more extreme pivot of the same type open a new versioned leg while the raw pivot stays immutable | Pivot-based anchors become possible. More states and more fixtures for a detector that is not the default |
| C. Keep the rule and state the limitation | Legs from non-extreme prices remain possible |

**Recommendation.** Option A. The reviewer names both A and B as acceptable corrections. A is chosen because PLAN §9.4 makes the ATR ZigZag the default and nothing in V1 needs pivot-based legs.

**Proposed rule (fixed pivot v2).**

1. Raw fixed pivots are detected, confirmed after bar i + right and kept immutable exactly as today, including consecutive pivots of the same type.
2. No alternating leg sequence is derived from fixed pivots. The quoted sentences are removed.
3. Raw pivots are shown as chart markers and returned with detection method FIXED_PIVOT.
4. Fibonacci anchors, structure labels, break levels and divergences take ZigZag swings only. A configuration that names fixed pivots as their source is rejected with a typed configuration error.
5. Pivot-based legs, if wanted later, need Option B under a new method version.

**Worked example.** left = right = 1.

| Bar | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| High | 100 | 110 | 107 | 109 | 120 | 112 |
| Low | 95 | 104 | 105 | 106 | 111 | 107 |

Bar 2 is a pivot high (110 > 100 and 110 > 107), confirmed at bar 3. Bar 5 is a pivot high (120 > 109 and 120 > 112), confirmed at bar 6. No bar is a pivot low: 104, 105, 106 and 111 are each above the low before them. Today's rule accepts HIGH 110 and skips HIGH 120, so the next leg starts from 110. Under the proposal both raw pivots are published, no leg exists, and a request for pivot-based anchors is rejected.

**Fixture vectors.** The two-high table above for TC-015. The existing raw-pivot vectors in line 15 keep their results.

**Old and new behaviour.** Raw pivots do not change. The alternating sequence from fixed pivots no longer exists. Component label: fixed pivot v2.

## 12. P0-DOC-001 · Remaining method wording

**Current rule.** The finding lists rules that cannot be implemented without guessing. Three are settled by earlier sections:

| Quoted rule | File | Settled by |
|---|---|---|
| "price strictly beyond the last confirmed price in the intended direction" | [SWING_DETECTION_METHODOLOGY.md](SWING_DETECTION_METHODOLOGY.md) line 22 | Removed, §4 step 7 |
| "a newer B aligned to a newly confirmed opposite structure on that step" | [FIBONACCI_METHODOLOGY.md](FIBONACCI_METHODOLOGY.md) line 46 | Predicate P3, §5 |
| "Filter against known invalidations" | [FIBONACCI_METHODOLOGY.md](FIBONACCI_METHODOLOGY.md) line 29 | Eligibility E4 and E5, §5 |

Three remain and are treated below:

> Historical reaction seed = high or low of an isolated strict 2-left/2-right pivot whose close two bars later is at least one pivot ATR away inward. Require known confirmation.

([MARKET_STRUCTURE_METHODOLOGY.md](MARKET_STRUCTURE_METHODOLOGY.md) line 19)

> Count prior disjoint visits within the lookback: a contiguous sequence of bars intersecting the zone counts once if the first subsequent disjoint bar closes ≥τ outside either edge by cutoff.

([MARKET_STRUCTURE_METHODOLOGY.md](MARKET_STRUCTURE_METHODOLOGY.md) line 23)

> Compare price levels as decimals, convert finite statistical boundaries by round-trip text.

([ANALYSIS_METHODOLOGY.md](ANALYSIS_METHODOLOGY.md) line 13)

**Problem.** Each sentence packs several conditions into noun phrases with undefined words such as "isolated", "inward" and "round-trip text". Two implementers would build different rules and no fixture can be written for them.

**Options.** A: adopt the numbered steps and examples below. B: leave the sentences and let the implementer choose, recording each choice. **Recommendation:** A, the reviewer's proposed correction. These are definitions of rules that were never implemented, so no earlier behaviour exists to compare with.

**Proposed rule 12.1 · Historical reaction seed.**

1. Bar i is a high candidate when H[i] is strictly greater than H[i−2], H[i−1], H[i+1] and H[i+2]. It is a low candidate when L[i] is strictly smaller than the four neighbouring lows.
2. "Isolated": if bar i is both a high and a low candidate, discard both.
3. "Pivot ATR" is ATR14 at bar i. It must be positive.
4. "Inward": a high is a seed when C[i+2] ≤ H[i] − ATR14[i]. A low is a seed when C[i+2] ≥ L[i] + ATR14[i].
5. "Known confirmation": the seed is known when bar i+2 is available and is never used at an earlier cutoff.
6. The seed price is H[i] or L[i]. It belongs to the price-turn family.

Worked example: highs 100, 102, 108, 104, 103 at bars i−2 to i+2, ATR14[i] = 4. The pivot test passes (108 is above all four). The threshold is 108 − 4 = 104. With C[i+2] = 103.5 the bar is a seed at 108, known at bar i+2. With C[i+2] = 104 it is a seed (exactly one ATR). With C[i+2] = 104.5 it is not.

**Proposed rule 12.2 · Reaction count.**

1. Take the zone [lo, hi], the tolerance τ of the zone step and the bars of the lookback up to the cutoff, in order.
2. A bar intersects the zone when L ≤ hi and H ≥ lo.
3. A visit is a maximal run of consecutive intersecting bars.
4. A visit counts when the first bar after the run exists at or before the cutoff and its close is ≥ hi + τ or ≤ lo − τ.
5. The reaction count is the number of counted visits. It is descriptive and never changes an earlier event.

Worked example: zone [100, 102], τ = 2. Bars as (L, H, C):

| Bar | L, H, C | Intersects | Note |
|---|---|---|---|
| 1 | 104, 106, 105 | no | |
| 2 | 101, 105, 104 | yes | visit 1 |
| 3 | 99, 103, 100 | yes | visit 1 |
| 4 | 95, 98, 97 | no | First bar after visit 1. 97 ≤ 100 − 2 = 98, so visit 1 counts |
| 5 | 97, 99.5, 99 | no | |
| 6 | 99, 101, 100.5 | yes | visit 2 |
| 7 | 102.5, 105, 103 | no | First bar after visit 2. 103 is neither ≥ 104 nor ≤ 98, so visit 2 does not count |
| 8 | 101.5, 104, 103.5 | yes | visit 3, last bar at the cutoff, no bar after it, not counted |

Reaction count = 1.

**Proposed rule 12.3 · Statistical value in a price comparison.**

1. Compute the statistic, for example ATR14, in float64 with the pinned operation order.
2. Convert it to a decimal through the shortest decimal text that reads back as the same float64.
3. Build the boundary in exact decimal arithmetic from that decimal and the price.
4. Compare the decimal price with the decimal boundary, strictly or not as the rule states. Never round either side to the display scale.

Worked example: an ATR computed as 0.1 + 0.2 in float64 has the shortest text 0.30000000000000004. With k = 2 and a low of 100.00 the boundary is 100.00 + 2 × 0.30000000000000004 = 100.60000000000000008. A close of 100.60 does not satisfy C ≥ boundary, although both show as 100.60 at two decimals.

**Glossary proposals for the Phase 2 terms.** The Phase 1 terms are already defined in the [data dictionary](DATA_DICTIONARY.md).

| Term | Proposed meaning |
|---|---|
| Slot | The single place that holds at most one active automated Fibonacci setup for one lineage, timeframe, horizon and anchor strategy |
| Card | One conditional scenario for one timeframe and horizon with frozen bounds, predicates, targets and horizon |
| Bundle | All Phase 2 outputs for the three timeframes computed from one input prefix, cutoff, configuration and method version |
| Overlay | Optional display of zones from another timeframe on a chart. It never enters a score |
| Seed origin | The first bar of the continuity segment from which a recursive value was seeded |
| State origin | The first bar from which a stateful detector started: swing discovery, structure context, crossing sign and setup lifecycle |
| Lineage | The chain of outputs computed from one unbroken input history. A correction or a backfill starts a new lineage and never rewrites the old one |

Stream, branch, cohort and obligation belong to Phase 3 and Phase 4 and are left to those reviews. The storage rule "Encode absent dimensions of unique keys with explicit scope tokens or nonnullable digests" is not a method rule and is left to the pre-P03 review.

**Output schema and known limitations.** R3 asked that each method state both when it is revised. Proposed content:

| Method | Fields added by this proposal | Known limitations to state |
|---|---|---|
| Indicators and crossings | Remembered-sign state, seed origin | Recursive values depend on the seed origin. Averages and ADX lag. No event until the spread has been on both sides |
| Swings | Leg flag INVERTED, reason CONTINUITY_GAP on an invalidated candidate | Confirmation lags the extreme (median 3 bars on the reference walks, longest 27). With m ≥ 2 the true extreme can be excluded. Results differ from chart vendors |
| Fibonacci setups | State COMPLETED, end reasons, slot status NO_ACTIVE_SETUP with reason and excluded candidates | Setups are sparse on weekly and monthly windows. A large DOWN leg cannot be exhausted. An incumbent can outlive the window |
| Zones | Reaction seed and count as defined in 12.1 and 12.2 | Counts are descriptive. Family strength is not statistical independence |
| Trend | Basis of F, flags STRONG_CAPPED_NO_STRUCTURE and CLASS_AGAINST_STRUCTURE, ADX qualifier | Heuristic score, not a probability. Weights and thresholds unvalidated. A monthly class needs 50 completed months |
| Scenarios | Basis TECHNICAL or PROJECTED per bound and target, distance fields of §13, horizon per timeframe | A projected bound is an ATR distance, not a technical level. Daily bars cannot show the path inside a bar |

**Fixture vectors.** The examples of 12.1 and 12.2 for TC-020 and of 12.3 for TC-023a.

**Old and new behaviour.** Definitions only. Component label: zones v2 for 12.1 and 12.2, contract text for 12.3.

## 13. P0-BACKTEST-001 (part) · Minimum target distance

**Current rule.** [MARKET_STRUCTURE_METHODOLOGY.md](MARKET_STRUCTURE_METHODOLOGY.md) line 37:

> At confirmation skip directional levels already at or behind close, and suppress an equal midpoint. Preserve skipped levels as ineligible.

**Problem.** A level one tick ahead of the close is an eligible target, and it will almost always be touched. Hit rates would then reflect closeness, not analysis.

**Options.** R1, finding P0-BACKTEST-001, measured how often a driftless synthetic walk touches a target within 20 sessions. Those figures show what pure chance gives at each distance:

| Minimum distance | Chance touch rate at that distance (R1) | Consequence |
|---|---:|---|
| 0.25 × ATR | 92.1% | Few targets removed. Near targets still dominate |
| 0.5 × ATR | 85.6% | Equal to the zone tolerance τ: a nearer target lies inside what the system treats as the same zone as the close |
| 1.0 × ATR | 74.1% | Equal to the fixed baseline distance in line 31 of the [backtest design](BACKTESTING_METHODOLOGY.md). More cards end with no eligible target |

**Recommendation.** 0.5 × ATR, configurable. This implements the part of the reviewer's correction that is due before Phase 2: a configurable minimum and the recorded distance at arming. Distance bands and the distance-matched baseline remain Phase 4 work.

**Proposed rule (scenario v2, part 2).**

1. At confirmation, which is when targets are armed, take the confirmation close and the daily ATR14 of the confirmation bar. It must be positive.
2. For every ordered target T record distance_quote = abs(T − close), distance_atr = distance_quote / ATR14, the ATR14 value used and the minimum in force.
3. A target at or behind the close is INELIGIBLE_BEHIND_CLOSE, as today.
4. A target with distance_atr below the minimum (default 0.5) is INELIGIBLE_BELOW_MIN_DISTANCE. A distance exactly equal to the minimum is eligible.
5. If ATR14 is missing or zero, every target is INELIGIBLE_NO_ATR.
6. Ineligible targets are kept with their reason and are never scored. If none remains the card records NO_ELIGIBLE_TARGET, as today.
7. The rule applies to directional targets, to the sideways midpoint and to projected targets alike.

**Worked example.** Bullish card with S = 90 and R = 110. Closes 111 and 112 confirm, so the confirmation close is 112. Daily ATR14 = 4, minimum = 0.5 × 4 = 2.

| Target | Distance in quote units | Distance in ATR | Result |
|---:|---:|---:|---|
| 111 | behind the close | — | INELIGIBLE_BEHIND_CLOSE |
| 113 | 1 | 0.25 | INELIGIBLE_BELOW_MIN_DISTANCE |
| 114 | 2 | 0.5 | Eligible, boundary case. First eligible target |
| 120 | 8 | 2.0 | Eligible |

**Fixture vectors.** The table above and the three distance checks of §7 for TC-022.

**Old and new behaviour.** Today 113 is the first eligible target. Under the proposal it is recorded as ineligible and 114 is first. Every target gains recorded distance fields. Component label: scenario v2.

## 14. Gap rule · A missing expected session

**Current rule.** [ANALYSIS_METHODOLOGY.md](ANALYSIS_METHODOLOGY.md) line 9:

> A known missing expected bar breaks continuity. Restart recursive seeds, windows, swing discovery and structural context after the gap, suspend dependent active setups and mark crossing evaluations unresolved. Backfill creates a separate replay. A verified holiday does not break continuity.

[FIBONACCI_METHODOLOGY.md](FIBONACCI_METHODOLOGY.md) line 46 adds "Gaps suspend use, require a fresh continuity segment and never erase prior events", and [MARKET_STRUCTURE_METHODOLOGY.md](MARKET_STRUCTURE_METHODOLOGY.md) line 43 adds "A missing expected bar censors unresolved outcomes".

**Problem.** The rule is spread over three documents and does not say what "suspend" means for a setup or what each output shows after the gap. The owner asked for it to be stated in full, because its cost is large: one missing day blanks long averages for months.

**Options.**

| Option | Consequence |
|---|---|
| A. Strict restart, today's rule stated in full | Nothing is guessed. After a gap SMA200 needs 200 new sessions. A week or month with a missing day never completes, so weekly and monthly calculations restart too. The remedy is to import the missing day or to record a real market closure in the calendar |
| B. Bridge the hole and flag every affected value | Outputs stay available. Values differ from a complete history in a way no user can see from the number, results change again when the day arrives, and the project rule against silent gap filling in [AGENTS.md](../AGENTS.md) is strained |

**Recommendation.** Option A. It is the current M1 rule and Phase 1 already finalizes weekly and monthly bars this way. The proposal only makes it explicit.

**Proposed rule (M2 gap rule).**

1. A gap exists when an expected session of the series' session profile has no eligible completed bar at the cutoff: missing, partial only, withdrawn or rejected. A closure listed in the profile is not expected and is not a gap. On 1W and 1M a period with a missing expected session never becomes final, so that period is a gap on that timeframe.
2. A continuity segment is a maximal run of expected sessions that all have eligible bars. Bar counts restart at 1 in each segment.
3. Indicators. Every window and recursion restarts in the new segment. First-valid indices apply inside the segment. Until then the value is NULL with status INSUFFICIENT_DATA, reason CONTINUITY_GAP and the required and available counts. Values of the earlier segment stay as computed.
4. Crossings. The remembered sign is cleared. No event may pair a spread before the gap with one after it.
5. Swings. Confirmed swings before the gap stay CONFIRMED facts and are never removed or moved. The pending candidate becomes INVALIDATED with reason CONTINUITY_GAP. Discovery restarts without a direction in the new segment. No leg spans a gap.
6. Divergences and structure. No divergence compares swings across a gap. The structure context restarts as UNKNOWN, and a break attempt in progress is cancelled with reason CONTINUITY_GAP.
7. Fibonacci setup. "Suspend" is defined as an end: the incumbent becomes INVALIDATED with reason CONTINUITY_GAP on the first bar after the gap. Its history and levels remain readable. The slot reports NO_ACTIVE_SETUP with reason CONTINUITY_GAP until a leg of the new segment is eligible.
8. Zones, trend and cards. Zones are rebuilt from evidence of the current segment. A prior week, month or year with a gap supplies no extreme. The trend class is INSUFFICIENT_DATA with reason CONTINUITY_GAP until S, A and M are available again. Unresolved targets and cards already issued are censored, as today, and earlier hits are kept.
9. Repair. When the missing bar is imported later, or the calendar is corrected, analysis at later cutoffs runs on the repaired history as a separate replay. Outputs published before the repair are not rewritten.

**Worked example.** Eight expected sessions, session 5 missing. Closes 10, 12, 14, 16, missing, 20, 22, 24. SMA3:

| Session | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| Close | 10 | 12 | 14 | 16 | missing | 20 | 22 | 24 |
| Bar number in its segment | 1 | 2 | 3 | 4 | — | 1 | 2 | 3 |
| SMA3 under the gap rule | — | — | (10+12+14)/3 = 12 | (12+14+16)/3 = 14 | — | NULL, 1 of 3 | NULL, 2 of 3 | (20+22+24)/3 = 22 |
| SMA3 if session 5 is a verified closure | — | — | 12 | 14 | not expected | (14+16+20)/3 = 50/3 ≈ 16.666667 | (16+20+22)/3 = 58/3 ≈ 19.333333 | 22 |

The two lower rows use the same prices. Only the calendar status of session 5 differs. Option B would publish the values of the last row for a missing day, with a flag. If the spread of a tracked pair is −1 at session 4 and +1 at session 6, no UP event is emitted: the sign is cleared at the gap and session 6 only sets it.

**Fixture vectors.** The table above for TC-012, the crossing case for TC-012, a ZigZag candidate pending at session 4 that becomes INVALIDATED for TC-015, and an active setup that ends with CONTINUITY_GAP for TC-019. All four also run under TC-023e.

**Old and new behaviour.** No change of behaviour is intended. Two points that were open become fixed: a setup ends at a gap and does not resume, and every blank output names the gap as its reason. Component label: contract M2 text.

## 15. Proposed test identifiers and fixture register

Suffixes follow the convention of the Phase 1 checklist: a child expands the case of the same number. All of them were added to the [acceptance register](ACCEPTANCE_CRITERIA.md) on 2026-12-07 with their required observations.

| Proposed test | Fixture or operation | Section |
|---|---|---|
| TC-012a | Crossing sequences, eight rows | §9 |
| TC-012b | SMA3 around a missing session and a verified closure, cleared crossing sign | §14 |
| TC-013a | A1 Wilder RSI3, three updates after the seed | §3 |
| TC-013b | A3 MACD 2/3/2 | §3 |
| TC-013c | Wrong variants: rolling-mean RSI and EMA-factor RSI fail at bar 5 of A1 | §3 |
| TC-014a | A2 ATR, DI, DX and ADX with n = 3 | §3 |
| TC-014b | Wrong variants: EMA-factor ATR and outside-bar DM fail at bar 5 of A2 | §3 |
| TC-015a | B1 under zigzag v2 for m = 1 and 2, with pending candidate | §4 |
| TC-015b | B2 under zigzag v2 for m = 1 and m = 2, with the INVERTED flag | §4 |
| TC-015c | Two consecutive fixed-pivot highs, no leg derived, pivot-based anchors rejected | §11 |
| TC-015d | Pending candidate invalidated by a gap, discovery restarts | §14 |
| TC-018a | A4 exact decimals at two-decimal quotes | §3 |
| TC-019a | F-002 lifecycle with six transitions and its mirror | §5 |
| TC-019b | Setup ended by a gap, slot reason CONTINUITY_GAP | §14 |
| TC-019c | Property test on the reference walks: slot empty share and incumbent age against owner-approved bounds | §5, §16 |
| TC-020a | Reaction seed, three closes | §12 |
| TC-020b | Reaction count, eight bars | §12 |
| TC-021a | F without a setup, seven rows | §6 |
| TC-021b | Lattice of 375 combinations, cap and warning flags, ADX qualifier | §10 |
| TC-021c | Availability property test | §6 |
| TC-022a | Record-close cards, mirror and both-missing case | §7 |
| TC-022b | Default horizon per origin timeframe | §7 |
| TC-022c | Minimum target distance at arming | §13 |
| TC-023a | Existing parent procedure, with the decimal boundary example | §12 |
| TC-023b to TC-023e | Pipeline prefix equivalence and mutations | §8 |

## 16. Who decides, what to recompute, what was not verified

### Decisions that need the owner

| # | Decision | Recommendation |
|---|---|---|
| O1 | Gap rule (§14) | Strict restart. No calculation across a missing day |
| O2 | Fibonacci replacement policy (§5) | Option B. Approve COMPLETED as a sixth lifecycle state, which refines PLAN §10.4 |
| O3 | Age limit for the Fibonacci grid (§5, variant) | Do not add it now. Add it only if a grid older than its window is unacceptable |
| O4 | Trend label without a setup (§6) | Use the zone term alone. Keep the documented windows and accept sparse weekly and monthly setups as a stated limitation |
| O5 | STRONG label (§10) | Require a structure of the same direction. ADX is a qualifier only |
| O6 | Cards at record prices and card horizons (§7) | Labelled 2 × ATR projection. Horizons 20, 60 and 60 daily sessions |
| O7 | Minimum target distance (§13) | 0.5 × daily ATR14 at confirmation |
| O8 | Pass marks for the property tests (§5, §6) | Trend class: available on 100% of bars where S, A and M exist. Setup slot on the reference walks at the daily medium window: empty on at most 10% of bars, median age at most 60 bars, 90th percentile at most 180 bars. Weekly and monthly: reported, no pass mark. Approve the slot bounds only after the independent reviewer has re-measured them |

The owner's reply of 2026-12-07, which selects the recommended option for O1 to O8, is quoted in "Owner response" near the top of this document. It still has to be recorded as the D07 disposition in the [decision log](DECISIONS.md) and the gate ledger in [Progress](PROGRESS.md) by an authorized documentation task. This document does not edit either file.

### Technical defaults the reviewer can confirm

1. Adopt fixtures A1 to A4 and the three wrong variants (§3).
2. ZigZag search from the bar after the extreme, spacing as an acceptance test, "strictly beyond" clause removed, default m = 1, INVERTED flag for m ≥ 2 (§4).
3. Exhaustion multiple q equal to the largest enabled extension ratio, 2.618, and re-selection on the same step after an end state (§5).
4. Swing shape defined from the two latest highs and lows, used by P3 as a state and not as an event (§5).
5. Renormalization by 0.80 when neither term of F exists (§6).
6. Projection multiple 2 for a missing bound and for a projected target, and at most one projected bound per card set (§7).
7. Sign-carrying crossing rule (§9).
8. ADX qualifier threshold 25 (§10).
9. Fixed pivots for display only (§11).
10. Wording and glossary of §12.
11. The prefix-equivalence specification and the identifiers of §8 and §15.

### What an independent reviewer should recompute

1. Every table of §3 from the M1 prose definitions, in exact arithmetic, and the stated failing bar of each wrong variant.
2. B1 and B2 under the proposed ZigZag for m = 1 and m = 2 by hand, the pending candidates, and prefix equivalence on every prefix. State the result the reviewer intended for B2 with m = 2.
3. Fixture F-002 by a second, independent implementation of the anchor policy, including the tie at bar 42, the re-selection at bar 46 and the boundary at 280.9. R1 requires two implementations that select the same setups.
4. The simulation figures of §4 and §5 on the reviewer's own generator and seeds, before the owner approves any bound in O8. Include the age-limit variant.
5. The lattice counts of §10 and the scores of §6.
6. The record-close fixture and the distance checks of §7 and §13.
7. The crossing table of §9, the reaction examples of §12 and the decimal example of 12.3.
8. Whether the triggers of §5 step 4 and the structure state TRANSITION interact with P3 in a way the examples do not cover.
9. Whether COMPLETED and the reason codes can be carried by the planned Phase 3 tables without contradicting the [data dictionary](DATA_DICTIONARY.md).

### What could not be verified here

- No real data was used. Nothing in this document shows that any rule has predictive value for gold. The count of record closes in §7 is quoted from R1 and was not recomputed.
- The simulation is the author's own throwaway reading of the proposed rules on random walks. As a check, the two readings of today's rule were also run with the documented ZigZag on six series: the generous reading left the daily medium slot empty on 28–32% of bars, where R1 reports 31%, and the monthly short slot on 92–100%, where R1 reports 99–100%. The sticky reading depends strongly on the path and varied more widely than R1's range. The simulation triggered selection on swing confirmations and end states only, not on structure breaks.
- The trend-class availability of §6 is argued from the rule and was not simulated, because that needs the complete engine.
- The ZigZag worked examples use percent mode. ATR mode was exercised only in the simulation.
- F-002 is a selection-level fixture. Its swings and ATR values are inputs and were not regenerated from OHLC bars.
- The reviewer's intended output for B2 with m = 2 is unknown. Under the proposed rule the recorded high is 99 at bar 3.
- The structure break rules (BOS, CHoCH, failed breakout) and the divergence rule were not changed and were not re-examined.
- The proposed identifiers were checked against the acceptance register as committed at `c681331`. Other sessions have uncommitted edits to the review register, the decision log and Progress, which may change after this document.
- This file is not yet linked from the [documentation index](INDEX.md), because no other file may be edited by this task.

### Follow-up work this document does not do

The six method documents were revised and the acceptance register and traceability matrix were extended on 2026-12-07, see the records near the top. Recording the D07 disposition and the PLAN §10.4 refinement, linking this file from the index, completing the Phase 2 acceptance expansion and updating the review register are separate tasks. Each needs the owner's authorization, and the status of every finding remains OPEN until the implementer submits evidence and an independent reviewer verifies it under [reviewer.md](../reviewer.md).
