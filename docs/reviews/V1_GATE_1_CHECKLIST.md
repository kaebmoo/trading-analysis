# Phase 1 gate approval checklist

**2026-12-07 · master at `7cc500d` · Gate recommendation REJECTED · owner decision pending.** E1–E9 and findings 001–005 refer to the [independent audit](V1_GATE_1_AUDIT_REPORT.md). Scope is the Phase 1 exit. The release G1 exercise is identified separately below.

## Gate criteria

| Mandatory criterion | Evidence | Audit status / remaining condition |
|---|---|---|
| G0, explicit Phase 1 authority and rework scope | PROGRESS owner entries 2026-12-05/07, C1–C5 verified at design, C6/C7 standing, D24–28 | VERIFIED for P01 and RW1–5 only. |
| Four parent milestones, applicable child acceptances and regression evidence | 24 original children including one conditional hold, five RW tasks, 41 TC/AC pairs below | FAILED overall. E6 contradicts acceptance on finality, chronology and source identity. |
| Offline installation/use, registry configuration, command evidence and fail-closed rights | E1, E2, E7, E8. E8 repeated a clean install offline with populated cache. | VERIFIED locally. Optional components and current remote environment have separate limits. |
| Three registry then seven total application tables, portability and rollback | E2, 560 TC-006 cases, E5 data transaction rollback | VERIFIED for both SQLite and the disposable PostgreSQL 16.4 store. P0-DATA-003 retains later snapshot work. |
| Import, correction, publication, retry, prefix and period reproducibility | E2–E6, immutable IDs, hand-derived aggregates and cutoff cases | FAILED. 001–003 require fixes and new end-to-end fixtures on both stores. |
| Conditional external adapter disposition | D13 admission table, P01-T04.4/.5 | VERIFIED hold. Owner/data lead need dated primary evidence and written rights for TC-010e. |
| Quality checks, CI failure control and current verification limits | E1/E2/E8/E9. Historical CI job conclusions at `598d1ea`. | VERIFIED local checks. Remote CI at current HEAD and local Python 3.12 NOT_VERIFIED. |
| Updated instructions, traceability, risks and decisions | README walkthrough, decision and acceptance additions predate RW code, dated reviewer/acceptor results | PARTIALLY_VERIFIED. Fix stale AC sentence (005), reconcile private evidence (004) and record dispositions under owner control. |
| Independent review, no unresolved CRITICAL/HIGH findings, explicit handling of lower severities | P1-R1, its dated addendum and this audit | FAILED. Independent re-review completed, three HIGH findings open. One MEDIUM and one LOW finding need disposition. |
| Owner decision after re-review and separate next-phase scope | No Phase 1 sign-off or Phase 2 authorization in current gate ledger | PENDING OWNER. C7 and D07 also block Phase 2. [Readiness report](V1_PHASE_2_READINESS_REPORT.md) |
| Product G1, if requested as a release gate | PLAN §§25, 31, AC-045 and [actual-file checklist](../ACCEPTANCE_CRITERIA.md#g1-actual-file-exercise) | NOT_APPLICABLE to Phase 1 exit. V1 Phase 1–9 acceptance, rights/calendar clearance, real-file snapshot and ten outputs, six incremental assertions in isolation, final review and owner decision remain outstanding for release. |

## Requirement coverage

All eight primary Phase 1 bundles were examined. Three are VERIFIED, one PARTIALLY_VERIFIED and four FAILED against the combined evidence. Each shared control below is scoped to its Phase 1 contribution. Final milestones in later phases remain due. Test suffixes have the matching AC number. The [project matrix](../REQUIREMENTS_TRACEABILITY.md) defines the primary owners.

| Requirement | Approved tasks | Implementation and automated test reference | Acceptance evidence, status and residual limit |
|---|---|---|---|
| NFR-STACK-001 | T01.1–.4/.8, T02.9, T04.6, RW5 | pyproject, uv.lock, Makefile, CI workflow, core/settings, CLI. test_environment, test_ci_workflow, test_phase1_offline_smoke | PARTIALLY_VERIFIED. E1/E7–9, clean installs and local quality controls pass. CI metadata at current HEAD unavailable in this audit. |
| FR-DATA-001 | T01.6/.7, T04.4, RW2 | domain/registry, domain/sessions, services/registry and profiles. test_registry_resolver, test_profile_resolver, test_sessions, test_cli_registry | VERIFIED for synthetic spot identity, explicit units, profile lookup, calendar, ambiguous and inactive instruments, distinct sources and futures rejection. E2/E7. Real source admission held. |
| NFR-DB-001 | T01.5, T02.2/.8, T03.1 | alembic/versions/0001_registry and 0002_market_input, database/schema and types, market repository. test_schema_reflection, test_constraints_market, test_migration_rollback | VERIFIED for physical schema, dual-store constraints, exact storage, transactional failure and read-only aggregation. E2/E3/E5. Research eligibility is assessed separately below. |
| FR-DATA-002 | T02.3–.5/.7/.9, RW4 | csv_parser, validators/rows and sessions, domain/finality, services/csv_import. test_csv_parser, test_row_validator, test_finality, test_import_receipt | FAILED. Ordinary parsing, zero volume vs NULL, partitions and reporting pass E2/E3/E7. Rejected later witness still certifies a close (001). Optional percent fails to reach private receipt (004). TC-001 is historical inspection under a different authorization. |
| FR-DATA-003 | T02.6–.8, T03.1, T04.6, RW3 | domain/revisions, services/importing, market_query. test_revision_writer, test_revision_recovery, test_daily_query, both prefix-equivalence regressions | FAILED end-to-end historical integrity. E2/E3/E5 verify append, correction, withdrawal, pinned replay and retry for sound evidence. E6 finds backdated visibility and an untraceable mixed edition (002/003). |
| FR-DATA-004 | T01.7, T02.4/.5, T03.1, RW3 | domain/periods, services/period_query. test_session_validator, test_period_query, test_period_query_revisions | FAILED end-to-end period finality (001). E2/E4 verify calendar grouping, price arithmetic, volume policy, incomplete edges, closures and read-only references for eligible children. |
| FR-DATA-005 | T04.1–.6, T02.9, RW4/5 | data/providers/base, csv_provider, mock_provider, transport and services/syncing. test_provider_contract, test_provider_transport, test_cli_data_sync | FAILED for multipage CSV composition (003). Offline mocks, half-open bounds, retry/caps and D13 disposition pass in their limited scope. TC-010e APPROVED_DEFERRED, no live provider verification. |
| NFR-RIGHTS-001 | T02.1/.9, T04.4/.6, RW1/3 | domain/rights, services/rights, guarded, audit_log and cli/show. test_import_rights, test_rights_service, test_audit_log, test_cli_data_show | VERIFIED within delivered local and mock boundaries. E2/E7 exercise grants, revocation/recheck, durable decisions, failures and redirected output. External rights and future real sinks remain unverified. |
| FR-CLI-001 | T01.8, T02.9, T04.6, RW1–5 | cli/main, data, registry, show. CLI integration tests and test_readme_walkthrough | VERIFIED for these commands, E2/E7. `data sync` needs an injected adapter, and CLI output inherits service eligibility defects. |
| NFR-SEC-001 | T01.2/.3, T02.1/.3/.9, RW1 | settings, bounded parser, grants and audit log. test_privacy_rules, test_csv_parser, test_cli_error_hints | VERIFIED for the prescribed Phase 1 local controls in E1/E2/E7/E8. HTTP, roles and service deployment remain with their later phases. |
| NFR-QA-001 | T01.4 and every milestone | CI workflow, Makefile, negative-control script, unit/integration/regression suite | PARTIALLY_VERIFIED. E1/E2/E8/E9 passed locally. E6 identifies three coverage gaps and exact-head remote CI was not retrieved. |
| NFR-PIT-001 | T02.5/.6/.8, T03.1, RW3 | market_query, period_query, revision writer and finality. test_prefix_equivalence_daily, test_prefix_equivalence_periods | FAILED. Both existing leakage mutants detected; E6 shows an early final read and premature period completion. Historical queries can faithfully reproduce a wrongly certified input. |
| NFR-DOC-001 | P01 exit, RW5 | README, Phase 1 summary, verification, decisions, progress, acceptance and matrix. test_readme_walkthrough | PARTIALLY_VERIFIED. E7 works from an empty directory. Finding 005 and the owner evidence in P1R-006 remain. |

## Individual TC/AC coverage

Each row binds its test to the responsible task, implementation and acceptance observations above. Counts are selected test names in the **executed dual-store suite** (JUnit E2). Cases can carry multiple IDs. A count includes shared/unit and applicable backend variants, and is not a count per backend. Automated names exist for 39 of 41 IDs. TC-010d is a documentary check, and TC-010e has a recorded conditional hold. The status rates the whole criterion where the independent probe extends the named test.

| TC = AC suffix | Task within P01 | Cases passed | Audit disposition and observed evidence |
|---|---|---:|---|
| 004a | T01.1 | 4 | PARTIALLY_VERIFIED. Exact pins, two clean ARM environments, same 58 distributions, imports, no TA-Lib requirement. Current CI 3.12 unverified. |
| 004b | T01.2 | 47 | VERIFIED. git check-ignore and index privacy assertions, including allowed synthetic files. |
| 004c | T01.3 | 39 | VERIFIED. Offline defaults, missing keys, typed invalid options. |
| 004d | T01.4 | 5 | PARTIALLY_VERIFIED. E9 failure control and clean rerun, E8 dependency scan, E1 static checks. Current remote runner unverified. |
| 004e | T01.8 | 21 | VERIFIED. Repeated migration and offline composed smoke. |
| 004f | RW2 | 74 | VERIFIED. Registry commands, state listing, duplicates, invalid and unready cases. |
| 004g | RW5 | 1 | VERIFIED. Hand-checked walkthrough and independent installed executable, E7. |
| 005a | T01.6 | 53 | VERIFIED. Scoped spot/series resolution, different bases/units and futures exclusion. |
| 005b | T01.7 | 45 | VERIFIED. Calendar editions, closure, shortened sessions, DST and explicit offsets. |
| 006a | T01.5/T02.2 | 15 | VERIFIED. Fresh/upgrade/downgrade schema reflection on both stores. |
| 006b | T01.5/T02.2 | 545 | VERIFIED. Keys, sealing, exact decimals/times, constraints and failed migration recovery. E5 extends transaction rollback. |
| 007a | T02.3 | 32 | VERIFIED parsing. BOM, quoting, K/M, signed percent and sorted source rows. Persistence gap 004 belongs to the full import contract. |
| 007b | T02.3 | 36 | VERIFIED. File validation, typed failures and size/row limits. |
| 007c | T02.4 | 31 | VERIFIED. Bad dates, numbers, OHLC, negative volume and zero-range policy. |
| 007d | T02.4 | 11 | VERIFIED. Conflicting and duplicate-key partition within a file, series isolation. |
| 007e | T02.4 | 24 | VERIFIED. Known closure vs unexplained gap, shortened/late/partial and no fabricated value. |
| 007f | T02.5 | 25 | FAILED in composition. Predicate passes at fixed S/E/B but E6 publishes evidence with capture later than the recorded receipt. |
| 007g | T02.5 | 25 | FAILED. 001 and 003 allow a rejected or spliced witness. |
| 007h | T02.7 | 20 | VERIFIED prescribed eight-row fixture, source-line issues vs two file warnings, stale preview and receipt counts. See separate optional evidence gap 004. |
| 007i | T02.9 | 30 | VERIFIED. Real entry point with synthetic input, retry, safe errors and counts, E7. |
| 007j | RW4 | 16 | VERIFIED. Importable sample, zero-valid warning, five displayed late sessions, full retained count. |
| 008a | T02.6 | 26 | VERIFIED prescribed transitions and content hashes. The legitimacy of incoming finality fails separately. |
| 008b | T02.6 | 13 | VERIFIED. Identical overlap, authorized successor, A→B→A and stale retry. E3. |
| 008c | T02.6 | 39 | VERIFIED. Writer-level administrative withdrawal, restore, reopening and predecessor constraints. |
| 008d | T02.6 | 26 | PARTIALLY_VERIFIED. Existing marker crash/retry and concurrent writer controls pass. The clock guard misses E6's earlier transition (002). |
| 008e | T02.8 | 18 | FAILED end-to-end availability. Ordinary pinned and truncated histories agree in E2/E3. E6 returns a future capture. |
| 009a | T03.1 | 14 | VERIFIED for supplied eligible inputs. E4 independently checks exact 1W/1M OHLCV. Intraday explicitly rejected. |
| 009b | T03.1 | 14 | FAILED end-to-end completeness. Missing-edge/DST/closure fixtures pass. E6 makes a final weekly candle with an invalidly confirmed child. |
| 009c | T03.1 | 7 | VERIFIED prescribed correction/withdrawal, children and references on replay. Admission defects carry into consumers. |
| 009d | T03.1 | 6 | VERIFIED normal concurrent and pending-marker periods, stable pinned references. Clock counterexample is tracked separately. |
| 009e | RW3 | 79 | VERIFIED CLI faithfully reproduces the service, rights recheck, both cutoff flags and empty output cases. |
| 010a | T04.1/.2 | 17 | PARTIALLY_VERIFIED. Static CSV/mock parity and range/latest/health pass. File-edition continuity fails across valid pages (003). |
| 010b | T04.3 | 35 | VERIFIED for scripted transport only. Timeouts, bounded retries, quota, cost and backoff. |
| 010c | T04.3 | 7 | VERIFIED for scripted validation, lateness and safe logging; live wire/TLS unverified. |
| 010d | T04.4 | — | VERIFIED documentary admission hold. Missing evidence blocks both candidates. No automated result or independent vendor attestation. |
| 010e | T04.5 | — | APPROVED_DEFERRED / BLOCKED under D13. Owner and data lead reopen only with evidence and written rights. |
| 010f | T04.6 | 22 | FAILED for multi-edition CSV sync. Mock replay and console errors pass. E6 exercises the actual offline adapter. |
| 011a | T02.1/.9, T04.6 | 222 | VERIFIED delivered rights matrix, denied access, output destinations and protected mock sinks. |
| 011b | T02.1, T04.6 | 55 | VERIFIED durable allow/deny, grant recheck, rollback independence. |
| 011c | T02.1, T04.6 | 170 | VERIFIED required logging failures block writes/output and the private-read exception works. |
| 011d | RW1 | 19 | VERIFIED fixed hints, unsafe audit directories, expected exit codes and zero writes. |

**Decision record.** The Phase 1 sign-off box remains open. Evidence needed for a new recommendation includes corrected current-revision results for 001–003, a lower-severity disposition, both-store regression results and an independent re-review. The owner alone records approval in PROGRESS.
