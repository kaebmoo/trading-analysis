# Acceptance cases and independent review

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

Observable pass conditions for the [matrix](REQUIREMENTS_TRACEABILITY.md). Planning checks are distinct from implementation tests and formal approvals.

## G0 independent checklist

Reviewer reads the [original brief](PHASE_0_BRIEF.md), PLAN §§1–31 and [reviewer instructions](../reviewer.md). Verify the brief's SHA-256 against the index and revisit TC-002. Record evidence, scope and outstanding objections in docs/REVIEW_REPORT.md. This is a reusable checklist. [Progress](PROGRESS.md) records the owner's G0 approval for Phase 0 only and the R5 evidence.

- [ ] Verify original inventory and hashes, environment limits, file counts, latest record, source mapping, gaps and licensing hold.
- [ ] Cross-check V1 scope and all future milestones against PLAN and the brief. Confirm no implementation, infrastructure or authorization drift.
- [ ] Walk nine diagrams, service/CLI/API/UI boundaries, storage keys, retention, revision visibility, correction and crash recovery.
- [ ] Recalculate both Fibonacci directions, indicator seeds, confirmed pivots and ZigZags, structure, confluence, trend and scenario fixtures independently.
- [ ] Walk December example, target ambiguity and delayed batch, split purging, labels and every denominator. Verify immutable history and prefix equivalence specifications.
- [ ] Review security, AI evidence, operations, backup, licensing and conditional provider verification.
- [ ] Verify every matrix join, dependency, measurable criterion, task status, gate, ADR, risk owner, future compatibility rule and agent handoff.
- [ ] Resolve critical/high findings, recheck evidence and record any accepted lower findings with owners. Obtain explicit owner approval before Phase 1.

## Case register

Use [Testing strategy](TESTING_STRATEGY.md) for execution, fixture and evidence rules. For each row exercise every enumerated item of the referenced design, including negative cases. No future test has run.

