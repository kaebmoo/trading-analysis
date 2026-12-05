# trading-analysis

**Phase 1 in progress** under the 2026-12-05 owner authorization. Synthetic data only. No trading execution.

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
| 3 | Unauthorized, reserved for later commands |
| 4 | Database unavailable |

## Development checks

Run `make check` for lint, formatting, types, tests and secret scanning. Run `make migration-check` for the schema and rollback tests, `make ci` for checks plus migration tests and the dependency audit, and `make negative-control` to verify that the checks detect an injected failure.

PostgreSQL tests may use only a disposable instance supplied through `TRADING_ANALYSIS_TEST_POSTGRES_URL`. Never use port 5432. With the variable unset, PostgreSQL cases are skipped.

Keep the Investing.com CSV and local price excerpts private. Do not stage, publish, upload or use them in an application without clearance. No project license has been selected.

[Documentation index](docs/INDEX.md) · [Progress and review](docs/PROGRESS.md) · [Development plan](docs/DEVELOPMENT_PLAN.md) · [Agent instructions](AGENTS.md)
