# trading-analysis

**Phase 1 submitted for independent re-review after review P1-R1** (not approved). Synthetic data only. No trading execution.

The Python project provides offline settings validation, instrument and series registry services, a session profile resolver, and an Alembic migration for SQLite and PostgreSQL. The project targets spot XAU/USD decision support.

## Local setup

From a source checkout with CPython 3.13.9, run `uv sync --frozen`. To install the optional PostgreSQL driver, run `uv sync --frozen --extra postgres`. Activate the project's `.venv` to put `trading-analysis` on your PATH.

Set `TRADING_ANALYSIS_*` environment variables or put `--env-file PATH` before the command group (`db`, `registry` or `data`). The environment takes precedence over the file. The CLI reads an env file only when requested. Set `TRADING_ANALYSIS_DATABASE_URL` to select the database. The default is `sqlite:///trading_analysis.db`, relative to the working directory. See the [configuration example](.env.example).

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

## First import

Start in an empty directory with the installed `trading-analysis` on your PATH and the default settings (no `TRADING_ANALYSIS_*` overrides). Set the shell variable `CHECKOUT` to the absolute path of your source checkout, for example `CHECKOUT='/path/to/trading-analysis'`. Stay in the empty directory for all steps. SQLite will create `trading_analysis.db` there.

**1. Migrate the empty database.**

```sh
trading-analysis db migrate
```

**2. Register the session profile.** This synthetic calendar opens Monday through Friday from 09:00 to 17:00 UTC. A later session in the same export can confirm an earlier row after its one-hour grace period.

Save as `rules.json`.
```json
{
  "version": 1,
  "weekdays": [1, 2, 3, 4, 5],
  "open": "09:00",
  "close": "17:00",
  "close_day_offset": 0,
  "coverage": {"start": "2001-01-29", "end": "2001-02-06"},
  "exceptions": {},
  "week_start": "monday",
  "finality": {"trusted_evidence": ["LATER_ROW"], "refresh_guarantee": true}
}
```

```sh
trading-analysis registry profile-add --name weekdays --version 1 --timezone UTC --verification SYNTHETIC --grace-seconds 3600 --rules-file rules.json
```

**3. Register and enable the instrument.** New instruments start disabled. Use the public key for activation.

```sh
trading-analysis registry instrument-add --key SYNTH --symbol SYNTH/USD --asset-class spot --venue synthetic --base SYNTH --quote USD --price-unit USD/unit --display-scale 2
trading-analysis registry instrument-enable --key SYNTH
```

**4. Register the series.** Its source supplies daily prices and no volume.

Save as `capabilities.json`.
```json
{
  "version": 1,
  "intervals": ["1D"],
  "volume": "none"
}
```

```sh
trading-analysis registry series-add --instrument SYNTH --profile-name weekdays --profile-version 1 --rights-profile synthetic --provider sample --provider-symbol SYNTH --quote-basis midpoint --adjustment raw --price-unit USD/unit --capabilities-file capabilities.json
```

**5. Check the registry.** Look for `SYNTH SYNTH/USD enabled` under `instruments:`. The first field under `series:` is the UUID for `--series-id` if you need to distinguish series. With just this series, the following commands resolve `--symbol SYNTH/USD` directly.

```sh
trading-analysis registry list
```

**6. Set up private storage and grant access.** Create all three directories with owner-only permissions and create the grants file with mode 600 before saving its contents. The audit writer creates `.private/audit/rights.jsonl` with mode 600 on the first required decision.

```sh
mkdir -m 700 .private .private/audit .private/rights
install -m 600 /dev/null .private/rights/grants.json
```

Save as `.private/rights/grants.json`.
```json
{
  "version": 1,
  "grants": [
    {
      "rights_profile": "synthetic",
      "actor": "owner",
      "grant_version": 1,
      "operations": ["import", "receipt_read", "preview", "query"],
      "destinations": ["local_database", "local_session", "local_file"],
      "expires_at": null,
      "revoked": false,
      "access_record_required": false
    }
  ]
}
```

`version` selects the grants file format (1). Each entry in `grants` has all of the following fields.

| Field | Meaning |
| --- | --- |
| `rights_profile` | Matches the series' registered rights profile. |
| `actor` | Matches the CLI actor alias, which defaults to `owner`. |
| `grant_version` | Positive integer. The highest version for the actor and profile governs. A tie at that version denies access. |
| `operations`, `destinations` | Lists of permitted actions and destinations. Both must contain the value requested. |
| `expires_at` | UTC expiry timestamp ending in `Z` or `+00:00`, or `null` for no expiry. |
| `revoked` | Set to `true` to deny use of this grant. |
| `access_record_required` | Set to `true` to require an audit record even for an authorized private terminal read. |

