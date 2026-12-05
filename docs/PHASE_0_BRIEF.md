# Project Initialization — Phase 0: Architecture, Planning and Documentation

## 1. Project Context

Project name: `trading-analysis`

Project root:

`/Users/seal/Documents/GitHub/trading-analysis`

The master project specification is located at:

`/Users/seal/Documents/GitHub/trading-analysis/PLAN.md`

Read the entire PLAN.md before taking any action.

Treat PLAN.md as the primary source of project requirements, technical methodology, architectural constraints, development phases, and long-term product roadmap.

Act as a:

- Principal Software Architect
- Senior Quantitative Analyst
- Financial Data Engineer
- Senior Python Architect
- Technical Project Manager
- QA and Security Architect

Your responsibility during this session is to transform the master specification into a complete, consistent, reviewable, and implementation-ready project design.

## 2. Execution Scope — Phase 0 Only

Execute only Phase 0:

**Project Foundation, Architecture, Planning, Methodology and Documentation.**

Do not begin Phase 1 or implement application features.

Do not implement:

- Production Python modules
- Database migrations
- FastAPI endpoints
- Streamlit dashboards
- Market data API integrations
- Technical analysis engines
- Backtesting engines
- LLM integrations
- Telegram integrations
- MCP servers
- Production infrastructure

Temporary read-only data inspection and calculation scripts are permitted when necessary to validate data quality, feasibility, or mathematical assumptions. They must not be presented as production implementation.

This Phase 0 restriction overrides any instruction in PLAN.md that requests immediate implementation of subsequent phases.

## 3. Initial Repository Inspection

Before creating or modifying documentation:

1. Inspect the project directory.
2. Inspect the current Git status.
3. Read PLAN.md in full.
4. Read existing AGENTS.md, README.md, and documentation if present.
5. Identify existing source code, configuration files, and datasets.
6. Inspect the local development environment.
7. Locate the supplied XAU/USD historical CSV file.
8. Inspect the actual CSV structure and data quality.
9. Identify existing architectural decisions and implementation constraints.
10. Identify missing, conflicting, ambiguous, or incomplete requirements.

Preserve existing user work.

Do not delete or overwrite existing files unnecessarily.

Do not assume that the repository is empty.

Do not commit, push, or perform destructive Git operations without explicit authorization.

## 4. Project Naming and Product Vision

The project is named `trading-analysis`.

The initial implementation focuses on XAU/USD, but the long-term product is a multi-asset, multi-method, AI-assisted investment research and market intelligence platform.

Do not unnecessarily bind core domain models, package names, database schemas, or service interfaces to Gold or XAU/USD.

Review any gold-specific naming in PLAN.md and recommend appropriate generic alternatives.

Gold should be treated as the first supported instrument, not the permanent architectural boundary.

The platform is an analytical and decision-support system, not an automated trading execution platform.

## 5. Product Development Roadmap

Incorporate the following product roadmap into the architecture and project documentation.

### Version 1.0 — Gold Technical Analysis

Scope:

- XAU/USD historical data
- Market data ingestion and validation
- Fibonacci Retracement
- Fibonacci Extension
- Swing detection
- Technical indicators
- Market structure
- Support and resistance
- Multi-timeframe analysis
- Continuous analysis
- Historical analysis snapshots
- Scenario evaluation
- Target tracking
- Backtesting
- REST API
- Interactive dashboard
- AI-assisted technical interpretation
- Scheduled reports
- Telegram notifications

Version 1.0 is the primary implementation scope.

The existing Phase 0–9 development plan applies to Version 1.0 unless PLAN.md explicitly defines otherwise.

### Version 2.0 — Multi-Asset Analysis

Future scope:

- SET Index
- Thai equities
- US equities
- ETFs
- Silver
- Forex
- Cryptocurrency
- Additional commodities

Consider architecture requirements for:

- Instrument registry
- Asset classification
- Exchange and market calendars
- Trading sessions
- Timezone management
- Currency conversion
- Price units
- Corporate actions
- Adjusted and unadjusted prices
- Multiple market data providers
- Cross-asset comparison
- Asset-specific analysis configuration

### Version 3.0 — Macro and Fundamental Analysis

Future scope:

- US Dollar Index — DXY
- US Treasury yields
- Real yields
- Federal Reserve policy
- Inflation indicators
- CPI and PCE
- Employment data
- Economic calendars
- Financial statements
- Earnings data
- Valuation metrics
- Dividend analysis
- Cross-asset correlations

