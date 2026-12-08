# Documentation index

Phase 1 · navigation · [Repository overview](../README.md)

Read [PLAN.md](../PLAN.md) as the master specification. The original Phase 0 packet contains 34 documents including this index and one private quality report. The [independent review register](REVIEW_REPORT.md) tracks the subsequent verdict and corrections. Status labels in the original packet describe the handoff. See [Progress](PROGRESS.md) for the current gate.

## Read first

- [Owner's original Phase 0 brief](PHASE_0_BRIEF.md) — historical input referenced as “the brief” in TC-002 and the roadmap. SHA-256 `07efe63bd9f3cc352b43f5b053fceff3a97a6e39607fa8eedb04a7feab6660bd`. Current authority is recorded in [Progress](PROGRESS.md).
- [R1 redacted copy](reviews/V1_PHASE_0_REVIEW_REPORT_R1_REDACTED.md) — findings in §15 and synthetic fixtures in Appendices A/B. Confirmed in R3.
- [Independent re-review R2](reviews/V1_PHASE_0_REVIEW_REPORT_R2.md)
- [Independent re-review R3](reviews/V1_PHASE_0_REVIEW_REPORT_R3.md) — C1 and C2 verified. Eight-table baseline.
- [Independent re-review R4](reviews/V1_PHASE_0_REVIEW_REPORT_R4.md) — notes N5–N7 and the eight-table baseline before the owner's amendment.
- [Independent re-review R5](reviews/V1_PHASE_0_REVIEW_REPORT_R5.md) — C1–C5 met at design level. G0 is approved. On 2026-12-05 the owner authorized Phase 1 (P01-T01 to P01-T04) within C6, C7 and the [recorded limits](PROGRESS.md). Phase 2 requires separate owner authorization after independent review of Phase 1.
- [Phase 1 independent review P1-R1](reviews/V1_PHASE_1_REVIEW_REPORT.md) — findings, owner decisions and remote CI evidence.
- [Independent Phase 1 exit audit](reviews/V1_GATE_1_AUDIT_REPORT.md) — REJECTED recommendation at `7cc500d`, with the [gate checklist](reviews/V1_GATE_1_CHECKLIST.md) and [Phase 2 readiness report](reviews/V1_PHASE_2_READINESS_REPORT.md).
- [Phase 1 exit audit remediation handoff](PHASE_1_AUDIT_REMEDIATION_HANDOFF.md) — author's corrections for V1-G1-001 to V1-G1-005, submitted for independent re-review.
- [Phase 1 pre-implementation baseline](PHASE_1_BASELINE.md) — scope, test coverage and open items at authorization.
- [Phase 1 summary](PHASE_1_SUMMARY.md) — deliverables, standing limits and review handoff.
- [Phase 1 verification report](PHASE_1_VERIFICATION_REPORT.md) — reviewer-observed results by acceptance test and child task.
- Current design, including the post-R5 [rights policy](SECURITY.md) — [seven-table decision](DECISIONS.md), [column dictionary and glossary](DATA_DICTIONARY.md), [finality rules](DATA_SOURCES.md), [acceptance checklist](ACCEPTANCE_CRITERIA.md) and [task dependencies](DEVELOPMENT_PLAN.md).
- [Phase 0 · Independent review packet](PHASE_0_SUMMARY.md)
- [trading-analysis](../README.md)
- [Instructions for repository agents](../AGENTS.md)

## Governance

- [Project charter](PROJECT_CHARTER.md)
- [Requirement register](REQUIREMENTS.md)
- [Product releases and approval gates](PRODUCT_ROADMAP.md)
- [V1 phased implementation plan](DEVELOPMENT_PLAN.md)
- [Requirements traceability matrix](REQUIREMENTS_TRACEABILITY.md)
- [Progress and review handoff](PROGRESS.md)
- [Architecture decisions and open approvals](DECISIONS.md)
- [Risk register](RISK_REGISTER.md)
- [Acceptance cases and independent review](ACCEPTANCE_CRITERIA.md)

## Architecture and evidence

- [System architecture and continuous analysis](ARCHITECTURE.md)
- [Product architecture across releases](EXTENSIBILITY.md)
- [Relational model and historical visibility](DATA_DICTIONARY.md)
- [Market data, sessions and provider selection](DATA_SOURCES.md)
- XAU/USD file inspection — local `DATA_QUALITY_REPORT.md` contains restricted source values
- [HTTP, CLI and dashboard contracts](API_DESIGN.md)
- [Security controls and trust boundaries](SECURITY.md)
- [Operating modes, scheduling and recovery](DEPLOYMENT.md)
- [Operational checks](OBSERVABILITY.md)

## Methods and verification

- [Phase 2 method decision proposal](PHASE_2_METHOD_DECISIONS.md) — M2 options, worked examples and fixtures for the pre-P02 C7 review. [Recorded D07 owner selections O1–O8](DECISIONS.md#d07-owner-selections-for-m2)
- [Calculation contract and trend classification](ANALYSIS_METHODOLOGY.md)
- [Fibonacci levels and persistent setups](FIBONACCI_METHODOLOGY.md)
- [Swing detection and confirmation](SWING_DETECTION_METHODOLOGY.md)
- [Structure, zones and conditional scenarios](MARKET_STRUCTURE_METHODOLOGY.md)
- [Walk-forward evaluation](BACKTESTING_METHODOLOGY.md)
- [Verification strategy](TESTING_STRATEGY.md)

## Later domains and compatibility

- [V2 · Instrument and market policies](MULTI_ASSET_DESIGN.md)
- [V3 · Releases, filings and historical vintages](MACRO_FUNDAMENTAL_DESIGN.md)
- [V4 · Evidence and statistical intelligence](AI_INTELLIGENCE_DESIGN.md)
- [V5 · Permissioned research tools](MCP_ARCHITECTURE.md)
- [V5 · Read-only portfolio monitoring](PORTFOLIO_DESIGN.md)
- [Compatibility and change control](VERSION_COMPATIBILITY.md)

## Diagram locator

[Architecture](ARCHITECTURE.md) contains system context, components, data flow, continuous analysis sequence and historical lifecycle. [Dictionary](DATA_DICTIONARY.md) contains the ER diagram. [Fibonacci](FIBONACCI_METHODOLOGY.md), [backtesting](BACKTESTING_METHODOLOGY.md) and [extensibility](EXTENSIBILITY.md) contain the setup lifecycle, replay workflow and future product architecture respectively.

Existing [continuation prompt](../prompt.md) and [review prompt](../reviewer.md) are subordinate to the active scope and gate. API_REFERENCE.md and USER_GUIDE.md will describe actual delivered interfaces in later phases.
