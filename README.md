# trading-analysis

**Phase 1 submitted for independent review** (not approved) under the 2026-12-05 owner authorization. Synthetic data only. No trading execution.

The Python project provides offline settings validation, instrument and series registry services, a session profile resolver, and an Alembic migration for SQLite and PostgreSQL. The project targets spot XAU/USD decision support.

## Local setup

From a source checkout with CPython 3.13.9, run `uv sync --frozen`. To install the optional PostgreSQL driver, run `uv sync --frozen --extra postgres`. Activate the project's `.venv` to put `trading-analysis` on your PATH.

Set `TRADING_ANALYSIS_*` environment variables or pass `--env-file PATH` before `db migrate`. The environment takes precedence over the file. The CLI reads an env file only when requested. Set `TRADING_ANALYSIS_DATABASE_URL` to select the database. The default is `sqlite:///trading_analysis.db`, relative to the working directory. See the [configuration example](.env.example).

## Database migration

```sh
trading-analysis db migrate
trading-analysis --env-file PATH db migrate
```

`db migrate` applies pending schema migrations and prints the previous and current revisions. A database already at head reports `(no change)`.

| Exit code | Meaning |
| --- | --- |
| 0 | Success or no change |
| 1 | Other failure |
| 2 | Invalid arguments or configuration |
| 3 | Unauthorized operation or output destination |
| 4 | Unavailable database, schema, provider or audit log, or publication paused |

## Data import

Run `trading-analysis [--env-file PATH] data import --symbol SYMBOL --file PATH` from the project directory after `db migrate`. The symbol must resolve to a registered series.

| Options | Purpose |
| --- | --- |
| `--symbol SYMBOL`, `--file PATH` | Select the instrument and local CSV. Both are required. |
| `--provider NAME`, `--series-id UUID` | Narrow series selection. |
| `--actor ALIAS` | Select the local grant alias. Defaults to `owner`. |
| `--preview`, `--expected-generation N` | Preview without market or receipt writes, or require generation N for a new commit. These options are mutually exclusive. |
| `--allow-zero-range` | Allow flat bars under the existing validation rules. |
| `--captured-at ISO-8601-UTC`, `--capture-trusted`, `--signer REFERENCE`, `--vintage TEXT` | Supply capture evidence. |
| `--correction YYYY-MM-DD:REFERENCE:REASON_CODE` | Supply correction authority. Repeat for different sessions. |

`TRADING_ANALYSIS_RIGHTS_GRANTS_FILE` selects the private grants file. A commit needs `import` at `local_database` and `receipt_read` at the output destination. A preview needs `preview` at that destination. A terminal is `local_session`. A pipe or redirect is `local_file`. Required decisions use `TRADING_ANALYSIS_RIGHTS_AUDIT_LOG` and `TRADING_ANALYSIS_RIGHTS_AUDIT_ENABLED`. Preview can record a required rights decision.

The summary lists status and generation, a receipt UUID for commits, source basename and SHA-256, row counts, the UTC range and issue lines. It contains no prices or volumes. Exit codes are `0` for accepted imports or imports with issues, `2` for invalid arguments, configuration or input, `3` for denial, `4` for unavailable resources or publication pause and `1` for unexpected failures. A rejected file summary precedes the exit `2` diagnostic.

```sh
trading-analysis data import --symbol SYNTH/USD --file path/to/synthetic.csv --preview
```

C6 permits synthetic fixtures only. Do not import from `data/raw/`, `docs/DATA_QUALITY_REPORT.md` or `docs/reviews/V1_PHASE_0_REVIEW_REPORT.md` under the current authorization.

## Data sync

Run `trading-analysis [--env-file PATH] data sync --symbol SYMBOL --start YYYY-MM-DD --end YYYY-MM-DD` after migration. The daily session-label range includes `--start` and excludes `--end`. Use `--provider NAME` or `--series-id UUID` to narrow series selection and `--actor ALIAS` to select a grant alias (default `owner`). Python callers supply adapters to `main(..., providers=...)`, keyed by registered provider identifier. D13 admission is deferred. The console script has no adapter and returns `PROVIDER_NOT_CONFIGURED` for a registered series. Sync requires `sync` at `local_database` and `receipt_read` at `local_session` for a terminal or `local_file` for redirected output.

The summary starts with `data sync: <STATUS> generation <n>`, followed by the receipt UUID, provider identifier, batch SHA-256, row counts, UTC range and any issues. It contains no prices or volumes. An identical batch returns the same receipt with `(replay)` and no new market writes. Current rights still apply. Exit codes are `0` for success or replay, `2` for invalid arguments or input, `3` for denial, `4` for unavailability and `1` for unexpected failure.

## Development checks

Run `make check` for lint, formatting, types, tests and secret scanning. Run `make migration-check` for the schema and rollback tests, `make ci` for checks plus migration tests and the dependency audit, and `make negative-control` to verify that the checks detect an injected failure.

PostgreSQL tests may use only a disposable instance supplied through `TRADING_ANALYSIS_TEST_POSTGRES_URL`. Never use port 5432. With the variable unset, PostgreSQL cases are skipped.

Keep the Investing.com CSV and local price excerpts private. Do not stage, publish, upload or use them in an application without clearance. No project license has been selected.

[Documentation index](docs/INDEX.md) · [Progress and review](docs/PROGRESS.md) · [Development plan](docs/DEVELOPMENT_PLAN.md) · [Agent instructions](AGENTS.md)