Consider architecture requirements for:

- Economic data providers
- Fundamental data providers
- Economic event models
- Data release timestamps
- Historical data revisions
- Point-in-time datasets
- Macroeconomic time series
- Fundamental analysis engines
- Cross-asset analytical services

Prevent look-ahead bias caused by using economic data revisions or financial statements that were not available at the historical analysis timestamp.

### Version 4.0 — AI Market Intelligence

Future scope:

- Financial news analysis
- Market sentiment
- Event detection
- Market regime detection
- Statistical forecasting
- Machine learning models
- Cross-asset intelligence
- AI-generated research reports

Consider architecture requirements for:

- News and event ingestion
- Source provenance
- Document processing
- Sentiment analysis
- Feature engineering
- Model registry
- Model versioning
- Model evaluation
- Statistical validation
- Confidence calibration
- Evidence-based AI interpretation
- Protection against prompt injection from external content

Clearly distinguish deterministic calculations, statistical estimates, and LLM-generated interpretations.

### Version 5.0 — Agentic Investment Research

Future scope:

- MCP Server
- AI research agents
- Agent orchestration
- Portfolio monitoring
- Portfolio risk analysis
- Automated research workflows
- Cross-asset investment research
- Automated analytical reports
- Integration with external AI platforms

The MCP Server should eventually expose controlled and documented analytical tools, including capabilities equivalent to:

- get_instruments
- get_market_data
- get_latest_price
- get_technical_indicators
- get_fibonacci_levels
- get_market_structure
- get_market_trend
- get_support_resistance
- get_analysis_history
- compare_analysis
- evaluate_price_targets
- run_backtest
- get_macro_data
- get_fundamental_data
- get_market_sentiment
- get_portfolio_summary
- get_portfolio_risk
- generate_analysis_report

Future MCP tools must reuse existing application services rather than duplicate analytical logic.

Consider authentication, authorization, tool permissions, audit logging, structured output, resource limits, and read-only defaults.

Do not implement MCP functionality in Phase 0 or Version 1.0 unless separately approved.

## 6. Architecture Principles

Design the Version 1.0 architecture so that future versions can be introduced incrementally without unnecessary redesign.

Follow these principles:

- Modular architecture
- Separation of concerns
- Domain-driven design where appropriate
- Clear application service boundaries
- Provider abstraction
- Dependency inversion
- Configuration-driven behavior
- Reproducible calculations
- Versioned analysis methodology
- Immutable historical analysis snapshots
- Historical data provenance
- Point-in-time data access
- Explicit market-session semantics
- Backward-compatible schema evolution
- Extensible instrument models
- API-first service interfaces
- Security by design
- Testability
- Observability

Evaluate a modular monolith as the initial architecture.

Do not introduce microservices, distributed queues, Kubernetes, or complex infrastructure unless a documented requirement justifies them.

Avoid premature implementation of future versions.

Design extension points for future capabilities, but implement only approved current-version requirements.

Python must remain responsible for deterministic financial and mathematical calculations.

The database must preserve historical state.

AI must interpret verified analytical results and must not fabricate numerical values.

## 7. Architecture Design Deliverables

Produce a detailed architecture covering:

- System context
- Component architecture
- Domain boundaries
- Data ingestion
- Market data provider abstraction
- Instrument management
- Market calendar management
- Technical analysis engine
- Fibonacci engine
- Swing detection
- Market structure engine
- Historical analysis lifecycle
- Scenario and target evaluation
- Backtesting
- Database architecture
- Application services
- REST API
- Dashboard
- AI integration
- Reporting
- Notifications
- Scheduling
- Security
- Observability
- Deployment
- Future MCP integration
- Future portfolio domain

Use Mermaid diagrams where appropriate.

Include:

1. System Context Diagram
2. Component Architecture Diagram
3. Data Flow Diagram
4. Entity Relationship Diagram
5. Continuous Analysis Sequence Diagram
6. Fibonacci Setup Lifecycle Diagram
7. Historical Analysis Lifecycle Diagram
8. Backtesting Workflow Diagram
9. Future Product Architecture Diagram

Explain architectural alternatives and document the rationale for the selected design.

## 8. Quantitative Analysis Methodology

