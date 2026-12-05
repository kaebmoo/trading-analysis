# HTTP, CLI and dashboard contracts

V1 proposal · pending independent review · [Documentation index](INDEX.md)

Proposed interfaces over the [application services](ARCHITECTURE.md). None are runnable. Publish API_REFERENCE.md from verified OpenAPI in Phase 5.

## HTTP conventions

Prefix all routes below with `/api/v1` except probes. `{symbol}` is a unique URL-safe registry key such as `XAU-USD`. Return display symbol `XAU/USD` and instrument UUID separately. Resolve aliases explicitly, reject ambiguous venue/feed selection. All requests use Pydantic types and bounded enums. Reject unknown request fields. Authenticate and scope every route except probes per [Security](SECURITY.md).

Common query fields where applicable are instrument, series, timeframe (1D/1W/1M), horizon, mode, timezone-aware ISO 8601 `as_of`, inclusive start and exclusive end. Default reads are stored live data at server time. An empty past state stays empty. Use opaque signed cursor bound to filter hash, caller scope, cutoff/generation and last (time,id). Default 100, maximum 500 rows. Responses use UTC timestamps, decimal strings, finite statistics, explicit null reasons, data source, quality, last complete end, versions, IDs and `next_cursor`. A chart endpoint returns a bounded series with warm-up outside the display window. Never expose future confirmations on historical charts.

| Method and route | Input → result | Permission |
|---|---|---|
| GET /health, /ready | Minimal liveness and database/schema readiness, 200 or 503 | public |
| GET /instruments, /instruments/{symbol} | Registry, alias, series, calendar, capabilities | read |
| POST /instruments | Validated identity/profile → 201 registry item. Unsupported instruments disabled | admin |
| POST /data/import | Multipart file, series, preview or commit, parser profile and expected digest → receipt job | admin |
| POST /data/sync | Approved series and range → sync job | admin |
| GET /data/quality, /data/providers | Receipts, issues by import, lag, finality and provider status. Raw issue details admin only | read |
| GET /market-data/{symbol} | OHLCV revisions, optional separately flagged partials | read |
| GET /indicators/{symbol}, /swings/{symbol}, /fibonacci/{symbol} | Chart values/events, confirmation knowledge, slot, status and rationale | read |
| GET /market-structure/{symbol}, /support-resistance/{symbol} | Structure events, bounds and confluence evidence | read |
| POST /fibonacci/preview, /fibonacci/setups | AB/ABC and series → ephemeral geometry (200) or separately saved user slot (201) | research |
| POST /analysis/run | Series, timeframes, horizon, mode, cutoff, approved config → bundle job | research, live requires operator |
| GET /analysis/latest/{symbol}, /analysis/history/{symbol} | Bundle, overview changes and timeline | read |
| GET /analysis/snapshots/{analysis_id} | Sealed child and digest | read |
| GET /analysis/compare | Two run IDs and timeframe/horizon → differences, reasons, outcome cutoff | read |
| GET /analysis/targets/{symbol}, /analysis/scenarios/{symbol} | Issued conditions and outcome overlay through cutoff | read |
| POST /backtests/run | Series, period, vintage, mode, approved folds/grid and horizons → replay job | research |
| GET /backtests, /backtests/{run_id} | Runs, sample counts, metrics, sensitivity, held-out and baseline results | read |
| POST /reports/generate | Run/snapshot ID, optional comparison/backtest, locale, format, interpretation flag → report job | research |
| GET /reports/{report_id} | Metadata and authorized format, download by allowlisted media type | read |
| POST /analysis/explain | Snapshot ID, locale, bounded chat question/history → evidence-linked answer job | research |
| GET /jobs/{job_id} | State, progress, result IDs, safe error and retryability | owner or scoped admin |

Writes use `Idempotency-Key` scoped by principal, route and series. Same key/body → same result, different body → 409. Jobs return 202 with Location, job_id and QUEUED → RUNNING → SUCCEEDED/FAILED. Persist work before acceptance. Poll with Retry-After, reclaim expired leases using fencing tokens. No GET initiates a write. Explicit past cutoffs force isolated replay. Reject past cutoff plus live promotion. Default run mode is isolated unless live explicitly requested. Historical live records remain retrievable.

Example isolated request body

```json
{"series_id":"a178309e-391b-4728-b8db-c12a490ab77a","timeframes":["1D","1W","1M"],"horizon":"medium","mode":"STRICT_REPLAY","as_of":"2026-12-05T00:00:00Z"}
```

Errors return `{code,message,request_id,field_errors,retryable}`. Use 400 malformed, 401 missing/invalid key, 403 forbidden, 404 absent or hidden, 409 collision/stale preview, 413 oversized, 415 media, 422 validation or unsupported, 429 quota, 503 unavailable. Async failures use the same codes in the job body. Preview binds bytes, mapping and generation to prevent stale commits.

## CLI

Proposed command `trading-analysis` with `db migrate`, `data import --file`, `data sync`, `analyze --timeframe` or `--all-timeframes`, `compare --from --to`, `backtest --start --end`, `report generate --language` and `scheduler start`. Accept `--symbol XAU/USD`, `--series` and `--as-of` where applicable. Resolve comparison dates to latest eligible stored runs in the same stream by session end. Print selected IDs. Explicit replay mode and vintage required for reconstruction. Exit 0 success/no-op, 2 invalid input, 3 unauthorized, 4 unavailable, 1 other failure. Report safe diagnostic to stderr. Never require a remote API for local analysis.

## Dashboard acceptance map

All pages show scope, mode, cutoff, freshness, loading/error/empty states and explicit missing history. Preserve controls when polling jobs. Use shapes and text alongside color.

| Page | Required interactions and evidence |
|---|---|
| Overview | Latest price/time, day/week/month deltas, three trends, setup, major zones, scenarios and quality |
| Technical chart | Plotly candles, instrument/timeframe/date controls, zoom/pan, toggles for SMA/EMA, swings, HH/HL/LH/LL, both Fib kinds, zones/confluence, RSI/MACD/ATR subplots. Mark incomplete bars, candidates and confirmation timing. Select active, historical or manual setups |
| Fibonacci analyzer | Auto rationale, manual high/low and ABC preview, explicit separate save, setup comparison and confluence |
| Continuous analysis | Timeline and as-of, previous/current indicators, trends, anchors, active cards, past outcomes and targets |
| Backtesting | Method, period, parameters, denominators, hit/direction/time metrics, sensitivities and out-of-sample results. Separate any optional strategy panel |
| Data management | Authorized upload → preview → commit, receipt, rejects, historical table, provider status, last success and manual sync |
| AI Analyst | Thai/English report, chat, trend/indicator/Fib explanation, comparison and export. Show evidence IDs, cutoff and fallback label |

Phase 6 uses deterministic reports and mock explanations. Phase 7 connects validated interpretation. No analytics or provider credentials in browser code.
