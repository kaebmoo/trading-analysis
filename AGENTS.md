# Instructions for repository agents

Repository policy · G0 approved · Owner authorized Phase 1 (P01-T01 to P01-T04) on 2026-12-05 within C6, C7 and the [recorded limits](docs/PROGRESS.md) · Phase 1 exit approved by the owner under C6 on 2026-12-08 following R4 · Phase 2 requires separate owner authorization · [Documentation index](docs/INDEX.md)

Applies to the entire trading-analysis repository. Phase 1 is closed within its approved synthetic-data scope. Await explicit owner authorization of the Phase 2 scope before implementation. Approval must be explicit and recorded.

## Start or resume

1. Read this file, all of [PLAN.md](PLAN.md), [progress](docs/PROGRESS.md), [development plan](docs/DEVELOPMENT_PLAN.md), [decisions](docs/DECISIONS.md), [architecture](docs/ARCHITECTURE.md) and [methodology](docs/ANALYSIS_METHODOLOGY.md). Read relevant data, security and method contracts before changing anything.
2. Inspect git status, existing files, prior test evidence, review findings and current authorization. The owner's explicit session restrictions govern scope. PLAN is the master specification. Approved decision records explain refinements. The register and matrix operationalize PLAN. Drafts, sample commands, prompt.md and reviewer.md never authorize another phase.
3. Confirm the latest approved gate. Resume the first authorized unfinished canonical task. If approval is absent, work only on authorized review or documentation. Record conflicting requirements and escalate material decisions. Do not change approved formulas, methodology, architecture, rights or gates silently.

## Mandate and boundaries

Decision support only. V1 is XAU/USD spot. V2 adds assets, V3 macro and fundamentals, V4 intelligence, V5 controlled MCP, research and read-only portfolio monitoring. No order execution, brokerage or premature future functionality. See [roadmap](docs/PRODUCT_ROADMAP.md). Use trading_analysis as proposed package and trading-analysis as CLI. Preserve generic identity, units, source-specific calendars, provider contracts and data rights.

## Implementation rules after authorization

- Follow PLAN §4–5. Typed Python, explicit units and UTC-aware times. Use snake_case, small pure functions, annotated public interfaces, documented error types, Ruff formatting and mypy. Prefer existing dependencies. Pin verified versions. Keep UI, HTTP, CLI and workers thin. Inject clocks, storage and network adapters.
- Python owns deterministic calculations. Follow approved seeds and boundaries. No silent gap filling, futures substitution, score-to-probability conversion or pre-confirmation signal. Preserve candidate status, source availability, revision manifests, configuration and engine versions. Append sealed history. Separate live, strict replay, reconstructed and synthetic evidence.
- Fail closed on access and licensing. Keep uploads inert. Use parameterized SQL, migrations and transactions, no secret logging. LLM reads authorized verified evidence only. CSV and deterministic reports must work without keys.
- Preserve unrelated work. Never stage raw data, sensitive price excerpts, private files, credentials, generated databases or temporary scripts. The current raw CSV and local quality report are restricted. Inspect untracked files too. Do not use broad staging. No commit, push, destructive Git operation, deletion of user data, external messages or credentialed live checks without authorization.

## Task and phase discipline

Define test/acceptance IDs before implementation. Mark IN_PROGRESS, then DONE only with verified evidence. Test financial calculations against independent hand fixtures. Prefix equivalence at T, stable confirmed points, immutable history, idempotency and ambiguity tests are mandatory. Use mocks and synthetic fixtures in CI. Run applicable unit, integration, regression, lint, typing and security checks. Document skips and resolve failures.

Update progress, task ledger, matrix, relevant contracts, user instructions, decision and risk records. For a blocker record scope, evidence, owner and unblock condition. Continue authorized independent tasks. For a material change show old/new behavior, version, migration and regression impact and seek approval before implementing it.

Submit evidence for independent review following [reviewer.md](reviewer.md). Resolve all CRITICAL/HIGH findings, rerun verification and obtain explicit owner approval **before each next phase**. Never self-approve. At session end record Git state, commands/results, remaining issues, gate, approver evidence if any and earliest permitted action. Preserve tracked and untracked originals.