Review and formalize all quantitative analysis requirements in PLAN.md.

Define precise mathematical formulas and behavioral rules for:

- Fibonacci Retracement
- Fibonacci Extension
- Swing High and Swing Low detection
- Swing confirmation
- Anchor selection
- Fibonacci setup lifecycle
- Market structure
- Higher High and Higher Low
- Lower High and Lower Low
- Break of Structure
- Change of Character
- Support and resistance
- Fibonacci confluence
- SMA and EMA
- RSI
- MACD
- ATR
- ADX
- Bollinger Bands
- Momentum indicators
- Volatility indicators
- Multi-timeframe aggregation
- Trend classification
- Trend scoring
- Conditional scenarios
- Target tracking
- Scenario invalidation

For each methodology, document:

- Definition
- Mathematical formula
- Input requirements
- Output schema
- Default configuration
- Configurable parameters
- Edge cases
- Insufficient-data behavior
- Confirmation rules
- Invalidation rules
- Known limitations
- Numerical examples
- Acceptance tests

Clearly distinguish established mathematical definitions from proposed heuristic rules.

Do not present unvalidated configuration parameters as empirically proven settings.

Identify assumptions requiring future backtesting.

Pay particular attention to look-ahead bias, indicator repainting, historical data revisions, and intrabar ambiguity.

## 9. Historical Dataset Inspection

Locate and inspect the supplied historical XAU/USD CSV.

The filename may be:

`XAU_USD Historical Data.csv`

Do not assume the dataset structure or values.

Determine:

- Actual filename and location
- File checksum
- Column names
- Data types
- Row count
- Date range
- Latest available observation
- Date format
- Numeric format
- Chronological order
- Missing values
- Duplicate records
- Invalid OHLC records
- Missing trading sessions
- Volume availability
- Potential data-quality issues
- Data source, if identifiable

Document the findings in:

`docs/DATA_QUALITY_REPORT.md`

If the dataset is unavailable, document the blocker and continue all independent planning activities.

Do not fabricate market prices or dataset inspection results.

## 10. Database and Data Architecture

Design an extensible database model that supports both current and future analytical domains.

Include logical schemas for:

- Instruments
- Market data
- Market data revisions
- Data imports
- Data-quality issues
- Indicator values
- Swing points
- Fibonacci setups
- Fibonacci levels
- Market structure events
- Support and resistance
- Analysis runs
- Analysis snapshots
- Scenarios
- Price targets
- Target events
- Backtesting runs
- Backtesting results
- AI reports
- Notifications
- Scheduled jobs

Consider future extension boundaries for:

- Economic indicators
- Economic releases and revisions
- Fundamental data
- Corporate actions
- News and market events
- Sentiment observations
- Statistical models
- Portfolios
- Portfolio positions
- Risk metrics
- Research workflows
- MCP audit events

Do not create production tables for future versions merely because they appear in the roadmap.

Document conceptual future models separately from the approved Version 1.0 logical schema.

Define primary keys, foreign keys, unique constraints, indexes, data retention, revision handling, and migration principles.

## 11. Continuous Analysis Design

Make continuous analysis a core architectural capability.

The platform must preserve historical analytical context when new market data becomes available.

Design workflows for:

- Initial historical data import
- Initial analysis
- Analysis snapshot creation
- Incremental data import
- Previous target evaluation
- Previous scenario evaluation
- Swing confirmation
- Fibonacci setup reevaluation
- Trend comparison
- New analysis snapshot creation
- Historical performance evaluation
- Report generation

Explicitly define how the system determines whether an existing Fibonacci setup remains active, is superseded, or becomes invalidated.

New market data must not automatically replace historical Fibonacci anchors.

Include an example workflow demonstrating:

- Initial analysis using data available on 2026-12-04
- New data available at the end of December 2026
- Evaluation of previous price targets
- Preservation of the initial snapshot
- Creation of a new year-end snapshot
- Comparison of previous and current analysis

Treat future dates and prices as hypothetical until actual market data becomes available.

## 12. Backtesting and Validation Design

Develop a rigorous validation strategy covering:

- Point-in-time analysis
- Walk-forward evaluation
- Look-ahead bias prevention
- Data leakage prevention
- Swing confirmation timing
- Historical data revisions
- Parameter sensitivity
- Out-of-sample evaluation
- Baseline comparison
- Target hit rate
- Directional accuracy
- Scenario success rate
- Time to target
- Maximum favorable excursion
- Maximum adverse excursion
- Ambiguous intrabar outcomes