| Test | Procedure | Criterion | Required result |
|---|---|---|---|
|TC-001|Re-read inventory, checksums, CSV profile and primary sources|AC-001|All four original hashes unchanged, counts reconcile and rights limits recorded|
|TC-002|Walk designs against brief §§5–14 and master outline|AC-002|Nine diagrams, formula fixtures, revision lifecycle and four future gates present|
|TC-003|Validate links, matrix joins, task order and working tree|AC-003|Zero orphan IDs or broken local links. Documentation-only initial submission with gate unsigned. On recheck, reconcile any configuration exception and gate scope with explicit owner records|
|TC-004|Install clean ARM and CI environments, disable network after install, omit TA-Lib|AC-004|Document compatibility, safe defaults, ignore private files and complete offline smoke|
|TC-005|Seed two synthetic feeds with same ticker and different bases|AC-005|No cross-feed lookup or futures substitution, unsupported profile rejected|
|TC-006|Migrate empty and populated SQLite and PostgreSQL, inject bad links and rollback|AC-006|Equivalent round trips, constraints enforced, no partial commits. Repeat at every schema change|
|TC-007|Feed BOM, descending rows, K/M, blanks, invalid dates, duplicate/conflicting keys, imbalanced OHLC|AC-007|Exact partitions and first/last timestamps, invalid rows rejected, NULL volume preserved|
|TC-008|Import twice, add overlap, authorized correction, withdrawal, stale retry and crash|AC-008|Zero duplicate facts, prior cutoff unchanged, stale row cannot revert, withdrawal blocks resurrection|
|TC-009|Hand aggregate data-source fixture, partial first/last periods, DST, holiday, missing interior|AC-009|Exact OHLCV and finality, no interpolation, no fabricated intraday|
|TC-010|Exercise same contract, timeout, 429, stale and malformed response|AC-010|Bounded retries, quota respected, explicit error, approved external feed tested or blocker logged|
|TC-011|Attempt unapproved storage, backup, report, API, LLM and Telegram use|AC-011|Deny each operation, audit reason, permit only authorized destinations|
|TC-012|Run MA vectors and exact-boundary crosses at all periods|AC-012|Values and event times match M1, absent pair gives no event|
|TC-013|Run momentum vectors, flat and short series|AC-013|Match seeds, first-valid indices and zero cases|
|TC-014|Run volatility vectors, equal DM, zero denominators and missing volume|AC-014|Match M1, volume absence has zero effect on price outputs|
|TC-015|Run all swing vectors and append future outside bars|AC-015|Exact candidate transitions, spacing, timestamps and unchanged confirmed IDs|
|TC-016|Apply bullish and mirrored bearish fixtures with late confirmations|AC-016|One event at knowledge time, none before or on missing/equal input|
|TC-017|Replay penetration, buffer, streak, failure and reset vectors|AC-017|Exact event order, no premature confirmed break|
|TC-018|Evaluate both hand tables, all endpoints, invalid ABC and optional ratio|AC-018|Exact decimals and orientation, invalid cases rejected, preview excluded|
|TC-019|Replay flat update, better pair, new C, origin breach and manual preview|AC-019|Stable incumbent or linked successor per rule, automated slot unaffected by manual input|
|TC-020|Use chain, duplicate-family, prior-period and incomplete-period fixtures|AC-020|Exact bounds, distances, families, classification and counts, no future evidence|
|TC-021|Boundary tests and opposite daily/weekly, monthly short history|AC-021|No forced agreement, ADX directionless, unavailable mandatory fields suppress score|
|TC-022|Generate directional, midpoint and missing-zone cards|AC-022|Every target has derivation, missing conditions labeled, zero invented probabilities|
|TC-023|Repeat fixed inputs, perturb each parameter and compare independent fixtures|AC-023|Equivalent semantic results, version/config lineage and M1 tolerances satisfied|
|TC-024|Recompute from pinned inputs, attempt SQL mutation and concurrent publish|AC-024|One head, original digest unchanged, every result resolves to revisions|
|TC-025|Replay same-bar conflict, gap, expiry, delayed upload and supersession|AC-025|All six target states exercised, no pre-arm hit, ambiguity preserved|
|TC-026|Append multi-session batch, correction, no-op and crash before/after commit|AC-026|All earlier obligations assessed, reasons and both IDs returned, no duplicate forecast|
|TC-027|Compare truncated T with full series queried at T, including correction and late confirmation|AC-027|Identical semantic outputs on pinned vintage, no future evidence, sealed digest unchanged|
|TC-028|Step daily through vintage changes and incomplete higher periods|AC-028|Live pointer unchanged, replay agrees with sequential prefix oracle|
|TC-029|Hand tally ledger and zero cohorts at H=5,10,20,60|AC-029|Exact populations and bounds, unavailable statistics NULL, no strategy returns|
|TC-030|Inject label overlap and future preprocessing, rerun same seed|AC-030|Leakage rejected, paired results and all configurations reproducible|
|TC-031|Validate every read and registry route in API design against OpenAPI|AC-031|Schemas, filters, paging, cutoff, status and error bodies match, past reads never publish|
|TC-032|Duplicate keys, change body, poll, fail and restart workers|AC-032|202 jobs recover once, collision 409, scope enforced, manual actions isolated|
|TC-033|Run every negative case in Security with sentinel secrets|AC-033|All unauthorized actions denied, no secret leakage or unsafe file access|
|TC-034|Exercise controls and each overlay on partial and historical data|AC-034|UI matches API, candidates distinct, automatic history unchanged after manual preview|
|TC-035|Exercise all page rows in API design with success, empty and failure responses|AC-035|As-of, preview/commit, outcomes, evidence and exports work without local calculations|
|TC-036|Run six prompt types with hallucinated value, wrong unit, injection and unavailable provider|AC-036|All invalid claims rejected, deterministic fallback with provenance|
|TC-037|Exercise Thai and English UI/API against contradictory evidence and no key|AC-037|Every statement resolves to authorized evidence, missing context disclosed|
|TC-038|Render locale × format × report kinds from saved snapshots and narrative|AC-038|All required sections/IDs retained, repeated stored export digest equal, UTF-8 valid|
|TC-039|Simulate weekends, late sessions, retries, two workers and restart|AC-039|One eligible occurrence, no unchanged-data analysis, correct Bangkok display|
|TC-040|Mock all commands/events, denied chat, replay and uncertain send|AC-040|No unauthorized response or duplicate intent, unknown send never auto-retried|
|TC-041|Run every documented command with valid, invalid and unavailable inputs|AC-041|Results agree with API or direct service, exit codes match contract|
|TC-042|Fresh install, deploy, inject crash, backup and restore|AC-042|Digests and FKs survive, workers fenced, probes accurate, recovery targets measured|
|TC-043|Run observability benchmark and quota tests|AC-043|Meet approved read/update budgets and lose zero accepted jobs|
|TC-044|Run full suites on both stores and test CI failure propagation|AC-044|Pass required suites, block critical/high findings, archive results and skips|
|TC-045|Execute G1 checklist in Acceptance criteria|AC-045|All ten outputs and six incremental assertions verified on permitted data, differences reconciled|
|TC-046|Independent operator follows guide and audits final deliverable list|AC-046|All §29 deliverables accounted for, limitations, live checks and debt explicit|
|TC-047|Review package dependencies, permissions, routes and release manifest|AC-047|Zero trading/execution, MCP or future-domain implementation, no duplicate numerical engines|

