# Requirement register

V1 proposal · pending independent review · [Documentation index](INDEX.md)

Normative V1 bundles derived from [PLAN](../PLAN.md). Each bundle inherits the enumerated fields, cases and controls of its cited sections and the referenced design. Use the [matrix](REQUIREMENTS_TRACEABILITY.md) to locate verification.

## Boundaries

GOV = planning, FR = functional, NFR = cross-cutting. P00 is the prerequisite for G1. Everything below is mandatory within its scope except explicitly conditional parts. Proposals resolving unspecified behavior require review in [Decisions](DECISIONS.md). Later releases have separate gates.

| ID | PLAN § | Required behavior |
|---|---|---|
|GOV-001|6,30|Preserve and inventory existing work, inspect environment and supplied data|
|GOV-002|1–6,30–31|Document V1 boundaries, methods, storage, diagrams, tradeoffs and V2–V5 gates|
|GOV-003|6,27,30–31|Document persistent agent rules, plan, risk ownership and review gate|
|NFR-STACK-001|4–5|Provide compatible Python, package layout, locked dependencies, config and offline local baseline|
|FR-DATA-001|1,7,15|Resolve spot identity, immutable series, units and session profiles|
|NFR-DB-001|4,15,23|Provide portable migrations, integrity, exact prices, aware timestamps and revisions|
|FR-DATA-002|7|Parse all file aliases, formats and ordering and expose quality receipts|
|FR-DATA-003|7,14|Idempotent overlap, corrections, audit and withdrawals|
|FR-DATA-004|7,12|Derive weekly and monthly candles from complete sessions|
|FR-DATA-005|8|CSV, mock and conditional verified external adapter with health, resilience and freshness|
|NFR-RIGHTS-001|5,8,23|Enforce usage rights at import, retention and each disclosure|
|FR-IND-001|9.1|All specified MA periods, slopes, distances and crosses|
|FR-IND-002|9.2|Wilder RSI, MACD lines, stochastic and ROC|
|FR-IND-003|9.3|ATR, ATR%, DI/DX/ADX, bands, volatility and reliable-volume gating|
|FR-SWING-001|9.4|Pivots and both ZigZags with separate extreme and confirmation times|
|FR-IND-004|9.2|Detect confirmed RSI and MACD divergences|
|FR-STRUCT-001|9.5|Labels, BOS, CHoCH, range and failed breaks with configurable confirmation|
|FR-FIB-001|10.1–2|Both orientations, signed extensions, ratios and provisional state|
|FR-FIB-002|10.3–4|Short, medium, long, manual slots and reasoned persistent lifecycle|
|FR-ZONE-001|11|All price evidence, clustering, reaction counts and independent confluence|
|FR-TREND-001|12|Independent multi-timeframe components, scores and six classes|
|FR-SCEN-001|13|Three conditional paths with frozen evidence, contradictions, targets and expiry|
|NFR-QUANT-001|3,9–13,24|Pure Python-owned, versioned, configurable and reproducible calculations|
|FR-HIST-001|14–15|Atomic immutable snapshots and complete provenance|
|FR-HIST-002|14|Evaluate open targets and scenarios only when eligible|
|FR-HIST-003|14|Continuous incremental runs and comparison reports|
|NFR-PIT-001|3,14,24|Honor as-of, finality, availability and stable history|
|FR-BT-001|16|Sequential isolated decisions at historical cutoffs|
|FR-BT-002|16|All accuracy metrics, denominators, intervals, horizons and censoring|
|FR-BT-003|16|Time splits, purging, baselines, sensitivity and sealed holdout|
|FR-API-001|17|Versioned registry, probes, data, analysis and query contracts|
|FR-API-002|17|Import, sync, run, report, backtest and manual endpoints with safe status|
|NFR-SEC-001|23|Secrets, auth, administrative roles, CORS, upload and injection protections from first write|
|FR-UI-001|18|Overview, chart and Fibonacci analyzer use backend outputs|
|FR-UI-002|18|Continuous, backtest, management and AI pages|
|FR-AI-001|19|Versioned typed context, OpenAI-compatible and mock providers, validated grounded claims|
|FR-AI-002|18–19|Bilingual grounded explanations, comparisons, chat and exports|
|FR-REPORT-001|19,21|Reproducible four-format bilingual reports with mandatory metadata|
|FR-AUTO-001|20|Daily, weekly, monthly and annual workflows gated by finality|
|FR-BOT-001|20|All commands, event rules, preferences, cooldown, retries and history|
|FR-CLI-001|22|All phase-delivered commands use shared services and useful exit codes|
|NFR-OPS-001|23,26|Local SQLite and private Compose deployment, health, observability and recovery|
|NFR-PERF-001|23,26|Bound workload and record performance limits|
|NFR-QA-001|24,26–28|Unit, integration, regression, type, lint, secret and vulnerability gates|
|FR-RELEASE-001|25,28–29,31.2|Initial actual-file acceptance and simulated incremental replay|
|NFR-DOC-001|5,26–29|Runnable guide, architecture, schema, API, milestones and honest release evidence|
|NFR-SCOPE-001|1,3,31|Decision support only, future capabilities gated, shared services|

## Conditional and unresolved

- External market adapter required if suitability, license and access verified. Credential-free CSV and mock workflows always required. Telegram and LLM implementations tested with mocks, live verification separately recorded.
- Reliable-volume inputs only. Intraday, PDF, native TA-Lib and execution-aware strategy simulation are optional or deferred. No automatic execution. No live claim based on delayed reconstruction.
- Source use, session profile and actual-file G1 are gated by D02–D04. Stack compatibility, operating targets, identity and language rules require review. See [open decisions](DECISIONS.md).

## Future requirements

- V2-ASSET-001 — [Multi-asset analysis](MULTI_ASSET_DESIGN.md), gate G2 in the [roadmap](PRODUCT_ROADMAP.md).
- V3-VINTAGE-001 — [Macro and fundamentals](MACRO_FUNDAMENTAL_DESIGN.md), gate G3 in the [roadmap](PRODUCT_ROADMAP.md).
- V4-MODEL-001 — [AI market intelligence](AI_INTELLIGENCE_DESIGN.md), gate G4 in the [roadmap](PRODUCT_ROADMAP.md).
- V5-AGENT-001 — [Agentic investment research](MCP_ARCHITECTURE.md), gate G5 in the [roadmap](PRODUCT_ROADMAP.md).