Define each performance metric and its denominator.

Separate analytical accuracy evaluation from simulated trading strategy performance.

Do not report investment returns without explicit execution assumptions.

Create an independently verifiable testing methodology.

## 13. Required Documentation

Create or update the following documentation.

### Root Documents

- AGENTS.md
- README.md
- PLAN.md, only when necessary to reconcile requirements or resolve documented inconsistencies

Preserve the original master specification.

Record material changes to PLAN.md in the decision log.

### Project Governance

- docs/PROJECT_CHARTER.md
- docs/REQUIREMENTS.md
- docs/PRODUCT_ROADMAP.md
- docs/DEVELOPMENT_PLAN.md
- docs/REQUIREMENTS_TRACEABILITY.md
- docs/PROGRESS.md
- docs/DECISIONS.md
- docs/RISK_REGISTER.md
- docs/ACCEPTANCE_CRITERIA.md

### Architecture and Data

- docs/ARCHITECTURE.md
- docs/EXTENSIBILITY.md
- docs/DATA_DICTIONARY.md
- docs/DATA_SOURCES.md
- docs/DATA_QUALITY_REPORT.md
- docs/API_DESIGN.md
- docs/SECURITY.md
- docs/DEPLOYMENT.md
- docs/OBSERVABILITY.md

### Quantitative Methodology

- docs/ANALYSIS_METHODOLOGY.md
- docs/FIBONACCI_METHODOLOGY.md
- docs/SWING_DETECTION_METHODOLOGY.md
- docs/MARKET_STRUCTURE_METHODOLOGY.md
- docs/BACKTESTING_METHODOLOGY.md
- docs/TESTING_STRATEGY.md

### Future Architecture

- docs/MULTI_ASSET_DESIGN.md
- docs/MACRO_FUNDAMENTAL_DESIGN.md
- docs/AI_INTELLIGENCE_DESIGN.md
- docs/MCP_ARCHITECTURE.md
- docs/PORTFOLIO_DESIGN.md
- docs/VERSION_COMPATIBILITY.md

Future-version documents should remain conceptual and proportionate to current planning needs.

Avoid excessive duplication between documents.

If appropriate, consolidate overlapping documents while preserving complete requirements coverage and explaining the consolidation.

Create a documentation index:

`docs/INDEX.md`

Every document must have a clear purpose, scope, status, and relationship to the other project documents.

## 14. Development Plan

Create a detailed implementation plan for Version 1.0 using the following baseline phases:

- Phase 0 — Project Foundation and Planning
- Phase 1 — Historical Data Engine
- Phase 2 — Technical Analysis Engine
- Phase 3 — Continuous Analysis
- Phase 4 — Backtesting and Evaluation
- Phase 5 — REST API
- Phase 6 — Interactive Dashboard
- Phase 7 — AI Analyst
- Phase 8 — Automation and Notifications
- Phase 9 — Production Readiness

Each phase must include:

- Objectives
- Scope
- Deliverables
- Task IDs
- Task dependencies
- Implementation sequence
- Acceptance criteria
- Automated tests
- Documentation requirements
- Security considerations
- Risks
- Definition of Done
- Review gate

Use persistent task identifiers such as:

- V1-P00-T01
- V1-P01-T01
- V1-P02-T01

Use statuses:

- TODO
- IN_PROGRESS
- BLOCKED
- DONE

Create a high-level development roadmap for Version 2.0 through Version 5.0, including prerequisites, dependencies, architectural impact, and version-level acceptance gates.

Do not create detailed implementation commitments for future versions where requirements are not yet sufficiently defined.

## 15. Requirements Traceability

Assign unique requirement identifiers.

Example:

- FR-DATA-001
- FR-FIB-001
- FR-SWING-001
- FR-ANALYSIS-001
- FR-BACKTEST-001
- NFR-SEC-001
- NFR-PERF-001

Create a Requirements Traceability Matrix mapping:

Requirement → Architecture Component → Development Task → Test Case → Acceptance Criteria → Product Version

Verify that every mandatory Version 1.0 requirement is covered.

Identify future requirements separately.

Document unresolved requirements and their impact on implementation readiness.

## 16. AGENTS.md Requirements

Create persistent instructions for all coding agents working on this repository.