## Phase 1 acceptance checklist · C3–C5 proposal

Each suffix expands the TC and AC of the same number. For example TC-007f has criterion AC-007f under TC-007/AC-007. Check each enumerated variant separately and retain one result per variant. The parent passes only when every applicable child passes. A conditional integration requires a recorded disposition. These are future implementation tests with synthetic inputs.

The [Phase 1 verification report](PHASE_1_VERIFICATION_REPORT.md) records the reviewer-observed result for each test ID and its limits.

| Test | Criterion | Input or operation | Required observation |
|---|---|---|---|
| TC-004a | AC-004a | Clean install on local ARM and target CI | D15 Python 3.12 trial recorded. Pin exact passing runtime and dependencies. Two clean lock installs resolve identical direct versions with zero unused direct dependencies. Defer SciPy until a phase uses it. Core imports succeed without TA-Lib |
| TC-004b | AC-004b | TC-004 privacy probe set | git check-ignore matches raw, processed, exports, loose data CSV, reports, .private/audit/rights.jsonl, private notes under .private/, both original restricted reports, databases and SQLite sidecars, .env variants, .venv, __pycache__ and .DS_Store. Root .env.example, data/samples/synthetic.csv, tests/fixtures/example.csv and redacted reviews eligible |
| TC-004c | AC-004c | Offline settings with all optional credentials missing | SQLite and synthetic CSV enabled, external connections disabled. Zero secrets in placeholders. Unknown keys and invalid limits fail validation |
| TC-004d | AC-004d | CI negative control | Unit and regression suites, migration checks, Ruff, mypy, secret and dependency scans run. An injected failure produces a failing job. Remove mutation and require green checks |
| TC-004e | AC-004e | Run db migrate twice against temporary local SQLite | Exit 0 twice. Schema and data identical on second run. Offline smoke extends through TC-007i and TC-010f at phase exit |
| TC-005a | AC-005a | Resolve two synthetic feeds for XAU/USD with different quote bases | Distinct series IDs. Ambiguous lookups, futures substitution, unknown symbol, wrong units and inactive instrument rejected. Metadata exposes symbol, source, capabilities, volume kind and series profile |
| TC-005b | AC-005b | Resolve one ordinary, one shortened, one closed and one DST transition session | Expected opens/ends equal fixture UTC instants. Reject a nonexistent or ambiguous local boundary without explicit resolution. Missing profile never certifies finality |
| TC-006a | AC-006a | Reflect fresh and upgraded SQLite and PostgreSQL at each milestone | Exactly 3 application tables after T01, 7 after T02 and through T04. Exclude Alembic's internal version table. Zero differences in names, types, nullable flags, PK/FK/U groups and required indexes against the C3 dictionary. Zero physical aggregate_inputs tables |
| TC-006b | AC-006b | Constraint probes and rollback rehearsal | Both engines reject duplicate keys, broken FK and parent deletion. Exact round trip at Decimal and timestamp bounds, reject excess precision. Abort one migration and demonstrate rollback or restore with original digest and zero partial application rows |
| TC-007a | AC-007a | Header mapping, UTF-8 BOM, quoted thousands, decimals, dates and descending records | Date format explicit. Price/Close → close, Open/High/Low mapped exactly. Vol./Volume blank → NULL, 1.2K → 1200, 2M → 2000000. Signed Change % kept as percentage points when permitted. Return ascending records |
| TC-007b | AC-007b | Hostile or invalid file | Reject ambiguous aliases, malformed CSV, disallowed path, invalid encoding, header-only and size/row limit +1 with typed errors and zero market writes. A valid file at each configured limit passes |
| TC-007c | AC-007c | Mutate one field per fixture | Quarantine or reject invalid date, thousands grouping, nonnumeric, nonfinite, blank OHLC, nonpositive spot, negative volume, H below any of O/C/L or L above any of O/C/H. One rejected row per mutation. Zero-range valid row retained with warning where profile permits |
| TC-007d | AC-007d | Within-file duplicates and conflicting keys | Three identical rows give one valid and two duplicates. Two distinct rows sharing a key reject every occurrence, including repeated copies. A different source never updates that key |
| TC-007e | AC-007e | Expected sessions and anomalies | Closed day outside expected set, early close, current partial, late/missing interior and unexpected row each receive correct classification. Zero fabricated bars. Missing scheduled label breaks continuity |
| TC-007f | AC-007f | N5 frozen clock at S, E and B = E + grace | R before S quarantines. Receipt before B gives PARTIAL for an otherwise valid row. X before B with R after B still gives PARTIAL. At X = R = B, a trusted fresh capture gives FINAL. Future X rejected. No partial in a completed-bar query |
| TC-007g | AC-007g | Later row and explicit finality | A valid later row starting at B can witness an earlier label only under a trusted refresh guarantee. Untrusted, future, rejected and spliced rows cannot witness. An explicit partial vetoes finality. Missing close evidence on the newest row gives PARTIAL |
| TC-007h | AC-007h | Eight-record receipt fixture below | Match all row counts, accepted range, source basename, independently hashed bytes, warnings and rejected locations. Preview writes zero market rows. Reject a commit after the preview generation changes |
| TC-007i | AC-007i | Local data import with synthetic CSV and no network | Exit 0 with the TC-007h receipt. Invalid header exits 2. Denied input exits 3. Zero adapter calls or writes outside the requested series |
| TC-008a | AC-008a | N5 identical bytes after close and fresh confirmation | Pre-close export uploaded late → one PARTIAL. Retry same evidence after B → zero new revisions. Fresh post-B attestation with identical values → one FINAL successor. Retry that attestation → zero new writes. Earlier cutoff remains partial |
| TC-008b | AC-008b | Overlapping files, corrections and stale retries | One new key inserts once, identical overlap adds zero revisions. Authorized A→B→A creates versions 1, 2, 3 with predecessor links. A stale file cannot undo B. Distinct unchanged evidence attaches to the current revision |
| TC-008c | AC-008c | Withdrawal, partial reopening and authoritative restoration | Newest eligible withdrawal or reopened partial suppresses the older final. Unauthorized reopening fails. Authorized restoration creates another version. Both older cutoffs reproduce exactly |
| TC-008d | AC-008d | Two writers, crash before commit and crash before first durable observation | At most one receipt per request and one revision per changed key. Before commit publish zero new facts. Unmarked committed batch stays invisible until recovery marks it once. Retry returns one receipt, no duplicate revisions |
| TC-008e | AC-008e | Daily query projection and prefix equivalence on a late correction | Assert every required field below against the fixture. At each T compare a physically truncated knowledge history with a full as-of T query using the same watermark. Exact keys, states, values and revision IDs agree. A mutation filtering only by session date fails |
| TC-009a | AC-009a | Hand aggregate daily → ISO week and calendar month | Match OHLCV, child order, bounds and finality in the two-session fixture below. All reliable volumes sum. Any missing or unreliable volume yields NULL. Requests for 4H, 1H and 15-minute bars from daily inputs fail explicitly |
| TC-009b | AC-009b | Incomplete opening/closing edge, missing interior, closure, DST and month/year boundary | One missing expected session prevents finality. Empty period returns no candle. Profile closure never counts as missing. Match timezone-aware scheduled ends across split weeks and months |
| TC-009c | AC-009c | N6 correction then withdrawal under a completed week and month | One changed child changes both references. Withdrawal excludes both final aggregates at the new cutoff. Old cutoff and watermark reproduce the exact original values, references and ordered child IDs. Query writes zero rows |
| TC-009d | AC-009d | N6 crash/retry, concurrent import during period query | Read returns all-old or all-new eligible children under a pinned watermark. Zero mixed read watermarks or stale completed periods. Retry against the same watermark returns the same reference |
| TC-010a | AC-010a | CSV and mock history, latest and health contracts | Same typed results for the same fixture, history includes start and excludes end. Latest distinguishes partial from final. Unknown symbols/intervals and unavailable source return explicit errors. No credentials or network |
| TC-010b | AC-010b | Scripted HTTP timeout, 429, transient and permanent failure | Connect/read limits 5/20 seconds. At most three attempts on transient failure, backoff grows with configured jitter. Honor Retry-After or stop before exceeding deadline. Permanent errors receive one attempt. Zero quota or cost-cap overruns |
| TC-010c | AC-010c | Response, lag and logging faults | Reject malformed OHLC, wrong symbol/basis, repeated page token and bounds overflow. Late data flagged against close plus grace. Record provider, latency, attempts and safe code. Zero secret tokens in logs |
| TC-010d | AC-010d | D13 provider evidence review | Document spot identity, unit/basis, daily OHLC, cutoff, history depth, access, quota, prices, cost cap, retention and destination rights with dated primary evidence. Any missing item blocks adapter admission |
| TC-010e | AC-010e | Conditional verified adapter | If admitted, pass the history/latest/health assertions of TC-010a plus TC-010b/c using permitted fixtures and mock credentials. Record live verification separately. Otherwise record blocker, accountable owner and evidence needed. Never count a skipped integration as passed |
| TC-010f | AC-010f | Local data sync against mock, including repeated batch | Exit 0 on success and replay. No duplicates. Unavailable provider exits 4. Access denial exits 3. CSV path remains usable offline |
| TC-011a | AC-011a | N7 deny preview, import, replay, sync, backup, report, API, LLM and Telegram | For each operation, missing/expired/revoked/wrong-destination grant returns denial before protected access. Zero protected sink calls and zero market writes. A matching permitted synthetic operation succeeds. Use mock sinks until real adapters exist |
| TC-011b | AC-011b | Rollback with a working rights log | One durable DENY record for the tested decision and correlation ID. Match reason and operation, zero forbidden fields or source tokens. Abort the market transaction and confirm the event survives. Revoke between preview and commit and repeat |
| TC-011c | AC-011c | Audit sink disabled, full, symlinked, unprotected or unwritable | Repeat the rights cases below for every failure mode. Authorized private reads succeed. When a required append fails, return AUDIT_UNAVAILABLE, CLI exit 4 and sanitized stderr. Zero protected output, writes or transmissions |
| TC-004f | AC-004f | Exercise each registry command with valid input and all applicable duplicate, invalid-input, unknown-reference and schema-not-ready cases. Inspect `registry list` after registering, enabling and disabling. | Valid operations exit 0 and list output matches the registry state. Duplicate registrations, invalid input and unknown references exit 2. An unready schema exits 4. |
| TC-004g | AC-004g | Follow the README from an empty directory through CLI `main()`: migrate SQLite, register the profile, instrument and series, enable the instrument, create the grants file with private file and directory modes, and import the sample. | Import reports inserted > 0. Run `data show` for 1D, 1W and 1M. Each output matches independent hand-written expected values. |
| TC-007j | AC-007j | Import the sample, exercise a zero-valid-row preview and commit, and run a fixture with more than five late sessions. | Sample import reports inserted > 0. Both zero-valid results print exactly `warning: no valid rows` and exit 0. Print five individual late sessions plus one line with the full count and first and last label. Compare stored issues with the uncapped set. Preserve TC-007h and TC-007i. |
| TC-009e | AC-009e | Compare `data show` with the direct guarded service for 1D, 1W and 1M, including `--as-of` and `--watermark`. Exercise terminal and redirected output, denial, a failed required audit write and an empty range. | Match the service field by field, including revision numbers and finality. Recheck rights before output. Denial exits 3 with zero rows printed. Required audit write failure exits 4. An empty range exits 0. |
| TC-011d | AC-011d | Trigger unknown symbol, inactive instrument and a non-private audit directory. Test group-readable and world-readable audit directories separately. | Each second stderr line is fixed `hint:` text, free of paths, symbols, grant values and secrets. Preserve the exit code and first error line. Either unsafe directory returns `AUDIT_UNAVAILABLE`, exit 4, the `chmod 700` hint and zero market writes. |
| TC-007k | AC-007k | V1-G1-001. Synthetic UTC calendar whose only sessions in the last week of March 2024 are Thursday 28 and Friday 29, open 09:00–17:00, trusting EXPORT and LATER_ROW with the refresh guarantee. Store Friday final by trusted capture. Preview and commit a file holding Thursday and a changed Friday with no capture and no correction authority. Positive control: the same two rows plus an accepted later session. Then correct Friday with authority and replay both earlier watermarks. | Friday is REJECTED with `STALE_PARTIAL` and cannot witness. Thursday is stored PARTIAL in preview and receipt, is absent from the completed-only daily read, and the week and month are not final. With the accepted later row Thursday is FINAL by LATER_ROW and both periods are final with the hand-computed OHLC (17.125, 28, 13.75, 24). Each earlier watermark reproduces its original result. Both stores. |
| TC-007m | AC-007m | V1-G1-004. Import signed, unsigned, zero and blank `Change %` cells under the synthetic profile, then the same bytes under a profile that does not keep the column. Replay a receipt stored with version 1 evidence. Run the CLI import with canary percentages. | With retention permitted the private receipt evidence holds one entry per parsed source line in percentage points with its sign, and null for a blank cell. Without it the evidence has no percentage entry. Bars, counts, checksum and row dispositions are equal in both runs. The version 1 receipt replays unchanged. No percentage appears on stdout, stderr or in the rights log. |
| TC-008f | AC-008f | V1-G1-002. Profile registered beforehand and sessions well past close. Validate a trusted capture at 08:00:02 UTC, then return 08:00:00 UTC from the injected clock for storage and publication. Restore the clock to 08:00:03 and retry. Repeat through sync with a provider final flag. | No daily or period read at 08:00:00 or 08:00:02 returns the bars. The stored receipt instant is the validation instant and is never earlier than the capture. Publication pauses with `PUBLICATION_PAUSED` while the clock is behind it. After the retry there is exactly one receipt and one revision per bar, visible from 08:00:03: cutoffs just before, at and after give 0, 2 and 2 daily bars and 0, 1 and 1 final weeks. A prepared batch whose capture is later than the writer's receipt instant is rejected with `FUTURE_CAPTURE` and writes nothing. Both stores. |
| TC-010g | AC-010g | V1-G1-003. Real CSV adapter with a synthetic loader and page size 1. Editions A and B share two dates with closes (20, 24) and (21, 25). The loader changes edition between pages. Repeat with only a volume changed and with only the calendar partial flag changed. Then read an unchanged file over several pages twice. | The committed closes are never (20, 25): the read completes from one edition or fails with a typed provider error before commit, leaving zero receipts, bars and revisions and generation 0. This implementation fails with `INVALID_PROVIDER_REQUEST`. A rerun on the stable edition commits (21, 25) once. The unchanged multipage file commits once and its retry replays the same receipt. Both stores. |

