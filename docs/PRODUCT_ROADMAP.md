# Product releases and approval gates

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

Maps PLAN §31 and the expanded brief to [V1 tasks](DEVELOPMENT_PLAN.md) and conceptual [extension points](EXTENSIBILITY.md).

## G0 and G1

Phase 0 establishes the design for independent review. G0 is approved. On 2026-12-05 the owner authorized Phase 1 (P01-T01 to P01-T04) within C6, C7 and the recorded limits. Phase 2 requires separate owner authorization after independent review of Phase 1. See [Progress](PROGRESS.md) for both decisions. Phases 1–9 deliver V1.0, spot gold technical analysis from import through scheduled and interactive research. G1 requires every mandatory V1 criterion and the actual-file replay in [Acceptance criteria](ACCEPTANCE_CRITERIA.md). Conditional integrations carry separate readiness labels.

## Sequential future gates

Each release requires prior gate evidence and separate approval of requirements, dependencies, thresholds and a costed implementation plan. Re-run all preceding release regressions. No dates, builds or live credentials are committed. The brief expands §31 with ETFs, other commodities, issuer analysis, forecasting and portfolio risk.

### V2.0 · Multi-asset analysis

V2-ASSET-001 depends on the V1 gate, licensed feeds, calendars and adjustment policies. See the [domain design](MULTI_ASSET_DESIGN.md).

**G2** — Ingest, analyze, snapshot and retrieve SET, Thai and US equities, ETFs, XAG/USD, FX, crypto and an additional commodity. Demonstrate isolation, FX, half days, DST, 24/7, split, missing volume and correction replay.

### V3.0 · Macro and fundamentals

V3-VINTAGE-001 depends on the V2 gate, rights, series/maturity definitions, event calendars, filings and vintage archives. See the [domain design](MACRO_FUNDAMENTAL_DESIGN.md).

**G3** — Source-check every named series and fundamental metric. Replay before release, publication, revision and restatement. Distinguish scheduled, missing and stale. Reproduce aligned correlations.

### V4.0 · AI market intelligence

V4-MODEL-001 depends on the V3 gate, permitted news, labels, model registry, predeclared evaluation and calibration thresholds. See the [domain design](AI_INTELLIGENCE_DESIGN.md).

**G4** — Trace report claims, reproduce sentiment/regimes/forecasts, meet approved holdout baselines and calibration bounds, reject injection and handle delayed news or outage.

### V5.0 · Agentic investment research

V5-AGENT-001 depends on the V4 gate, stable services, approved MCP target, holdings rights and bounded identity/workflow policies. See the [domain design](MCP_ARCHITECTURE.md) and [portfolio boundary](PORTFOLIO_DESIGN.md).

**G5** — Retrieve historical evidence via approved client. Reject bad arguments and cross-portfolio access. Replay risk and scheduled research with audit, recovery and deduplication. No trading permissions.