| Command | Terminal stdout | Pipe or redirected stdout |
| --- | --- | --- |
| Import commit | `import` at `local_database` and `receipt_read` at `local_session` | `import` at `local_database` and `receipt_read` at `local_file` |
| Import preview | `preview` at `local_session` | `preview` at `local_file` |
| Data show | `query` at `local_session` | `query` at `local_file` |

**7. Import the shipped sample.** The path `data/samples/synthetic.csv` is relative to the source checkout. The database and grants paths remain relative to your working directory.

```sh
trading-analysis data import --symbol SYNTH/USD --file "$CHECKOUT/data/samples/synthetic.csv"
```

The first import includes this line in its receipt summary.

```text
rows: original=7 valid=7 rejected=0 duplicates=0 inserted=7 updated=0 unchanged=0
```

**8. Read the bars.** Each command pipes CSV to `cat`, using the `local_file` grant. In the output below, `<uuid>` stands for a generated revision UUID and `<sha256>` for an aggregate hash. The empty volume fields match the source.

```sh
trading-analysis data show --symbol SYNTH/USD --timeframe 1D --start 2001-01-29 --end 2001-02-06 --include-partial | cat
```

```csv
session_date,timestamp,open,high,low,close,volume,is_final,data_revision,revision_id
2001-01-29,2001-01-29T17:00:00Z,10,12,9,11,,true,1,<uuid>
2001-01-30,2001-01-30T17:00:00Z,11,13,10,12,,true,1,<uuid>
2001-01-31,2001-01-31T17:00:00Z,12,14,11,13,,true,1,<uuid>
2001-02-01,2001-02-01T17:00:00Z,13,15,12,14,,true,1,<uuid>
2001-02-02,2001-02-02T17:00:00Z,14,16,13,15,,true,1,<uuid>
2001-02-05,2001-02-05T17:00:00Z,15,17,14,16,,true,1,<uuid>
2001-02-06,2001-02-06T17:00:00Z,16,18,15,17,,false,1,<uuid>
```

```sh
trading-analysis data show --symbol SYNTH/USD --timeframe 1W --start 2001-01-29 --end 2001-02-06 --include-partial | cat
```

```csv
period_start,period_end,timestamp,open,high,low,close,volume,is_final,inputs,missing,aggregate_ref
2001-01-29,2001-02-04,2001-02-02T17:00:00Z,10,16,9,15,,true,5,0,<sha256>
2001-02-05,2001-02-11,2001-02-06T17:00:00Z,15,18,14,17,,false,2,6,<sha256>
```

```sh
trading-analysis data show --symbol SYNTH/USD --timeframe 1M --start 2001-01-29 --end 2001-02-06 --include-partial | cat
```

```csv
period_start,period_end,timestamp,open,high,low,close,volume,is_final,inputs,missing,aggregate_ref
2001-01-01,2001-01-31,2001-01-31T17:00:00Z,10,14,9,13,,false,3,28,<sha256>
2001-02-01,2001-02-28,2001-02-06T17:00:00Z,13,18,12,17,,false,4,23,<sha256>
```

February 6 has no later row to confirm it. The first week has five final inputs. The second week and both months extend outside profile coverage. Their missing counts include every date outside coverage, plus February 6 wherever that partial input appears.

## Registry

Run `trading-analysis [--env-file PATH] registry COMMAND` after migration. Registry commands manage metadata without a rights gate or rights audit record.

| Command | Options and effect |
| --- | --- |
| `profile-add` | Register a calendar edition. Supply `--name`, `--version`, `--timezone`, `--rules-file`, `--grace-seconds` and `--verification` (`VERIFIED`, `ASSUMED` or `SYNTHETIC`). |
| `instrument-add` | Register a disabled instrument. Supply `--key`, `--symbol`, `--asset-class`, `--venue`, `--base`, `--quote`, `--price-unit` and `--display-scale`. Optional `--tick-size` gives the price increment. |
| `instrument-enable` | Enable the instrument identified by `--key`. |
| `instrument-disable` | Disable the instrument identified by `--key`. |
| `series-add` | Supply `--instrument` (public key), `--profile-name`, `--profile-version`, `--rights-profile`, `--provider`, `--provider-symbol`, `--quote-basis`, `--adjustment`, `--price-unit` and `--capabilities-file`. Optionally supply `--volume-unit`. |
| `list` | Takes no options of its own. Under `profiles:` read name, version, timezone and UUID. Under `instruments:` read public key, symbol, enabled/disabled and UUID. Under `series:` read UUID, instrument key, provider, quote basis, profile name, profile version, rights profile and generation. |

Rules and capabilities files must each contain a UTF-8 JSON object of at most 65,536 bytes. Registry commands exit 0 on success, 2 for invalid input or configuration (including a duplicate registration or unknown reference), 4 for an unavailable database or schema and 1 for an unexpected failure.

## Data import

Run `trading-analysis [--env-file PATH] data import --symbol SYMBOL --file PATH` after `db migrate` from the directory containing your local database and private grant settings. The symbol must resolve to a registered series.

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