The original Phase 1 checklist contains 36 TC/AC pairs. The five P1-R1 additions (TC-004f, TC-004g, TC-007j, TC-009e and TC-011d) were defined on 2026-12-07 in `8cc7c21` before their code, delivered in `9ec9520`, `d0b0699`, `34b8129`, `e203d0b` and `6e5af5b`, and passed re-review in the independent exit audit at `7cc500d`. The four pairs TC-007k, TC-007m, TC-008f and TC-010g were added on 2026-12-07 for audit findings V1-G1-001 to V1-G1-004, before their code. [Delivery evidence](PROGRESS.md#remediation-evidence-and-handoff--2026-12-07) · [Audit re-review](reviews/V1_GATE_1_CHECKLIST.md) · [Audit remediation record](PROGRESS.md#phase-1-exit-audit-and-remediation-of-v1-g1-001-to-v1-g1-005--2026-12-07)

### Rights log cases after R5

For TC-011a–c, inject the grant, destination and log state. Use synthetic data, track append attempts and count protected operations. Exit codes below apply to CLI calls. Require sanitized stderr on failure. A working log must commit each required decision before the corresponding operation proceeds.

| Case | Working log | Unavailable log |
|---|---|---|
| Permitted owner viewing a daily bar, computed week, receipt or memory-only preview in a private local session | Exit 0, expected results, zero ALLOW attempts | Same results and exit 0, zero ALLOW attempts |
| Same read with a grant requiring an access record | Durable ALLOW then exit 0 | Exit 4, no access |
| Missing, expired or revoked grant for a read, write or export. Also try a spoofed local flag with an unknown destination | DENY with reason, exit 3, no access | Attempt DENY, exit 4, no access or alternative log |
| Permitted import, sync, backup, file export, redirected or piped output, or mock disclosure | Durable ALLOW, one authorized action | Exit 4, no protected access or action |
| Revoke after the initial check, before display, commit or transmission | DENY at recheck, exit 3, no output or committed change | Fail the DENY append at recheck, exit 4, no output or committed change |

Repeat a private read with a local-display-only grant while redirecting to a file or pipe. Require the denial path. A prior ALLOW or a successful local read never authorizes reuse at another destination.

### Independent fixtures

Use synthetic sessions D1–D6 in increasing order. Start with D1 and D2 both final with (O,H,L,C,V)=(10,12,9,11,NULL). Receipt file for TC-007h has a header and these eight rows in descending order. All valid records have trusted completion evidence. D2 carries explicit correction authority.

| Line | Session | Change from base row | Expected disposition |
|---|---|---|---|
| 2 | D6 | H=8 | Rejected, high below open |
| 3 | D5 | C=12 | Rejected, conflicting key |
| 4 | D5 | None | Rejected, conflicting key |
| 5 | D4 | All four prices 10 | Insert, permitted flat-bar warning |
| 6 | D3 | None | Insert |
| 7 | D3 | None | Duplicate of line 6 |
| 8 | D2 | C=12 | Update by new revision |
| 9 | D1 | None | Unchanged |

Expected original 8 = valid 4 + rejected 3 + duplicates 1. Valid 4 = inserted 2 + updated 1 + unchanged 1. Range D1 end through D4 end. Require issue locations 2, 3, 4 and 5. Reject all rows for a conflicting key before identical-duplicate partitioning.

For TC-008e, assert the thirteen required PLAN §7 fields by name on D2 before and after the authorized correction. Require each field even when its value is null. Additional provenance fields are allowed.

| Field | Expected D2 result |
|---|---|
| `instrument_id` | Instrument UUID from the selected series |
| `timeframe` | 1D |
| `timestamp` | Scheduled UTC end of D2 |
| `session_date` | Profile's local D2 business label |
| `open`, `high`, `low` | 10, 12, 9 respectively at both cutoffs |
| `close` | 11 before, 12 after |
| `volume` | NULL at both cutoffs |
| `is_final` | true at both cutoffs |
| `source` | Selected series' provider identifier |
| `imported_at` | Actual receipt instant of the selected revision's batch |
| `data_revision` | 1 before, 2 after |

Use distinct receipt instants and a cutoff on each side of the correction's availability. Separately query the stored partial from TC-008a through latest and preview. Require `is_final=false` and zero eligible completed rows for that key at the partial cutoff.

For TC-009a/c use a synthetic calendar with exactly two sessions in both its final week and its month. Inputs in order are (10,12,9,11,4), (11,15,10,14,5). After completion both aggregates are (10,15,9,14,9), with two ordered child references. Revise only the second high to 16 → both highs 16. Withdraw the second session → missing label, zero final periods. In a separate run replace the second volume with NULL → complete price candles with NULL volume. Pin the old watermark and verify the original.

For TC-005b/009b use a synthetic New York profile with local opens at 09:00. On 2024-03-08 expect 14:00 UTC. On 2024-03-11 expect 13:00 UTC. Set a shortened close at 13:00 local on the second date → 17:00 UTC. Mark the next label closed. These are synthetic rules solely for testing timezone and calendar handling.

## G1 actual-file exercise

1. Confirm written rights and approved session/quality policy. Re-profile the original hash or record new provenance and reconcile it. Verify latest eligible date independently. Recompute without hard-coded market values. Record whether available history supports each indicator and setup. Without rights block this exercise. Synthetic data alone cannot close §25.
2. Seal initial snapshot bundle on actual file inputs. Produce daily, weekly, monthly, retracement, extension, support/resistance and conditional scenario reports, a labeled historical backtest, an interactive chart and an initial Thai report. Disclose missing setups/periods. Reconcile prior figures by source, anchors, indicator seeds, arithmetic and revisions, or record that no prior benchmark was supplied.
3. Clone to an isolated sandbox. Append clearly labeled **synthetic** overlapping year-end rows. Verify changed rows only, unchanged original digest, evaluation of outstanding targets, anchor transitions only by policy, new snapshot ID, and comparison with material reasons. Replay with and without ambiguity. Confirm real subsequent uploads follow the same path without synthetic rows entering live state.
4. Independent reviewer checks §§24–29, all TC/AC results, credential-dependent limits, deploy evidence and final user guide. Owner records decision. No approval by implementer.
