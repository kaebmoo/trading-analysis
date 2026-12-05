# Operating modes, scheduling and recovery

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

Proposed V1 operating procedures. [Observability](OBSERVABILITY.md) defines checks and failure response. No services were installed or started.

## Environments

Under the D15 amendment, Phase 1 pins CPython 3.13.9 locally. Code targets Python 3.12 with Ruff `py312`, mypy `3.12` and `requires-python = ">=3.12,<3.14"`. The Python 3.12 trial runs in remote CI and remains NOT VERIFIED until a remote run exists. Resolve and lock dependencies as their consumers arrive. Start with SQLAlchemy 2, Alembic, Pydantic/Settings and the CI tools. Introduce HTTPX for the provider transport. Add pandas, NumPy, SciPy and presentation libraries when a task uses them. TA-Lib remains optional. Use pyproject.toml, reviewed lock, Makefile and versioned configs. Confirm licensing before adding LICENSE. Record fresh install tests on ARM and deployment target.

Local path without Docker or keys: create environment, migrate isolated SQLite with foreign keys, preview and import CSV, inspect quality, run analysis in approved mode, compare and render reports. Local jobs can run inline through the same work service. Start API and dashboard on loopback only when needed. Document actual commands and troubleshooting as delivered.

Production Compose roles: private PostgreSQL persistent volume, FastAPI, Streamlit, single scheduler/work runner, optional Telegram worker. Same pinned non-root Python image, read-only filesystem except dedicated writable volumes, private DB network, TLS ingress, separate credentials, CPU/memory limits and health checks. No public database port. Bind dev services to loopback. No distributed broker. Separate long backtest subprocess from session polling with concurrency and timeout limits. One migration job before app readiness. Configuration includes database URL, calendar, cost limits, allowed origins, scoped keys and optional provider, LLM and bot settings. Missing optional services do not disable CSV.

## Schedule and delivery

APScheduler in one worker with a DB lease and fencing token. Unique occurrence = schedule + instrument + period + profile. On restart enumerate due occurrences, coalesce duplicate triggers, resume committed work. Use Asia/Bangkok by default.

| Trigger | Publication condition |
|---|---|
| Daily 07:00 | Most recent scheduled daily close passed and final data accepted |
| Saturday 08:00 | All expected weekly sessions finalized |
| First day of next month 08:00 | Prior month complete |
| After last scheduled session of year | All required annual inputs final |

A trigger checks eligibility. If early, recheck every 15 minutes up to configured grace, then warn and retry on data arrival. Closed days require no new daily issue. Fetch → validate/import → evaluate outstanding obligations and analyze → commit comparison → render → dispatch. Same inputs skip reanalysis. A new period report may reuse the same bundle.

Telegram read commands `/start /help /status /price /trend /fibo /support /resistance /scenario /compare /targets /report /backtest` accept optional instrument and timeframe. Return latest authorized stored outputs, never start an expensive run by default. Poll only with configured bot and approved recipients.

Rules cover confirmed high/low, Fib touch/close, support breakdown, resistance breakout, structure/trend change, scenario invalidation, RSI threshold, MACD crossover and update failure. Apply per-recipient opt-in, filters and configurable cooldown (proposed 30 min by rule and series). Record suppression. Separate touch and close rules. Durable outbox and unique event/recipient preclude duplicate intents. Mark SENDING durably before transmission. Retry only proven nonacceptance up to three times with backoff. Timeout after send or crash while SENDING → UNKNOWN, no automatic resend. External exactly-once delivery cannot be guaranteed. Prefer a missed alert to a duplicate. Audit manual reconciliation.

## Release and restore

Build pinned image → CI and security scans → encrypted backup → isolated restore and migration rehearsal → stop writers → migrate once → verify checksums, permissions and probes → deploy → run CSV smoke test → enable workers last. On integrity failure freeze writes, retain evidence and roll back image only with compatible schema. Otherwise restore to a new database and reconcile receipts/outbox before switching.

Store at least one isolated off-host copy where rights allow. Proposed nightly encrypted PostgreSQL consistent dump or SQLite online backup, plus permitted artifacts, configs, schema/engine versions and manifests. Keep keys separately. Verify checksums and restore quarterly and before destructive changes. Compare row counts, FKs, snapshot digests and replay, then reconcile possible post-backup sends with workers disabled. Record recovery point and duration. Proposed RPO 24 h, RTO 4 h require owner approval and a timed drill. If deployment unavailable record missing evidence before the release decision.