A preview or commit that accepts the file but finds zero valid rows also prints `warning: no valid rows` and exits 0. The summary shows up to five individual `LATE_SESSION` lines. If there are more, the fifth is followed by `issue: LATE_SESSION total=N first=YYYY-MM-DD last=YYYY-MM-DD shown=5`. The receipt stores the complete set of issues.

This example assumes the registry, database and grants are configured in the source checkout.

```sh
trading-analysis data import --symbol SYNTH/USD --file data/samples/synthetic.csv --preview
```

C6 permits synthetic fixtures only. Do not import from `data/raw/`, `docs/DATA_QUALITY_REPORT.md` or `docs/reviews/V1_PHASE_0_REVIEW_REPORT.md` under the current authorization.

## Data show

Run `trading-analysis [--env-file PATH] data show --symbol SYMBOL --timeframe 1D|1W|1M` (choose one timeframe). The CLI checks `query` for the series at `local_session` for terminal stdout or `local_file` for piped or redirected stdout. It rechecks current rights before writing the CSV.

| Options | Purpose |
| --- | --- |
| `--symbol SYMBOL`, `--timeframe 1D\|1W\|1M` | Select the instrument and the daily, Monday-based weekly or calendar-month result. Both options are required. |
| `--start YYYY-MM-DD`, `--end YYYY-MM-DD` | Inclusive session labels. Both bounds are required for 1W and 1M, which read whole calendar periods intersecting the range. Either bound is optional for 1D. |
| `--as-of ISO-8601-UTC`, `--watermark N` | Limit visibility by knowledge time, by nonnegative series generation, or by both. |
| `--include-partial` | Include daily bars lacking finality evidence and incomplete periods with at least one input. By default only final bars appear. |
| `--provider NAME`, `--series-id UUID` | Narrow series selection. |
| `--actor ALIAS` | Select the local grant alias. Defaults to `owner`. |

Daily output starts with this CSV header.

```csv
session_date,timestamp,open,high,low,close,volume,is_final,data_revision,revision_id
```

Weekly and monthly output share this CSV header.

```csv
period_start,period_end,timestamp,open,high,low,close,volume,is_final,inputs,missing,aggregate_ref
```

`inputs` counts contributing daily bars. `missing` counts unresolved dates, including partial inputs, withdrawn or absent expected sessions and dates outside calendar coverage. Partial periods use the available inputs. Exit codes are 0 for success (an empty result prints only the header), 2 for invalid arguments, configuration or series selection, 3 for denied rights, 4 for unavailable resources including a required audit log and 1 for unexpected failure.

## Data sync

Run `trading-analysis [--env-file PATH] data sync --symbol SYMBOL --start YYYY-MM-DD --end YYYY-MM-DD` after migration. The daily session-label range includes `--start` and excludes `--end`. Use `--provider NAME` or `--series-id UUID` to narrow series selection and `--actor ALIAS` to select a grant alias (default `owner`). Python callers supply adapters to `main(..., providers=...)`, keyed by registered provider identifier. D13 admission is deferred. The console script has no adapter and returns `PROVIDER_NOT_CONFIGURED` for a registered series. Sync requires `sync` at `local_database` and `receipt_read` at `local_session` for a terminal or `local_file` for redirected output.

The summary starts with `data sync: <STATUS> generation <n>`, followed by the receipt UUID, provider identifier, batch SHA-256, row counts, UTC range and any issues. It contains no prices or volumes. An identical batch returns the same receipt with `(replay)` and no new market writes. Current rights still apply. Exit codes are `0` for success or replay, `2` for invalid arguments or input, `3` for denial, `4` for unavailability and `1` for unexpected failure.

## Errors

Some errors print a second line `hint: ...` on stderr. For an unknown instrument, a disabled instrument or group/other access to the audit path, respectively, the CLI prints the corresponding hint below.

```text
hint: register the instrument and a series with "trading-analysis registry", then retry
hint: enable the instrument with "trading-analysis registry instrument-enable", then retry
hint: make the audit directories owner-only (chmod 700) and the audit log owner-only (chmod 600), then retry
```

## Development checks

Run `make check` for lint, formatting, types, tests and secret scanning. Run `make migration-check` for the schema and rollback tests, `make ci` for checks plus migration tests and the dependency audit, and `make negative-control` to verify that the checks detect an injected failure.

PostgreSQL tests may use only a disposable instance supplied through `TRADING_ANALYSIS_TEST_POSTGRES_URL`. Never use port 5432. With the variable unset, PostgreSQL cases are skipped.

Keep the Investing.com CSV and local price excerpts private. Do not stage, publish, upload or use them in an application without clearance. No project license has been selected.

[Documentation index](docs/INDEX.md) · [Progress and review](docs/PROGRESS.md) · [Development plan](docs/DEVELOPMENT_PLAN.md) · [Agent instructions](AGENTS.md)
