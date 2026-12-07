# Market data, sessions and provider selection

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

Defines the proposed Phase 1 boundary from an untrusted source to the revision store. File evidence is in the local `DATA_QUALITY_REPORT.md`. See the [storage contract](DATA_DICTIONARY.md).

## Investing.com CSV — rights hold

The owner supplied the [XAU/USD historical page](https://www.investing.com/currencies/xau-usd-historical-data). The local inspection corroborates identity and close mapping. The page warns that prices can be indicative and differ across markets. [Chart timezone guidance](https://www.investing-support.com/hc/en-us/articles/115004047409-What-kind-of-charts-does-Investing-com-provide) concerns chart display. It does not identify the daily export's cutoff, holiday schedule, revision policy or bid/ask basis.

[Terms §§10 and 14](https://cdn.investing.com/about-us/terms_and_conditions.html) limit personal/internal use, prohibit automated extraction and restrict storage, sharing, application display and service use. The [site notice](https://www.investing.com/about-us/terms-and-conditions) specifies prior written permission. Project policy is a conservative interpretation, subject to any separate applicable written agreement.

| Use | Project disposition |
|---|---|
| General personal site access | Subject to site terms. A download or paid account alone does not establish project rights |
| Persistent import, backups, private dashboard, local backtests, derived levels | HOLD until written scope is confirmed for each use, including retention and derived outputs |
| Git, public API, CI fixtures, report exports, external LLM, Telegram | Deny by default. Require explicit recipient, purpose, display and redistribution rights |
| Automated website fetch | Excluded. Do not scrape or call undocumented endpoints |

Owner to obtain explicit permission from Fusion Media and/or applicable provider naming dataset, destinations, retention, deletion, attribution and pricing. Record evidence reference, expiry and scope without publishing the agreement. If unavailable, test with synthetic fixtures and seek a separately licensed spot series. Replacing the actual CSV in PLAN §25 requires a signed change to the release gate. Do not declare that gate passed on substitute data.

### Questions for the rights holder

Seek written answers covering the downloaded XAU/USD daily history and future manual updates. Specify intended users, personal or commercial status, jurisdictions, SQLite/PostgreSQL storage, backups, private dashboard, backtest use, derived statistics, raw excerpts, external model processing and chat recipients. Ask which entity licenses each use and whether permission survives termination. Request session zone and cutoff, DST/holiday handling, zero-range prints, quote basis and correction history separately. A calendar answer alone does not grant rights.

## Provider admission

Documentation checked 2026-12-05. No authenticated requests, purchases or subscriptions. Recheck terms, entitlements and limits before integration.

| Candidate | Authoritative evidence | Decision |
|---|---|---|
| Twelve Data | [XAU/USD](https://twelvedata.com/markets/300755/commodity/xau-usd) lists gold spot and Basic access. [Commodity catalog](https://twelvedata.com/exchanges/commodity) describes aggregate OHLC time series, daily to monthly intervals, 24/7 and Australia/Sydney. [Individual pricing](https://twelvedata.com/pricing) lists Basic at $0, 8 credits/min and 800/day, Grow from $29/month billed monthly. [Terms §§2–3](https://twelvedata.com/terms) restrict storage, commercial use and external display. | First candidate for a keyed daily adapter. Catalog hours and history depth do not establish this symbol's cutoff, finality or coverage. No assumption that the CSV matches it. |
| Alpha Vantage | [Commodity functions](https://www.alphavantage.co/documentation/) document GOLD_SILVER_SPOT and GOLD_SILVER_HISTORY, XAU and daily/weekly/monthly prices. [Support](https://www.alphavantage.co/support/) and [premium](https://www.alphavantage.co/premium/) describe keys and standard 25 requests/day for most datasets. [Terms](https://www.alphavantage.co/terms_of_service/) limit ordinary use to personal/noncommercial purposes. | Historical spot USD OHLC, endpoint entitlement and applicable paid price unverified. A price series alone cannot support candle analysis. |

Data lead must record permission for local retention, backups, derived snapshots, display, exports, LLM and Telegram separately for **every** source, including CSV. Deny unapproved destinations. Verify symbol, unit, bid/ask/mid, timestamp conventions, holiday/DST samples, overlap, corrections, latency, cost cap and throttling with authorized samples. Keep each source in a separate series. Never substitute futures (including GC=F), ETFs or a different feed. Implement one external adapter when suitable and authorized. Otherwise record the blocker and exercise all contracts with CSV and mock.

### D13 admission record · 2026-12-06

Evidence comes from the candidate table above. The documentation check on 2026-12-05 was unauthenticated.

| TC-010d evidence | Twelve Data | Alpha Vantage |
|---|---|---|
| Spot identity | PRESENT — the [XAU/USD listing](https://twelvedata.com/markets/300755/commodity/xau-usd) identifies gold spot | MISSING — verify the historical series is XAU/USD spot. The commodity functions identify XAU but the table leaves historical spot USD OHLC unverified |
| Unit and quote basis | MISSING — confirm price unit, quote currency and bid/ask/mid basis for the series | MISSING — confirm price unit, quote currency and bid/ask/mid basis for the series |
| Daily OHLC | MISSING — the catalog describes daily aggregate OHLC. Confirm daily OHLC for this symbol and plan | MISSING — confirm historical spot USD daily OHLC |
| Session cutoff and finality | MISSING — verify the symbol's cutoff, zone, holiday/DST treatment and finality rule | MISSING — verify the symbol's cutoff, zone, holiday/DST treatment and finality rule |
| History depth | MISSING — confirm eligible daily coverage for this symbol and plan | MISSING — confirm eligible daily coverage for this symbol and plan |
| Access and entitlement | MISSING — Basic is listed for the symbol. Verify keyed daily endpoint entitlement for the intended plan | MISSING — keys are documented. Confirm entitlement for the required historical endpoint |
| Quota | PRESENT — [Individual pricing](https://twelvedata.com/pricing) lists Basic at 8 credits/min and 800/day. Confirm endpoint weights and applicable quota before integration | MISSING — verify endpoint-specific quota and weights. The general 25/day figure covers most datasets |
| Prices | PRESENT — [Individual pricing](https://twelvedata.com/pricing) lists Basic at $0 and Grow from $29/month billed monthly. Confirm applicable tier before integration | MISSING — verify the price for the entitled endpoint |
| Cost cap | MISSING — record the approved cap and credit cost for the entitled plan | MISSING — record the approved cap and credit cost for the entitled plan |
| Retention rights | MISSING — obtain written permission for local storage and derived snapshots | MISSING — obtain written permission for local storage and derived snapshots |
| Destination rights | MISSING — obtain separate written rights for display, backups, exports, LLM and Telegram | MISSING — obtain separate written rights for display, backups, exports, LLM and Telegram |

Admission is **BLOCKED** for both candidates. The project owner owns the D13 decision and the data lead owns evidence collection. Obtain dated primary evidence for every missing item and written rights, then record an owner decision reopening D13. Run TC-010e with permitted fixtures and mock credentials after admission and record live verification separately. [Decision record](DECISIONS.md#outstanding-decisions)

## Boundary

`MarketDataProvider` offers `fetch_history(symbol, timeframe, start, end)` over [start,end), `fetch_latest(symbol,timeframe)` and `health_check()`. Resolve provider symbols through a versioned instrument profile. Return typed bars with provenance, source revision/finality and times when supplied, pagination token, capability metadata or typed errors. A pagination token continues one source edition and is rejected once any bar field changes. Latest may be partial. Reject unsupported intervals. Use HTTPX with allowlisted hosts, TLS, 5 s connect/20 s read, bounded pages, maximum three attempts for safe transient failures, exponential jitter and Retry-After. Enforce configured weighted minute/day budgets and stop at cost cap. Log feed, lag, attempts and sanitized status. CSV works offline.

## Import contract

Before preview, parsing, import, sync or receipt lookup, check the current purpose and series grants. Recheck before publishing or disclosing results. Apply the [rights logging policy](SECURITY.md) from P01-T02, including its private local read exception.

1. Bound bytes and row count before parsing. Hash original bytes. Preserve source row numbers. Select an explicit schema/date profile, reject ambiguous aliases or malformed grouping. Map Price → close per file evidence. Accept Close, Volume/Vol., optional Change %, decimal separators per profile, K/M volume ×10³/10⁶, blank volume → NULL. Reject nonfinite values, negative volume, missing or nonpositive spot OHLC and failed bounds. Preserve raw change for audit only.
2. Sort ascending. Group by canonical key. If the group contains conflicting normalized values, reject every occurrence. Otherwise accept the first source occurrence and count the remaining identical occurrences as duplicates. Across batches require an authoritative newer vintage or explicit operator correction with reason for changed finalized values. Never let a stale overlap silently revert a correction. Partial → final is a revision even at the same price. Unknown calendar/finality stays in staging or an explicitly assumed research series.
3. Preview counts and issues before commit. In one transaction write accepted revisions, import ledger and issues. Fatal file/profile errors publish no bars. Report source basename, checksum, original, valid unique, rejected, duplicate, inserted, updated (new revisions), unchanged, first/last accepted timestamps, warnings and row codes. Original = valid + rejected + duplicates. Valid = inserted + updated + unchanged. An identical retry returns the original receipt marked replay with zero additional writes.
4. Compare expected sessions with accepted labels. Classify closed, shortened, pending, late, unexplained missing, unexpected and partial separately. Never interpolate. Quarantine unexpected rows for disposition. Unknown sessions cannot certify completeness.

## Time and aggregation

Pin IANA zone, tzdata/calendar version, session open/close instants, exceptions, week start and provider grace. Canonical timestamp is UTC session end, session_date is the provider's local business label. DST transitions require explicit offset resolution. Bangkok is a display/scheduler zone. A date-only CLI cutoff resolves to the configured end of that session, with a warning if publication comes later. Require an explicit instant for knowledge after close.

Only after rights clearance, for the date-only CSV propose an **opt-in reconstruction** profile with weekday labels, UTC midnight to next midnight exclusive, synthetic availability at end, gaps flagged. These are modeling assumptions. Require a reviewed exception list before treating any absent day as closed or flat print as valid. Strict mode requires verified session bounds, finality and availability. Keep actual ingestion time in both modes.

Group eligible daily bars by ISO Monday week and calendar month of session_date. Open = first O, High = max H, Low = min L, Close = last C, volume = sum only if all reliable, else NULL. Use the last scheduled close as period end. Final only once every expected session is present and final, period ended and all inputs available. Empty periods emit no bar. Mark partial edges and missing interiors incomplete. Compute on read using one pinned selection. Return ordered daily IDs as aggregate_inputs, plus the computed reference defined in the dictionary. No daily-to-intraday derivation. Two scheduled rows (10,12,9,11,4) and (11,15,10,14,NULL) yield (10,15,9,14,NULL). Omit the second and the period cannot finalize.

## C4 · Date-only finality proposal

Apply the rule to **every** daily label after validation and sorting. A profile must specify which evidence types it trusts. A date, file modification time, upload time or passage of time alone never proves finality. Until a source is admitted under D02/D03, exercise this rule with synthetic profiles only.

1. Resolve the label to an expected session with start S, end E and nonnegative grace g. Let B = E + g. R is the server receipt instant. If the session is unknown, the row is outside the calendar, or R < S, quarantine the row. Reject contradictory timestamps, future export times and mixed-source evidence. An explicit provider partial flag vetoes inference.
2. For an accepted row with R < B, or without sufficient evidence, store PARTIAL. In strict mode require a verified profile and its documented source finality rule. A date-only export can use trusted capture evidence or a later row in the same export where the source contract supports it. The third rule below applies to a feed with an explicit flag. Operator testimony records capture time. It cannot establish an undocumented vendor cutoff. Record unverified assumptions only in a separately identified reconstruction series.
3. If R ≥ B, accept FINAL when the applicable rule succeeds. Retain evidence kind, source row or attestation reference, profile version and actual receipt. Missing evidence yields PARTIAL with a reason. After import, preview and latest queries can return a stored partial marked `is_final=false`. Completed-bar queries exclude it. An import preview itself writes no market rows. A finalized row followed by a stale partial is a conflict, unless an authorized correction explicitly reopens the bar.

| Evidence | Required predicate |
|---|---|
| Fresh export | Trusted source capture metadata or explicit owner attestation of actual capture X, bound to checksum and profile. Require B ≤ X ≤ R. A new upload of an earlier export preserves its original X |
| Later row in the same export | The profile guarantees earlier rows were refreshed and closed. Require an accepted same-series session starting at or after B and by R. If X is known the later session must have started by X. Reject placeholder, future, conflicting or spliced records as evidence |
| Explicit final feed flag | A trusted complete-bar flag, R ≥ B and eligible vendor publication/vintage. Future publications stay quarantined |

No later row can confirm itself. A partial later row can witness an earlier close only under the refresh guarantee. A period with an unexplained gap stays incomplete. When trustworthy alternatives disagree, quarantine the conflict. In reconstruction, record actual evidence and the modeled clock separately. A later-row witness or fresh attestation cannot be used at an earlier strict cutoff.

### Retry versus new evidence

Compute request identity from source bytes, series and profile versions, parser and mapping, operation, vendor vintage, correction authority and finality evidence (including capture time and signer reference where applicable). Exclude receipt time, wall clock and transport retry IDs. Check rights first. An exact replay returns the prior receipt and writes zero new market facts. New evidence changes request identity. If the semantic bar state is unchanged, link the new receipt to the existing revision. PARTIAL → FINAL changes semantic state even at identical OHLCV. Never overwrite the earlier revision or backdate the confirmation. To resubmit a quarantined future row after it becomes eligible, require fresh evidence. See TC-007/008 in [Acceptance criteria](ACCEPTANCE_CRITERIA.md).
