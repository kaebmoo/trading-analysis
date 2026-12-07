# Phase 1 verification report

Exit audit recommended REJECTED at `7cc500d` · remediation of V1-G1-001 to V1-G1-005 submitted for independent re-review · 2026-12-07 · Original reviewer evidence at `3abd749` · [Documentation index](INDEX.md)

## Environment and reproduction

The reviewer ran evidence Z on 2026-12-06 from the repository root on macOS arm64 with CPython 3.13.9. The evidence log records these pins for the local checks and build: pytest 9.2.0, Ruff 0.17.6, mypy 2.4.1, detect-secrets 1.5.0, pip-audit 2.10.1 and Hatchling 1.33.0. It also records tzdata 2026.6 (IANA 2026f) and HTTPX 0.29.0. [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log)

For the PostgreSQL-enabled commands, set `TRADING_ANALYSIS_TEST_POSTGRES_URL` to a disposable instance created for this project. The reviewer used PostgreSQL 16.4 on `127.0.0.1:54329`. For the SQLite-only commands, unset the variable. The commands below use the existing locked `.venv`. [Reviewer evidence Z](PROGRESS.md#reviewer-evidence-z-final-phase-1-code-state-observed-by-the-reviewer-on-2026-12-06-macos-arm64-cpython-3139-commit-3abd749)

## Whole-suite and console results

All entries are reviewer-observed at `3abd749`. The console commands used the installed `trading-analysis` script by hand in a scratch directory with SQLite and no grants file. [Reviewer evidence Z](PROGRESS.md#reviewer-evidence-z-final-phase-1-code-state-observed-by-the-reviewer-on-2026-12-06-macos-arm64-cpython-3139-commit-3abd749)

| Command | Exit | Observed result |
|---|---|---|
| `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` | 0 | Ruff lint “All checks passed!”, Ruff format “97 files already formatted”, mypy “Success: no issues found in 97 source files”. Pytest 1299 passed, 362 skipped. Secret scan clean with no baseline change. |
| `.venv/bin/python -m pytest -q -rs` with the disposable PostgreSQL URL | 0 | 1661 passed, 0 skipped. |
| `make ci` with the same PostgreSQL URL | 0 | 1661 passed. Migration check 560 passed, 1101 deselected. Pip-audit “No known vulnerabilities found” (skipped the editable project). The audit used the public advisory service. It was the only command that used the network. |
| `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make migration-check` | 0 | 330 passed, 230 skipped, 1101 deselected. |
| `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make negative-control` | 0 | Injected `make check` failed as required (1 failed, 1299 passed, 362 skipped, “negative control: injected failure detected”). After removal, 1299 passed, 362 skipped, “negative control: clean run passed”. No leftover file. |
| `trading-analysis db migrate` | 0 | Migrated the scratch SQLite database. |
| `trading-analysis data sync` for a registered synthetic series | 4 | `PROVIDER_NOT_CONFIGURED` with empty stdout. |
| `trading-analysis data sync` with `--start` after `--end` | 2 | Usage only. |
| `trading-analysis data import` for the same series | 3 | `UNAUTHORIZED: GRANT_MISSING`. |

The reviewer observed no leftover schema, table in `public` or other client connection on the disposable cluster after the runs. The reviewer never contacted the existing service on port 5432. `git status --porcelain --untracked-files=all` was empty at `3abd749`. [Reviewer evidence Z](PROGRESS.md#reviewer-evidence-z-final-phase-1-code-state-observed-by-the-reviewer-on-2026-12-06-macos-arm64-cpython-3139-commit-3abd749)

## Acceptance results by test ID

The reviewer ran `.venv/bin/python -m pytest -q -k "tc_<id>"` for each test ID in each environment. Combine the executable and `-m pytest -q` with the selector from each row. The table follows the [Phase 1 acceptance checklist](ACCEPTANCE_CRITERIA.md#phase-1-acceptance-checklist--c3c5-proposal).

| Test | Child task(s) | Result | Selector | S exit | S result | P exit | P result | Reviewer evidence | Limits |
|---|---|---|---|---|---|---|---|---|---|
| TC-004a | P01-T01.1 | PASSED | `-k "tc_004a"` | 0 | 4 passed | 0 | 4 passed | Z, Y | Local Python 3.12 remains unverified. See the dated remote CI evidence below. |
| TC-004b | P01-T01.2 | PASSED | `-k "tc_004b"` | 0 | 47 passed | 0 | 47 passed | Z | Shared limits below. |
| TC-004c | P01-T01.3 | PASSED | `-k "tc_004c"` | 0 | 39 passed | 0 | 39 passed | Z | Shared limits below. |
| TC-004d | P01-T01.4 | PASSED | `-k "tc_004d"` | 0 | 5 passed | 0 | 5 passed | Z, Y | Evidence Y records the setup failure at `b7b63b6`. See the later successful run below. |
| TC-004e | P01-T01.8 | PASSED | `-k "tc_004e"` | 0 | 19 passed, 2 skipped | 0 | 21 passed | Z | Offline composed smoke also covers TC-007i and TC-010f. |
| TC-005a | P01-T01.6 | PASSED | `-k "tc_005a"` | 0 | 40 passed, 13 skipped | 0 | 53 passed | Z | Shared limits below. |
| TC-005b | P01-T01.7 | PASSED | `-k "tc_005b"` | 0 | 43 passed, 2 skipped | 0 | 45 passed | Z | Shared limits below. |
| TC-006a | P01-T01.5, P01-T02.2 | PASSED | `-k "tc_006a"` | 0 | 9 passed, 6 skipped | 0 | 15 passed | Z, I, J | Seven application tables at head `0002`. P0-DATA-003 stays OPEN. |
| TC-006b | P01-T01.5, P01-T02.2 | PASSED | `-k "tc_006b"` | 0 | 321 passed, 224 skipped | 0 | 545 passed | Z, J | P0-DATA-003 stays OPEN. |
| TC-007a | P01-T02.3 | PASSED | `-k "tc_007a"` | 0 | 32 passed | 0 | 32 passed | Z | Shared limits below. |
| TC-007b | P01-T02.3 | PASSED | `-k "tc_007b"` | 0 | 36 passed | 0 | 36 passed | Z | Shared limits below. |
| TC-007c | P01-T02.4 | PASSED | `-k "tc_007c"` | 0 | 31 passed | 0 | 31 passed | Z | Shared limits below. |
| TC-007d | P01-T02.4 | PASSED | `-k "tc_007d"` | 0 | 10 passed, 1 skipped | 0 | 11 passed | Z | Shared limits below. |
| TC-007e | P01-T02.4 | PASSED | `-k "tc_007e"` | 0 | 24 passed | 0 | 24 passed | Z | Shared limits below. |
| TC-007f | P01-T02.5 | PASSED | `-k "tc_007f"` | 0 | 24 passed, 1 skipped | 0 | 25 passed | Z | Shared limits below. |
| TC-007g | P01-T02.5 | PASSED | `-k "tc_007g"` | 0 | 25 passed | 0 | 25 passed | Z | Shared limits below. |
| TC-007h | P01-T02.7 | PASSED | `-k "tc_007h"` | 0 | 11 passed, 9 skipped | 0 | 20 passed | Z, Q | Confirm source-line scope and two late-session warnings under P1-D14. |
| TC-007i | P01-T02.9 | PASSED | `-k "tc_007i"` | 0 | 18 passed, 12 skipped | 0 | 30 passed | Z, T | Synthetic CSV only. Registry rows created through the service API. |
| TC-008a | P01-T02.6 | PASSED | `-k "tc_008a"` | 0 | 23 passed, 3 skipped | 0 | 26 passed | Z | Shared limits below. |
| TC-008b | P01-T02.6 | PASSED | `-k "tc_008b"` | 0 | 9 passed, 4 skipped | 0 | 13 passed | Z | Shared limits below. |
| TC-008c | P01-T02.6 | PASSED | `-k "tc_008c"` | 0 | 37 passed, 2 skipped | 0 | 39 passed | Z | Shared limits below. |
| TC-008d | P01-T02.6 | PASSED | `-k "tc_008d"` | 0 | 13 passed, 13 skipped | 0 | 26 passed | Z | Shared limits below. |
| TC-008e | P01-T02.8 | PASSED | `-k "tc_008e"` | 0 | 9 passed, 9 skipped | 0 | 18 passed | Z | Shared limits below. |
| TC-009a | P01-T03.1 | PASSED | `-k "tc_009a"` | 0 | 12 passed, 2 skipped | 0 | 14 passed | Z | Shared limits below. |
| TC-009b | P01-T03.1 | PASSED | `-k "tc_009b"` | 0 | 12 passed, 2 skipped | 0 | 14 passed | Z | Shared limits below. |
| TC-009c | P01-T03.1 | PASSED | `-k "tc_009c"` | 0 | 4 passed, 3 skipped | 0 | 7 passed | Z | Shared limits below. |
| TC-009d | P01-T03.1 | PASSED | `-k "tc_009d"` | 0 | 3 passed, 3 skipped | 0 | 6 passed | Z | Shared limits below. |
| TC-010a | P01-T04.1, P01-T04.2 | PASSED | `-k "tc_010a"` | 0 | 17 passed | 0 | 17 passed | Z, W | Offline CSV and mock adapters only. |
| TC-010b | P01-T04.3 | PASSED | `-k "tc_010b"` | 0 | 35 passed | 0 | 35 passed | Z, X | In-process scripted transport only. TLS behaviour remains NOT VERIFIED. |
| TC-010c | P01-T04.3 | PASSED | `-k "tc_010c"` | 0 | 7 passed | 0 | 7 passed | Z, X | In-process scripted transport only. Wire logging remains NOT VERIFIED. |
| TC-010d | P01-T04.4 | PASSED (documented review, no automated test) | `-k "tc_010d"` | 5 | no test selected | 5 | no test selected | Z, X | D13 admission is BLOCKED for both candidates. |
| TC-010e | P01-T04.5 | BLOCKED | `-k "tc_010e"` | 5 | no test selected | 5 | no test selected | Z, X | Project owner to explicitly reopen D13 with dated primary evidence and written rights. |
| TC-010f | P01-T04.6 | PASSED | `-k "tc_010f"` | 0 | 13 passed, 9 skipped | 0 | 22 passed | Z | Registry via service API and adapter injection. Console has no adapter. |
| TC-011a | P01-T02.1, P01-T02.9, P01-T04.6 | PASSED | `-k "tc_011a"` | 0 | 184 passed, 38 skipped | 0 | 222 passed | Z | Mock sinks for future operations. Permission tests assume a non-root runner. |
| TC-011b | P01-T02.1, P01-T04.6 | PASSED | `-k "tc_011b"` | 0 | 50 passed, 5 skipped | 0 | 55 passed | Z | Permission tests assume a non-root runner. |
| TC-011c | P01-T02.1, P01-T04.6 | PASSED | `-k "tc_011c"` | 0 | 163 passed, 7 skipped | 0 | 170 passed | Z | Permission tests assume a non-root runner. |

S means SQLite with the PostgreSQL URL unset. P means the PostgreSQL-enabled run, which includes SQLite and the disposable cluster. Every S skip is a PostgreSQL-parametrized case with reason `BLOCKED: no disposable PostgreSQL instance`. The P run has zero skips. Evidence letters refer to the [Phase 1 evidence log](PROGRESS.md#phase-1-evidence-log).

- Test names may carry more than one ID. Rows overlap and do not sum to the suite total.
- TC-010d is a documented evidence review with no automated test. Pytest exit 5 means no test was selected. Its result is the [D13 admission record](DATA_SOURCES.md#d13-admission-record--2026-12-06).
- TC-010e has no test because the adapter does not exist. The adapter check remains BLOCKED under D13, and exit 5 records only that pytest selected no test. The unblock condition is an explicit project owner decision reopening D13 with dated primary evidence and written rights. [D13 admission record](DATA_SOURCES.md#d13-admission-record--2026-12-06)

PASSED refers to local evidence unless the row specifies documented review. There are no FAILED local acceptance cases. The negative control deliberately injects a failure. NOT VERIFIED items appear in the limits and remote CI record.

## Child tasks

The reviewer evidence covers 23 DONE tasks on the local engines, including the documented D13 review. The one conditional task remains BLOCKED. IDs below follow the canonical child-task checklist. The milestone also repeats TC-004e and TC-007i in the composed smoke. [Development plan](DEVELOPMENT_PLAN.md#phase-1-implementation-checklist) · [Traceability matrix](REQUIREMENTS_TRACEABILITY.md#p01-t04-milestone-evidence--2026-12-06)

| Child ID | Status | Acceptance tests |
|---|---|---|
| P01-T01.1 | DONE | TC-004a |
| P01-T01.2 | DONE | TC-004b |
| P01-T01.3 | DONE | TC-004c |
| P01-T01.4 | DONE | TC-004d |
| P01-T01.5 | DONE | TC-006a, TC-006b |
| P01-T01.6 | DONE | TC-005a |
| P01-T01.7 | DONE | TC-005b |
| P01-T01.8 | DONE | TC-004e |
| P01-T02.1 | DONE | TC-011a, TC-011b, TC-011c |
| P01-T02.2 | DONE | TC-006a, TC-006b |
| P01-T02.3 | DONE | TC-007a, TC-007b |
| P01-T02.4 | DONE | TC-007c, TC-007d, TC-007e |
| P01-T02.5 | DONE | TC-007f, TC-007g |
| P01-T02.6 | DONE | TC-008a, TC-008b, TC-008c, TC-008d |
| P01-T02.7 | DONE | TC-007h |
| P01-T02.8 | DONE | TC-008e |
| P01-T02.9 | DONE | TC-007i, TC-011a |
| P01-T03.1 | DONE | TC-009a, TC-009b, TC-009c, TC-009d |
| P01-T04.1 | DONE | TC-010a |
| P01-T04.2 | DONE | TC-010a |
| P01-T04.3 | DONE | TC-010b, TC-010c |
| P01-T04.4 | DONE | TC-010d |
| P01-T04.5 | BLOCKED | TC-010e |
| P01-T04.6 | DONE | TC-010f, TC-011a, TC-011b, TC-011c |

## Remote CI evidence

The reviewer read GitHub Actions run `47594692329` with the owner's explicit permission. Its head was `b7b63b6` and the overall workflow conclusion was failure. Job `checks (3.12)` completed every step on CPython 3.12.16, including the PostgreSQL 16 CI service, `uv sync --frozen --extra postgres` and `make ci`. Pytest reported “1342 passed in 49.65s” with no skip reported. The migration check reported “560 passed, 782 deselected in 40.63s”. [Reviewer evidence Y](PROGRESS.md#phase-1-evidence-log)

Job `checks (3.13.9)` failed at `actions/setup-python@v5` before installation or any check because the exact interpreter was unavailable for x64 on Ubuntu 26.04. P1-D23 fixes the runner image selection by pinning `ubuntu-24.04`. Locally there is only indirect evidence: a unit test asserts that the workflow names `ubuntu-24.04`, and the public runner manifest lists CPython 3.13.9 for Ubuntu 24.04. Corrected 2026-12-07. Both jobs passed with the pin at `598d1ea` on `origin/master`. [P1-R1 evidence](PROGRESS.md#p1-r1-remote-ci-evidence) [Reviewer evidence Y](PROGRESS.md#phase-1-evidence-log) · [Implementation decisions](DECISIONS.md#phase-1-implementation-decision-records)

## Standing limits

1. **Remote CI (corrected 2026-12-07).** At `b7b63b6` the Python 3.12 job passed and 3.13.9 failed at interpreter setup (evidence Y). At `598d1ea` on `origin/master`, both jobs passed with the P1-D23 runner pin. The reviewer read the job and step conclusions only. [P1-R1 evidence](PROGRESS.md#p1-r1-remote-ci-evidence)
2. **Python 3.12 locally.** NOT VERIFIED. It is absent on the development machine. Local evidence is CPython 3.13.9 only.
3. **Provider admission.** P01-T04.5 and TC-010e are BLOCKED under D13. Phase 1 made no credentialed or live provider call. The reviewer verified the bounded transport only against an in-process scripted transport. TLS behaviour and wire logging are unverified until a provider is admitted.
4. **C6.** Synthetic fixtures only. The PLAN §25 / G1 actual-file exercise is out of scope and remains undone. Phase 1 imported, parsed or copied no restricted file. P0-DATA-003 stays OPEN.
5. **PostgreSQL.** The reviewer used a disposable local PostgreSQL 16.4 cluster created for this project. Evidence Y gives detailed PostgreSQL results for Python 3.12 at `b7b63b6`. At `598d1ea`, both CI jobs passed the PostgreSQL-enabled workflow. Per-job counts were not verified (corrected 2026-12-07).
6. **Permissions.** Permission tests assume a non-root runner.
7. **Registry setup (corrected 2026-12-07).** The original console check used the service API to create the rows required by `data import` and `data sync`. P01-RW2 now exposes profile, instrument and series registration through the CLI. [First import](../README.md#first-import)
8. **Sync adapter.** `data sync` works only with an adapter injected by a Python caller. The console script has none and returns `PROVIDER_NOT_CONFIGURED`.

## Items for the independent reviewer to confirm

The decision records ask the independent reviewer to confirm the entries below at the Phase 1 gate. P1-D03 has a separate owner instruction and confirmation request. [Implementation decisions](DECISIONS.md#phase-1-implementation-decision-records)

- P1-D01 · Series definition identity
- P1-D02 · Session profile identity and rules
- P1-D04 · Rights policy inputs and private grants file
- P1-D05 · Private rights log file
- P1-D06 · Market input states and constraints
- P1-D07 · Append-only enforcement in the database
- P1-D08 · CSV parser boundary
- P1-D09 · Row and session validation order
- P1-D10 · Finality evaluation order
- P1-D11 · Revision planning, content hash and request identity
- P1-D12 · Transactional write path
- P1-D13 · Visibility marker, recovery and writer serialization
- P1-D14 · CSV import pipeline, preview and whole-file rejection
- P1-D15 · Point-in-time daily query
- P1-D16 · Guarded access to preview, import and daily query
- P1-D17 · Local import command
- P1-D18 · Weekly and monthly bars computed on read, part 1
- P1-D19 · Period references, knowledge time and replay
- P1-D20 · Provider contract, CSV and mock adapters
- P1-D21 · Bounded transport and provider admission hold
- P1-D22 · Local sync command and provider batches
- P1-D23 · CI runner image pinned to ubuntu-24.04

- TC-007h — confirm the planner's ruling that the four required locations are source lines and the fixture's two additional file-level `LATE_SESSION` warnings are correct. [P1-D14](DECISIONS.md#phase-1-implementation-decision-records) · [Reviewer evidence Q](PROGRESS.md#phase-1-evidence-log)
- P1-D03 · Exact retry and the rights log — confirm the owner's 2026-12-06 interpretation. An exact retry rechecks rights and records a durable ALLOW or DENY. The permitted retry returns the prior receipt with zero new market writes and no new receipt. [P1-D03](DECISIONS.md#phase-1-implementation-decision-records)

### Low-severity notes from slice reviews

- Receipt `evidence` keeps `version: 1` while carrying the optional `allow_zero_range`.
- `services/csv_import.py` and `services/syncing.py` use `assert` for type narrowing.
- An IMPORT ALLOW is logged even when receipt output is then denied.
- `cli/data.py` imports the private `_config` from `database/migrations.py`.
- `_available_at` may overflow at the maximum datetime with a positive grace.
- The transport maps unexpected exceptions to `PROVIDER_UNAVAILABLE`.
- An HTTP-date `Retry-After` is honoured only with a `Date` header.
- `PeriodQueryService` builds its own `ProfileService` with the system clock.
- Sync argument errors print usage without the `error: invalid arguments` line the other commands print.
- The sync path constructs an unused CSV import service and reuses the “before importing data” wording of `SCHEMA_NOT_READY`.

The original submission results above use the reviewer's observations on both engines. Independent review was pending when this report was submitted on 2026-12-06. See the P1-R1 result below. [Gate submission](PROGRESS.md#phase-1-gate-submission--2026-12-06) · [Review instructions](../reviewer.md)

## Review P1-R1 and remediation

On 2026-12-06 the P1-R1 reviewer recommended **APPROVED WITH CONDITIONS**. At that time Phase 1 was **submitted for independent review**. The original submission covered 24 child tasks, 36 TC/AC pairs and 23 decisions. The owner’s remediation plan adds five tasks, five acceptance pairs and five decisions. The dated handoff below records the implementation and verification of those pairs. [Owner decisions, remediation tasks and CI evidence](PROGRESS.md#review-p1-r1-and-remediation--2026-12-07)

### Remediation verification · 2026-12-07

The installed command reproduced the [first import](../README.md#first-import) from an empty SQLite directory. It registered the calendar, enabled the instrument, registered the series and inserted seven synthetic rows. Three guarded reads printed the documented daily, weekly and monthly bars, including incomplete periods. TC-004g also checks the printed values and finality against hand-written expectations.

| Re-review command | Implementer's SQLite result on this slice |
| --- | --- |
| `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` | Exit 0. Ruff lint and formatting, mypy and the tracked secret scan passed. Pytest reported 1404 passed and 446 skipped. |
| `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL .venv/bin/python -m pytest -q -k "tc_004g"` | Exit 0. 1 passed, 0 skipped, 1849 deselected. |
| `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL .venv/bin/python -m pytest -q -k "tc_004f or tc_004g or tc_007j or tc_009e or tc_011d"` | Exit 0. 105 passed, 84 skipped, 1661 deselected. |

Phase 1 is **submitted for independent re-review**. A different reviewer must examine `92d0c44..HEAD` before the owner's decision. The handoff records each task selection, the acceptor’s earlier PostgreSQL measurement and the outstanding checks. [Remediation evidence and handoff](PROGRESS.md#remediation-evidence-and-handoff--2026-12-07)

## Exit audit and remediation · 2026-12-07

The independent exit audit at `7cc500d` recommended **REJECTED** with three HIGH findings in finality, availability and source identity, one MEDIUM and one LOW. The owner authorized their correction inside Phase 1. The results above predate that audit and do not cover the corrected paths. The author's corrections, regression cases TC-007k, TC-007m, TC-008f and TC-010g, measurements on both stores and the effect on earlier receipts are in the [remediation handoff](PHASE_1_AUDIT_REMEDIATION_HANDOFF.md). Independent re-review and the owner's decision are pending. [Audit](reviews/V1_GATE_1_AUDIT_REPORT.md) · [Gate ledger](PROGRESS.md#phase-1-exit-audit-and-remediation-of-v1-g1-001-to-v1-g1-005--2026-12-07)