AGENTS.md must define:

- Project purpose
- Product roadmap
- Current implementation scope
- Documentation hierarchy
- Source of truth
- Architecture constraints
- Coding conventions
- Quantitative analysis principles
- Testing requirements
- Security requirements
- Git workflow
- Stage-gate workflow
- Documentation update requirements
- Change control
- Rules for handling blockers
- Rules for completing tasks
- Session continuation procedures

Future agents must read AGENTS.md and the relevant approved documentation before modifying implementation.

No agent may silently change approved financial formulas, analytical methodology, or major architecture decisions.

## 17. Stage-Gate Development and Independent Review

Use a specification-driven and stage-gate development process.

For every phase:

1. Review approved specifications.
2. Define implementation tasks.
3. Implement approved requirements.
4. Run automated tests.
5. Verify acceptance criteria.
6. Update documentation.
7. Submit for independent review.
8. Resolve findings.
9. Re-run verification.
10. Obtain approval before proceeding.

Support an independent reviewer such as Claude Code or another coding agent.

Define review finding severities:

- CRITICAL
- HIGH
- MEDIUM
- LOW
- INFORMATIONAL

Critical and high-severity findings must be resolved before phase approval.

Prepare a review checklist for Phase 0.

The current session must end at the Phase 0 review gate.

Do not approve your own architecture on behalf of the user or independent reviewer.

## 18. Decision and Risk Management

Record significant architectural decisions using Architecture Decision Records or an equivalent decision log.

For each material decision, document:

- Decision ID
- Context
- Alternatives
- Selected approach
- Rationale
- Consequences
- Risks
- Reversibility
- Status

Create a risk register containing:

- Risk ID
- Risk category
- Description
- Probability assessment
- Impact assessment
- Mitigation
- Owner or responsible role
- Status
- Affected phase or product version

Identify risks involving:

- Market data licensing
- External API costs
- Data reliability
- Numerical correctness
- Look-ahead bias
- Overfitting
- AI hallucination
- Security
- Architectural complexity
- Future extensibility
- Operational reliability

Verify external provider capabilities against authoritative documentation when internet access is available.

If verification is unavailable, mark the information as unverified rather than making unsupported assumptions.

## 19. Phase 0 Acceptance Criteria

Phase 0 is ready for independent review only when:

- PLAN.md has been fully reviewed.
- Repository contents have been inspected.
- Available historical data has been inspected.
- Version 1.0 scope is clearly defined.
- Version 2.0–5.0 roadmap is documented.
- Architecture extension points are identified.
- Quantitative methodology is documented.
- Database design is documented.
- Continuous analysis lifecycle is documented.
- Backtesting methodology is documented.
- Security and deployment strategies are documented.
- All mandatory requirements are traceable.
- Development tasks and dependencies are defined.
- Acceptance criteria are measurable.
- Testing strategy is complete.
- Architectural decisions are recorded.
- Risks and unresolved issues are documented.
- AGENTS.md is complete.
- Documentation is internally consistent.
- No unapproved application implementation has been started.

Set the final Phase 0 status to:

`READY_FOR_INDEPENDENT_REVIEW`

Do not set it to APPROVED.

## 20. Final Phase 0 Report

At the end of the session, provide a structured report containing:

1. Executive summary
2. Repository inspection results
3. Historical dataset inspection results
4. Documents created
5. Documents updated
6. Selected architecture
7. Important architectural decisions
8. Version 1.0 implementation scope
9. Version 2.0–5.0 extension strategy
10. Quantitative methodology decisions
11. Requirements coverage
12. Risks and unresolved issues
13. External dependencies requiring verification
14. Review checklist
15. Recommended next actions
16. Git working-tree summary
17. Phase 0 status

Write the final report to:

`docs/PHASE_0_SUMMARY.md`

Use English for technical documentation, identifiers, architecture specifications, and code-related conventions.

Provide the final executive summary and user-facing conclusions in Thai.

## 21. Start Work

Begin by reading PLAN.md and inspecting the existing repository.

Perform Phase 0 planning and documentation work.

Resolve non-blocking ambiguities using documented assumptions and reasonable architectural defaults.

Do not stop after merely proposing a plan in the conversation. Create the actual documentation files within the repository.

Do not begin Phase 1.

After completing Phase 0, stop at the independent review gate and wait for explicit approval before implementation.