# PROJECT: Trading Analysis Engine

## 1. Role and Responsibility

Act as a Principal Software Architect, Senior Python Developer, Quantitative Technical Analyst, Data Engineer, and QA Engineer.

Design, implement, test, document, and maintain a production-ready technical analysis platform named:

`trading-analysis`

The initial instrument is Gold Spot (XAU/USD). However, the core architecture must support multiple financial instruments without requiring changes to the analysis algorithms.

Potential future instruments include:

- XAU/USD
- XAG/USD
- SET Index
- Thai equities
- US equities
- ETFs
- Bitcoin and other cryptocurrencies
- Foreign exchange instruments

This is an analytical and decision-support system, not an automated trading execution system.

XAU/USD is the V1 release scope. Section 31 defines the V1–V5 product roadmap and the relationship between release versions and project phases.

## 2. Project Objectives

Build a system capable of:

1. Importing historical market data from CSV files.
2. Acquiring updated market data from configurable external data providers.
3. Maintaining a persistent historical OHLCV database.
4. Automatically detecting meaningful Swing High and Swing Low points.
5. Calculating Fibonacci Retracement and Fibonacci Extension.
6. Identifying support, resistance, and Fibonacci Confluence Zones.
7. Calculating technical indicators.
8. Performing multi-timeframe technical analysis.
9. Identifying market structure and trend changes.
10. Generating conditional Bullish, Bearish, and Sideways scenarios.
11. Persisting historical analysis snapshots.
12. Comparing new analysis with previous analysis.
13. Tracking whether previous price targets have been reached.
14. Evaluating historical analysis accuracy through backtesting.
15. Using AI to interpret deterministic calculation results.
16. Providing interactive dashboards and REST APIs.
17. Generating scheduled daily, weekly, monthly, and annual reports.
18. Sending configurable notifications through Telegram.

The system must support continuous technical analysis rather than generating isolated reports that lose historical context.

## 3. Fundamental Design Principles

Follow these mandatory principles:

- Python performs all deterministic calculations.
- The database maintains historical state and analysis history.
- The LLM interprets verified calculation results.
- The LLM must not invent market prices, indicators, Fibonacci levels, or performance statistics.
- All calculations must be reproducible.
- All analysis must support an explicit `as_of` timestamp.
- Historical analysis must never use information that was unavailable at the analysis timestamp.
- Avoid look-ahead bias, data leakage, and indicator repainting.
- Preserve previous analysis snapshots instead of overwriting them.
- Record calculation methodology and algorithm versions.
- Make all material analysis thresholds configurable.
- Separate domain logic from infrastructure and presentation layers.
- The application must function without an LLM API key.
- No live trading, brokerage integration, or automatic order execution is required.

## 4. Technology Stack

Use:

- Python 3.12 or compatible supported version
- FastAPI
- pandas
- NumPy
- SciPy
- SQLAlchemy 2.x
- Alembic
- Pydantic
- Pydantic Settings
- SQLite for local development
- PostgreSQL for production
- Streamlit
- Plotly
- HTTPX
- APScheduler or an external scheduler
- pytest
- Ruff
- mypy
- Docker
- Docker Compose

TA-Lib may be supported as an optional dependency.

Avoid making native TA-Lib installation mandatory. Provide reproducible indicator calculations using pandas and NumPy, with reference-value tests.

Inspect the environment and verify dependency compatibility before selecting and pinning versions.

Use timezone-aware timestamps.

Store canonical timestamps in UTC where appropriate. Support display in Asia/Bangkok and configurable market-session timezones.

## 5. Initial Project Structure

Use the following proposed structure as a baseline. Modify it only when there is a documented architectural reason.

```text
trading-analysis/
├── AGENTS.md
├── README.md
├── LICENSE
├── pyproject.toml
├── .env.example
├── .gitignore
├── Makefile
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── alembic/
├── configs/
│   ├── default.yaml
│   ├── instruments.yaml
│   └── strategies.yaml
├── data/
│   ├── raw/
│   ├── processed/
│   ├── samples/
│   └── exports/
├── docs/
│   ├── PROJECT_CHARTER.md
│   ├── REQUIREMENTS.md
│   ├── ARCHITECTURE.md
│   ├── DEVELOPMENT_PLAN.md
│   ├── PROGRESS.md
│   ├── DECISIONS.md
│   ├── DATA_DICTIONARY.md
│   ├── DATA_SOURCES.md
│   ├── ANALYSIS_METHODOLOGY.md
│   ├── FIBONACCI_METHODOLOGY.md
│   ├── BACKTESTING_METHODOLOGY.md
│   ├── API_REFERENCE.md
│   ├── SECURITY.md
│   ├── DEPLOYMENT.md
│   └── USER_GUIDE.md
├── src/
│   └── gold_engine/
│       ├── core/
│       ├── domain/
│       ├── data/
│       │   ├── importers/
│       │   ├── providers/
│       │   ├── validators/
│       │   └── repositories/
│       ├── database/
│       ├── analysis/
│       │   ├── indicators/
│       │   ├── swings/
│       │   ├── fibonacci/
│       │   ├── market_structure/
│       │   ├── trend/
│       │   ├── support_resistance/
│       │   ├── confluence/
│       │   └── scenarios/
│       ├── services/
│       ├── backtesting/
│       ├── ai/
│       │   ├── providers/
│       │   ├── prompts/
│       │   └── schemas/
│       ├── reporting/
│       ├── notifications/
│       ├── scheduler/
│       ├── api/
│       └── cli/
├── dashboard/
│   ├── app.py
│   ├── components/
│   └── pages/
├── scripts/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── regression/
│   ├── fixtures/
│   └── end_to_end/
└── reports/
```

Do not commit secrets, private configurations, database files, or market data that cannot legally be redistributed.

## 6. Phase 0 — Project Foundation

Inspect the current repository and environment before making changes.

If the repository is empty, establish the planning and documentation baseline.

If the repository already contains code, preserve existing work and document the integration plan.

Create:

- Project Charter
- Functional Requirements
- Non-functional Requirements
- Architecture
- Development Plan
- Database ER Diagram
- Data Flow Diagram
- Analysis Methodology
- Testing Strategy
- Deployment Strategy
- AGENTS.md
- PROGRESS.md
- DECISIONS.md

The `AGENTS.md` file must contain persistent development instructions, coding conventions, testing requirements, methodology constraints, and project context for future coding agents.

The `DEVELOPMENT_PLAN.md` must contain phases, tasks, dependencies, milestones, acceptance criteria, and Definition of Done. Map Phase 0 and the V1 implementation phases to §31, retain the existing task ID scheme, and record V2–V5 as roadmap milestones pending separate planning and authorization.

When creating or updating Phase 0 documentation, map version-scoped requirements and acceptance gates in `docs/REQUIREMENTS.md` and the traceability matrix. Record the design seams in `docs/ARCHITECTURE.md`, open decisions and dependencies in `docs/DECISIONS.md`, and the Phase 0 approval checkpoint in `docs/PROGRESS.md`. Align the scope in `docs/PROJECT_CHARTER.md` and the handoff in `AGENTS.md`. If approved material exists, record discrepancies and propose any changes for review before revising it.

Use persistent task IDs such as:

- P00-T01
- P01-T01
- P02-T01

Maintain a task checklist with the following states:

- TODO
- IN_PROGRESS
- BLOCKED
- DONE

Do not mark a task DONE until its acceptance criteria and relevant tests pass.

Phase 0 is planning and documentation only. Complete the Phase 0 gate in §31.1 and wait for explicit approval before beginning Phase 1.

## 7. Phase 1 — Historical Market Data Engine

The initial input file is expected to be:

`XAU_USD Historical Data.csv`

Search for this file within the project directory.

Inspect the actual file before implementing the importer.

Do not assume its exact column names, row count, date range, number format, or market prices.

Support common historical market data formats, including:

- Date
- Price
- Open
- High
- Low
- Volume
- Change %

Map the actual source columns to the canonical OHLCV schema.

If the source uses `Price` to represent closing price, map it to `close` after validating the format.

### Canonical Market Data Schema

Include:

- instrument_id
- timeframe
- timestamp
- session_date
- open
- high
- low
- close
- volume
- is_final
- source
- imported_at
- data_revision

Support numeric values containing:

- Thousands separators
- Decimal points
- Percentage symbols
- Empty values
- K and M volume suffixes where applicable

Do not invent missing volume. Preserve unavailable volume as NULL.

### Data Quality Requirements

Validate:

- Date parsing
- Numeric parsing
- Chronological ordering
- Duplicate timestamps
- Missing OHLC values
- Invalid negative or zero prices
- High lower than Open, Close, or Low
- Low higher than Open, Close, or High
- Unexpected date gaps
- Incomplete trading sessions
- Conflicting source records

Do not interpolate or silently fabricate OHLC prices for missing trading days.

Distinguish market holidays and expected session gaps from unexplained missing data.

Create an import summary with:

- Source file
- File checksum
- Original row count
- Valid rows
- Rejected rows
- Duplicate rows
- Inserted rows
- Updated rows
- First timestamp
- Last timestamp
- Data-quality warnings

CSV import must be idempotent.

Importing the same file twice must not produce duplicate records.

Support overlapping historical files and incremental updates. Preserve data revision history when previously imported prices are corrected.

### Timeframes

Initially support:

- Daily — 1D
- Weekly — 1W
- Monthly — 1M

Make the architecture extensible to:

- 4H
- 1H
- 15M

Generate weekly and monthly OHLCV from daily data using documented market-session boundaries.

Never derive intraday OHLC data from daily candles.

Distinguish incomplete weekly/monthly bars from completed bars.

## 8. Market Data Provider Abstraction

Create an interface such as:

```python
class MarketDataProvider:
    def fetch_history(
        self,
        symbol,
        timeframe,
        start,
        end
    ):
        ...

    def fetch_latest(
        self,
        symbol,
        timeframe
    ):
        ...

    def health_check(self):
        ...
```

Implement:

1. CSVMarketDataProvider
2. MockMarketDataProvider
3. At least one verified external API adapter if a suitable documented service is available.

Evaluate external providers such as Twelve Data, Alpha Vantage, or other legitimate providers offering the required instrument.

Verify actual symbol support, timeframe support, rate limits, access requirements, licensing, and pricing before integration.

Do not assume that gold futures are equivalent to XAU/USD spot.

Do not silently substitute GC=F or another futures contract for spot gold.

Implement:

- Request timeouts
- Retry with exponential backoff
- Rate limiting
- Response validation
- Provider logging
- Data freshness checks
- Explicit error reporting

CSV mode must remain fully functional without external API credentials.

## 9. Phase 2 — Technical Analysis Engine

All analysis modules must be deterministic and independently testable.

### 9.1 Moving Averages

Implement:

- SMA 5
- SMA 10
- SMA 20
- SMA 50
- SMA 100
- SMA 200
- EMA 9
- EMA 12
- EMA 20
- EMA 26
- EMA 50
- EMA 100
- EMA 200

All periods must be configurable.

Track:

- Current indicator value
- Previous indicator value
- Slope
- Distance between price and moving average
- Crossovers
- Golden Cross
- Death Cross

### 9.2 Momentum Indicators

Implement:

- RSI using Wilder's smoothing, default period 14
- MACD, default parameters 12/26/9
- MACD Signal Line
- MACD Histogram
- Stochastic Oscillator
- Rate of Change
- RSI Divergence
- MACD Divergence

Divergence detection must use confirmed swing points and avoid look-ahead bias.

Do not generate indicator signals when insufficient warm-up data is available.

### 9.3 Volatility Indicators

Implement:

- ATR using Wilder's smoothing, default period 14
- ATR Percentage
- Bollinger Bands
- Rolling return volatility

Implement ADX and +DI/-DI for trend-strength analysis.

Implement volume-based indicators only when reliable volume data is available.

Missing volume must not prevent non-volume analysis.

### 9.4 Swing Detection Engine

Support multiple configurable methods:

- Fixed-window pivot high/low
- Percentage-based ZigZag
- ATR-based ZigZag

Use ATR-based ZigZag as the default candidate method for initial testing.

Suggested initial parameters:

- ATR period: 14
- ATR reversal multiplier: 2.0
- Minimum bars between swings: configurable
- Fixed-window pivot left bars: 5
- Fixed-window pivot right bars: 5

These are starting assumptions, not optimized or proven trading parameters.

Each detected swing must contain:

- swing_id
- instrument_id
- timeframe
- swing_type: HIGH or LOW
- swing_timestamp
- confirmation_timestamp
- swing_price
- detection_method
- detection_parameters
- status: CANDIDATE, CONFIRMED, INVALIDATED
- algorithm_version

Distinguish the timestamp of the price extreme from the timestamp at which the swing becomes confirmed.

Confirmed swings must not repaint because new candles arrive.

Unconfirmed candidate swings may change, but must be clearly labeled.

### 9.5 Market Structure

Identify:

- Higher High — HH
- Higher Low — HL
- Lower High — LH
- Lower Low — LL
- Break of Structure — BOS
- Change of Character — CHoCH
- Range Breakout
- Failed Breakout

Use explicit, documented definitions.

Differentiate:

- Intrabar penetration
- Closing-price breakout
- Confirmed structural breakout

Support configurable confirmation rules, such as consecutive closing prices beyond a level or an ATR-based breakout buffer.

Do not claim that a structural change is confirmed until the relevant rule is satisfied.

## 10. Fibonacci Engine

### 10.1 Fibonacci Retracement

Support standard levels:

```text
0.000
0.236
0.382
0.500
0.618
0.786
1.000
```

Support optional levels:

```text
0.886
```

For a downward swing with High H and Low L, calculate recovery levels using:

```text
level = L + ratio × (H - L)
```

For an upward swing with High H and Low L, calculate pullback levels using:

```text
level = H - ratio × (H - L)
```

Store the orientation convention explicitly.

Do not mix retracement labeling conventions between the calculation engine, reports, API, and dashboard.

Use full calculation precision internally and apply rounding only for display.

### 10.2 Fibonacci Extension

Support three-point ABC projection.

For a bullish ABC projection:

```text
extension = C + ratio × (B - A)
```

For a bearish ABC projection, use the same signed formula, where B - A is negative.

Support ratios:

```text
0.618
1.000
1.272
1.414
1.618
2.000
2.618
```

Validate the chronological and directional relationship of the ABC points.

Clearly distinguish confirmed extensions from provisional projections.

### 10.3 Fibonacci Anchor Selection

Select meaningful confirmed anchors rather than arbitrary maximum and minimum values.

Support:

- Short-term swing
- Medium-term swing
- Long-term swing
- User-defined anchors

Allow configurable lookback windows by timeframe and analysis horizon.

Create an anchor selection strategy interface so that the algorithm can be improved without changing the Fibonacci formulas.

Return the reason for selecting each anchor.

### 10.4 Persistent Fibonacci Lifecycle

A Fibonacci setup must have a persistent ID.

Persist:

- Fibonacci setup ID
- Instrument
- Timeframe
- Direction
- Swing A
- Swing B
- Swing C, where applicable
- Creation timestamp
- Confirmation timestamp
- Fibonacci levels
- Selection rationale
- Status
- Superseded setup ID
- Invalidation reason
- Algorithm version

Supported lifecycle:

```text
CANDIDATE
ACTIVE
SUPERSEDED
INVALIDATED
ARCHIVED
```

Do not replace an active Fibonacci setup merely because a new daily price arrives.

Re-evaluate an active setup when:

- A relevant structural breakout occurs.
- A new meaningful swing is confirmed.
- A structural invalidation level is breached.
- A new HH/HL or LH/LL sequence is confirmed.
- The user explicitly requests an alternative setup.

Preserve old Fibonacci levels in historical snapshots.

## 11. Support, Resistance and Confluence Engine

Identify potential support and resistance from:

- Confirmed swing points
- Fibonacci Retracement
- Fibonacci Extension
- Moving averages
- Previous week High/Low
- Previous month High/Low
- Previous year High/Low
- Historical price reaction zones

Detect price zones where multiple independent methods converge.

Use configurable clustering tolerance, for example:

```text
tolerance = 0.5 × ATR(14)
```

Do not treat this parameter as an empirically optimized default.

Return:

- Zone lower bound
- Zone upper bound
- Center price
- Supporting levels
- Source methods
- Timeframes
- Current support/resistance classification
- Distance from latest price
- Historical reaction count
- Confluence strength

Prevent artificial score inflation from counting multiple highly correlated levels as independent evidence.

## 12. Multi-Timeframe Analysis

Perform independent analysis for Daily, Weekly, and Monthly timeframes.

For each timeframe, return:

- Latest completed close
- Market structure
- Active Fibonacci setup
- Moving-average configuration
- RSI
- MACD
- ADX
- ATR
- Support zones
- Resistance zones
- Trend classification
- Trend-strength score

Trend classification must support:

```text
STRONG_BULLISH
BULLISH
SIDEWAYS
BEARISH
STRONG_BEARISH
INSUFFICIENT_DATA
```

Create a transparent rule-based trend score.

A proposed initial scoring model may include:

- Market structure: 35%
- Moving averages: 25%
- Momentum: 20%
- Fibonacci and support/resistance position: 20%

Normalize component scores consistently.

Document the thresholds used to map numerical scores into trend classifications.

Do not present a heuristic score as a statistical probability.

ADX should measure trend strength rather than determine bullish or bearish direction by itself.

Allow different timeframes to have conflicting trends.

For example:

```text
Daily: Bullish Recovery
Weekly: Bearish
Monthly: Sideways
```

Do not force all timeframes to share the same classification.

## 13. Scenario Analysis Engine

Generate three conditional scenarios:

1. Bullish Continuation
2. Sideways Consolidation
3. Bearish Continuation

Each scenario must contain:

- Scenario ID
- Analysis timestamp
- Instrument
- Timeframe
- Analysis horizon
- Market structure
- Activation conditions
- Confirmation conditions
- Invalidation conditions
- Support levels
- Resistance levels
- Ordered price targets
- Technical evidence
- Contradicting evidence
- Confidence description
- Expiration timestamp or evaluation horizon

Do not invent numerical probabilities.

Only output statistical probabilities if they are derived from a separately validated and calibrated model.

Every price target must reference a calculated technical level or an explicitly documented projection method.

## 14. Phase 3 — Continuous Analysis and Historical State

This is a core requirement of the project.

When a new CSV file or market data update arrives:

1. Validate and import only necessary data changes.
2. Recalculate affected indicators.
3. Detect candidate and newly confirmed swings.
4. Load the latest historical analysis snapshot.
5. Evaluate previous Fibonacci setups.
6. Evaluate previous scenarios and targets.
7. Identify new market-structure changes.
8. Preserve or replace active Fibonacci setups according to lifecycle rules.
9. Generate a new analysis snapshot.
10. Compare the new snapshot against the previous snapshot.
11. Save all changes and evaluation outcomes.
12. Generate a structured comparison report.

Do not overwrite previous analysis.

### Analysis Snapshot

Persist an immutable snapshot containing:

- analysis_id
- instrument_id
- analysis_timestamp
- data_cutoff_timestamp
- timeframe
- analysis_horizon
- latest_price
- selected swing IDs
- Fibonacci setup IDs
- indicator values
- trend classification
- trend score
- support zones
- resistance zones
- scenarios
- targets
- invalidation conditions
- data revision identifier
- methodology version
- configuration hash
- engine version
- AI report reference, if generated

### Analysis Comparison

Provide a comparison result containing:

- Previous analysis timestamp
- Current analysis timestamp
- Previous and current prices
- Absolute and percentage price changes
- Previous and current trend
- Changed indicators
- New swing points
- Changed Fibonacci anchors
- Previous and current levels
- Targets reached
- Targets not reached
- Invalidated scenarios
- New scenarios
- New support and resistance zones
- Reasons for material changes

### Price Target Tracking

Track:

```text
PENDING
TOUCHED
CLOSE_CONFIRMED
INVALIDATED
EXPIRED
AMBIGUOUS
```

Use High/Low to determine whether a target was touched during a completed bar.

Use Close to determine closing-price confirmation.

Evaluate only bars after the target was created and available.

If a target and invalidation level are both reached within the same daily candle, and their sequence cannot be determined, mark the outcome as ambiguous.

Do not assume favorable intrabar execution order.

## 15. Database Design

Create an extensible relational database schema.

Include the following entities or equivalent normalized models:

```text
instruments
market_data
market_data_revisions
data_imports
data_quality_issues
indicator_values
swing_points
fibonacci_setups
fibonacci_levels
support_resistance_zones
analysis_runs
analysis_snapshots
analysis_comparisons
scenarios
price_targets
target_events
market_structure_events
backtest_runs
backtest_results
ai_reports
notification_events
scheduled_jobs
```

Requirements:

- Appropriate foreign keys
- Unique constraints
- Timestamp indexes
- Instrument/timeframe indexes
- Idempotent writes
- Transactional integrity
- Alembic migrations
- SQLite/PostgreSQL compatibility
- Immutable historical snapshots
- Traceability from every analysis result to its source data revision

Use JSON fields only where flexible structured data is more appropriate than normalized relational fields.

Document all tables in DATA_DICTIONARY.md.

Create an ER diagram using Mermaid.

## 16. Phase 4 — Backtesting and Analysis Evaluation

Build an event-driven or sequential walk-forward backtesting engine.

The engine must simulate the information available at each historical timestamp.

It must not simply calculate swing points using the entire dataset and then pretend that historical signals were available immediately.

At each evaluation step:

1. Restrict data to information available at the current timestamp.
2. Calculate or update technical indicators.
3. Confirm only eligible swing points.
4. Generate an analysis snapshot.
5. Register scenarios and price targets.
6. Evaluate previously registered targets.
7. Persist results.

### Evaluation Metrics

Implement:

- Target Hit Rate
- Conditional Scenario Success Rate
- Directional Accuracy
- Trend Classification Accuracy
- Average Time to Target
- Median Time to Target
- False Breakout Rate
- Scenario Invalidation Rate
- Target Expiration Rate
- Ambiguous Outcome Rate
- Maximum Favorable Excursion
- Maximum Adverse Excursion

Define denominators and evaluation horizons explicitly.

Support evaluation horizons such as:

```text
5 trading sessions
10 trading sessions
20 trading sessions
60 trading sessions
```

Report sample size and unresolved outcomes alongside success rates.

Where appropriate, report confidence intervals.

For a separate optional rule-based simulated strategy, support:

- Entry rules
- Exit rules
- Stop-loss rules
- Transaction costs
- Spread
- Slippage
- Position sizing assumptions
- Maximum Drawdown
- Profit Factor
- Sharpe Ratio

Do not report trading performance metrics from analytical price targets unless explicit execution rules have been defined.

### Validation

Implement:

- Chronological train/validation/test splits
- Walk-forward evaluation
- Out-of-sample evaluation
- Parameter sensitivity analysis
- Baseline comparisons
- Reproducible configurations

Prevent optimization against the final test dataset.

Distinguish historical backtested signals from analysis snapshots actually generated and stored in production.

## 17. Phase 5 — REST API

Create a versioned REST API under `/api/v1`. Its version identifies the HTTP contract. Apply the compatibility rules in §31.1 when extending the product.

Implement endpoints equivalent to:

```text
GET    /health
GET    /ready

GET    /api/v1/instruments
POST   /api/v1/instruments
GET    /api/v1/instruments/{symbol}

POST   /api/v1/data/import
POST   /api/v1/data/sync
GET    /api/v1/data/quality
GET    /api/v1/market-data/{symbol}

GET    /api/v1/indicators/{symbol}
GET    /api/v1/swings/{symbol}
GET    /api/v1/fibonacci/{symbol}
GET    /api/v1/market-structure/{symbol}
GET    /api/v1/support-resistance/{symbol}

POST   /api/v1/analysis/run
GET    /api/v1/analysis/latest/{symbol}
GET    /api/v1/analysis/history/{symbol}
GET    /api/v1/analysis/snapshots/{analysis_id}
GET    /api/v1/analysis/compare
GET    /api/v1/analysis/targets/{symbol}
GET    /api/v1/analysis/scenarios/{symbol}

POST   /api/v1/backtests/run
GET    /api/v1/backtests
GET    /api/v1/backtests/{run_id}

POST   /api/v1/reports/generate
GET    /api/v1/reports/{report_id}
```

Support:

- Pydantic request/response schemas
- Pagination
- Date-range filters
- Instrument filters
- Timeframe filters
- As-of analysis
- Appropriate HTTP status codes
- Structured error responses
- OpenAPI documentation
- Authentication for sensitive and write endpoints

Historical analysis requests must not modify the current live analysis state unless explicitly requested.

Long-running backtests and analysis jobs must expose clear execution status and error information.

## 18. Phase 6 — Interactive Dashboard

Build a Streamlit dashboard consuming the FastAPI backend.

Do not duplicate calculation logic in the dashboard.

### Page 1: Market Overview

Show:

- Latest price
- Data timestamp
- Daily change
- Weekly change
- Monthly change
- Trend summary
- Daily/Weekly/Monthly classification
- Active Fibonacci setup
- Major support and resistance
- Current scenarios
- Data freshness and quality warnings

### Page 2: Technical Chart

Use Plotly interactive candlestick charts.

Support:

- Instrument selector
- Timeframe selector
- Date range selector
- Zoom and pan
- SMA/EMA overlays
- Swing markers
- HH/HL/LH/LL labels
- Fibonacci Retracement overlays
- Fibonacci Extension overlays
- Support/resistance zones
- Confluence zones
- RSI subplot
- MACD subplot
- ATR subplot

Clearly distinguish confirmed and candidate swings.

Allow toggling individual indicators.

Allow selecting active, historical, and user-defined Fibonacci setups.

Display incomplete candles differently from completed candles.

### Page 3: Fibonacci Analyzer

Provide:

- Automatic anchor detection
- Manual Swing High/Low input
- Manual ABC projection
- Retracement calculator
- Extension calculator
- Multiple Fibonacci setup comparison
- Confluence visualization
- Anchor selection rationale

Manual calculations must not overwrite automated analysis setups unless explicitly saved as a user-defined setup.

### Page 4: Continuous Analysis

Display:

- Current analysis
- Previous analysis
- Indicator changes
- Trend changes
- Fibonacci setup changes
- Active scenarios
- Previous scenario outcomes
- Target tracking
- Analysis timeline

Provide historical as-of analysis selection.

### Page 5: Backtesting

Display:

- Methodology
- Backtest period
- Strategy parameters
- Sample size
- Target Hit Rate
- Directional Accuracy
- Scenario outcomes
- Time to Target
- Sensitivity analysis
- Out-of-sample results

Clearly label simulated strategy metrics separately from analytical accuracy metrics.

### Page 6: Data Management

Provide:

- CSV upload
- Import preview
- Import summary
- Data-quality report
- Historical data table
- Data provider status
- Last successful update
- Manual synchronization
- Rejected record details

### Page 7: AI Analyst

Provide:

- Generate analysis report
- Compare previous analysis
- Explain trend changes
- Explain Fibonacci levels
- Explain technical indicators
- Thai/English language selection
- Report export
- Chat with analysis data

AI-generated statements must reference the relevant snapshot ID, data cutoff, and calculated evidence.

## 19. Phase 7 — AI Analyst

Implement an LLM provider abstraction.

Support an OpenAI-compatible provider and a mock provider for testing.

Keep provider credentials outside source code.

The AI module must consume a structured analysis context generated by the deterministic engine.

Example:

```json
{
  "instrument": "XAU/USD",
  "as_of": "2026-12-04",
  "data_quality": {},
  "latest_price": null,
  "timeframe_analysis": {},
  "market_structure": {},
  "fibonacci_setups": [],
  "technical_indicators": {},
  "support_zones": [],
  "resistance_zones": [],
  "scenarios": [],
  "previous_analysis": {},
  "comparison": {},
  "target_evaluation": {},
  "methodology_version": ""
}
```

The example is a schema illustration, not actual market data.

The LLM must:

1. Summarize market direction.
2. Distinguish recovery from trend reversal.
3. Explain agreement and disagreement between indicators.
4. Interpret Fibonacci Retracement.
5. Interpret Fibonacci Extension.
6. Identify important support/resistance zones.
7. Explain conditional scenarios.
8. Compare previous and current analysis.
9. Evaluate earlier analysis outcomes.
10. Describe limitations and contradictory evidence.

Use structured output validated by Pydantic.

Suggested report structure:

```text
Executive Summary
Latest Market Data
Daily Trend
Weekly Trend
Monthly Trend
Market Structure
Fibonacci Retracement
Fibonacci Extension
Support and Resistance
Confluence Zones
Momentum and Volatility
Comparison with Previous Analysis
Historical Target Evaluation
Bullish Scenario
Sideways Scenario
Bearish Scenario
Invalidation Conditions
Data Quality and Limitations
Conclusion
```

Maintain versioned prompts for:

- Daily analysis
- Weekly analysis
- Monthly analysis
- Annual analysis
- Comparison report
- Backtest interpretation

Validate AI-generated numerical claims against the structured engine output.

Unsupported values must be rejected, flagged, or excluded.

Treat externally retrieved data and user-provided files as untrusted input, not executable instructions.

Do not allow the LLM to execute arbitrary SQL, shell commands, or unrestricted tools.

If the LLM fails, provide a deterministic template-based report.

## 20. Phase 8 — Automation and Notifications

Implement scheduled workflows.

Support configurable schedules, with Asia/Bangkok as the default display timezone.

Proposed schedule:

- Daily update: 07:00, after verifying the relevant market session is complete.
- Weekly report: Saturday at 08:00.
- Monthly report: first day of the following month.
- Annual report: after the final trading session of the year is finalized.

Schedules must account for market-session boundaries, holidays, data availability, and provider latency.

Do not repeatedly analyze unchanged data unless explicitly requested.

### Daily Workflow

```text
Fetch market data
→ Validate data
→ Update database
→ Run analysis
→ Compare previous analysis
→ Evaluate previous targets
→ Generate report
→ Evaluate notification rules
→ Send notifications
```

### Telegram Commands

Implement:

```text
/start
/help
/status
/price
/trend
/fibo
/support
/resistance
/scenario
/compare
/targets
/report
/backtest
```

Allow optional instrument and timeframe arguments.

Restrict access using an authorized Telegram Chat ID allowlist.

### Notification Events

Support:

- New confirmed Swing High
- New confirmed Swing Low
- Fibonacci target touched
- Fibonacci target close-confirmed
- Support breakdown
- Resistance breakout
- Market structure change
- Trend classification change
- Scenario invalidation
- RSI threshold event
- MACD crossover
- Data update failure

Implement:

- Event deduplication
- Cooldown periods
- Notification preferences
- Retry handling
- Delivery history

Do not send duplicate notifications for the same event.

Use scheduler locking or a single scheduler worker to prevent duplicate jobs in multi-worker deployments.

## 21. Reporting Engine

Support report generation in:

- Markdown
- JSON
- CSV
- HTML

PDF export is optional and may be added after the core system is stable.

Provide Thai and English reports.

Use UTF-8 throughout.

Generate reports named with instrument, timeframe, date, and analysis ID.

Every report must include:

- Market data source
- Data cutoff timestamp
- Analysis timestamp
- Methodology version
- Data-quality status
- Technical calculations
- Scenario conditions
- Limitations
- Analysis snapshot ID

Generated reports must be reproducible from their stored analysis snapshots.

## 22. CLI Interface

Provide a consistent CLI, for example:

```bash
gold-engine db migrate

gold-engine data import \
  --symbol XAU/USD \
  --file "data/raw/XAU_USD Historical Data.csv"

gold-engine data sync \
  --symbol XAU/USD

gold-engine analyze \
  --symbol XAU/USD \
  --timeframe 1D

gold-engine analyze \
  --symbol XAU/USD \
  --as-of 2026-12-04 \
  --all-timeframes

gold-engine compare \
  --symbol XAU/USD \
  --from 2026-12-04 \
  --to 2026-12-31

gold-engine backtest \
  --symbol XAU/USD \
  --start 2020-01-01 \
  --end 2026-12-04

gold-engine report generate \
  --symbol XAU/USD \
  --language th

gold-engine scheduler start
```

The CLI must call the same application services used by the API.

Document actual supported commands in README.md.

Provide useful exit codes and error messages.

## 23. Security and Production Requirements

Implement:

- Environment-based secrets
- API key authentication or another suitable configurable authentication method
- Authorization for administrative operations
- Input validation
- File upload size limits
- Safe file handling
- SQL injection prevention
- Restricted CORS
- Rate limiting where appropriate
- Structured application logging
- Health checks
- Readiness checks
- Database backup and restoration procedures
- Request timeouts
- Exception handling
- Dependency security scanning

Do not log:

- API keys
- LLM credentials
- Telegram Bot tokens
- Authorization headers

Use parameterized database operations.

Use a non-root Docker container where practical.

Do not expose database ports publicly by default.

Do not require external services for basic local CSV analysis.

Provide `.env.example` with documented variables and safe placeholders.

## 24. Testing Requirements

Create comprehensive tests.

### Unit Tests

Test:

- Fibonacci Retracement formulas
- Bullish and bearish Fibonacci Extension
- Invalid Fibonacci anchors
- Swing detection
- Swing confirmation timestamps
- Candidate swing updates
- Confirmed swing stability
- SMA
- EMA
- RSI
- MACD
- ATR
- ADX
- Support/resistance clustering
- Trend classification
- Scenario generation
- Target tracking

Use manually verified numerical fixtures for Fibonacci calculations.

Use reference indicator datasets or independently verified expected values.

Do not generate expected test values using the same implementation under test.

### Data Tests

Test:

- CSV with descending date order
- Thousands separators
- Missing volume
- Duplicate records
- Invalid OHLC values
- Conflicting source records
- Overlapping CSV imports
- Corrected historical prices
- Incremental updates
- Weekly aggregation
- Monthly aggregation
- Incomplete candles
- Insufficient history

### Regression Tests

Verify that:

- Importing identical data twice produces no duplicates.
- Identical data and configuration generate equivalent analysis results.
- Future data does not change a previously saved snapshot.
- Confirmed swings do not repaint.
- Previous Fibonacci targets remain traceable.
- Analysis comparisons correctly identify changed values.
- A target is not evaluated before its creation timestamp.
- Same-bar target/invalidation ambiguity is handled conservatively.

### Look-ahead Bias Test

Run analysis against a dataset truncated at date T.

Then run an as-of T analysis against a dataset containing data after T.

Using the same historical data revision and configuration, both results must be equivalent.

This is a mandatory acceptance test.

### Integration Tests

Test:

- Database migrations
- CSV ingestion pipeline
- Analysis pipeline
- API endpoints
- Dashboard data access
- Mock data provider
- Mock LLM provider
- Telegram notification deduplication
- Scheduled job execution

Aim for high test coverage of all financially relevant calculation modules.

Do not optimize test coverage percentages at the expense of correctness.

## 25. Initial Acceptance Scenario

Use the actual supplied historical XAU/USD CSV file as the initial dataset.

First generate a verified data-quality report.

Determine the real latest available market date from the file.

Do not hard-code prices, swing points, or indicators from earlier conversational analysis.

Recalculate and verify all values independently.

If earlier analysis figures differ, provide a reconciliation report explaining:

- Source data differences
- Anchor selection differences
- Indicator methodology differences
- Calculation errors
- Data revision differences

Create an initial analysis snapshot.

Generate:

1. Daily analysis
2. Weekly analysis
3. Monthly analysis
4. Fibonacci Retracement report
5. Fibonacci Extension report
6. Support/resistance report
7. Conditional scenario report
8. Historical backtest report
9. Interactive technical chart
10. Initial Thai-language analysis report

Then test a simulated incremental update.

Do not present simulated market prices as actual prices.

Verify that:

- The new data is imported correctly.
- The old snapshot remains unchanged.
- Previous targets are evaluated.
- Fibonacci anchors change only when the configured rules require it.
- A new snapshot is generated.
- The comparison report explains what changed.

The user must subsequently be able to upload an updated CSV at year-end and receive a continuous analysis comparing it with the initial December analysis.

## 26. Phase 9 — Production Readiness

Provide Docker Compose services for:

- PostgreSQL
- FastAPI backend
- Streamlit dashboard
- Scheduler
- Telegram worker, optional

Provide a local development mode that uses SQLite and does not require Docker.

Document:

- Local setup
- Database migration
- First CSV import
- Initial analysis
- Dashboard startup
- API usage
- Data synchronization
- Scheduler setup
- Telegram setup
- AI configuration
- Production deployment
- Backup and restore
- Troubleshooting

Add CI configuration to run linting, type checking, and tests.

Perform final integration testing.

## 27. Development Workflow for Coding Agents

After Phase 0 approval, work incrementally through the authorized V1 implementation phases. Use §31 to track later releases and their separate authorization gates.

Before implementing each phase:

1. Read AGENTS.md.
2. Read DEVELOPMENT_PLAN.md.
3. Read PROGRESS.md.
4. Review existing code and architectural decisions.
5. Identify the next unfinished tasks.
6. Define acceptance tests.

During implementation:

- Keep changes focused.
- Avoid unnecessary abstractions.
- Do not replace working modules without a justified reason.
- Do not delete user data.
- Do not hide failures.
- Record important architectural decisions.
- Use mocks for external services during automated testing.

After each phase:

1. Run relevant unit tests.
2. Run regression tests.
3. Run integration tests where applicable.
4. Run Ruff.
5. Run mypy.
6. Review security and data-quality implications.
7. Update documentation.
8. Update PROGRESS.md.
9. Update DEVELOPMENT_PLAN.md.
10. Record unresolved issues.

If tests fail, fix the issues before marking the phase complete.

When context becomes limited, update project documentation sufficiently for another coding agent to continue without losing context.

At the end of Phase 0, deliver the planning package and wait for explicit approval. In an authorized implementation session, continue within the approved version and phase scope.

Do not claim a feature is complete unless it is implemented and verified.

If an external credential is unavailable, implement the relevant interface and mock integration, document the blocker, and continue with independent tasks.

## 28. Definition of Done

The V1 implementation is considered complete only when the following criteria and the V1 acceptance gate in §31.2 are satisfied:

- Historical CSV import works.
- Incremental import is idempotent.
- Daily, weekly, and monthly analysis works.
- Fibonacci calculations pass reference-value tests.
- Swing detection avoids look-ahead bias.
- Confirmed swings remain stable.
- Historical snapshots are persisted.
- Previous and current analysis can be compared.
- Historical targets can be evaluated.
- Backtesting is reproducible.
- Dashboard is functional.
- REST API is documented.
- AI analysis is grounded in deterministic results.
- The system works without an LLM API key.
- Scheduling supports recurring analysis.
- Telegram notifications are testable and deduplicated.
- Docker deployment is documented and tested where the environment permits.
- Security requirements are addressed.
- Documentation is complete.
- Automated tests pass.

External integrations requiring user credentials must be clearly marked as pending live verification if those credentials are unavailable.

## 29. V1 Final Deliverables

Deliver by the V1 release. For the Phase 0 handoff, follow §30:

1. Complete Python source code.
2. Database schema and migrations.
3. Analysis Engine.
4. Fibonacci Engine.
5. Swing Detection Engine.
6. Market Structure Engine.
7. Continuous Analysis Engine.
8. Backtesting Engine.
9. REST API.
10. Streamlit Dashboard.
11. AI Analyst.
12. Telegram integration.
13. Scheduled analysis workflows.
14. Automated test suite.
15. Docker configuration.
16. AGENTS.md.
17. Architecture documentation.
18. Development plan.
19. Data dictionary.
20. Analysis methodology.
21. User guide.
22. Initial verified XAU/USD analysis report.
23. Initial historical performance evaluation.
24. Final implementation and verification summary.

The final summary must distinguish:

- Implemented features
- Verified features
- Test results
- Known limitations
- Pending external integrations
- Remaining technical debt
- Instructions to run the system

## 30. Current Scope — Phase 0 Only

For this session, execute Phase 0: Project Foundation, Architecture, Planning, and Documentation only. Prioritize correctness, reproducibility, historical traceability, and maintainability over premature UI polish.

Use §§1–29 as the V1 master specification and §31 as the product roadmap. In Phase 0, document the extension points and track open decisions for V2–V5.

Your tasks are:

1. Inspect the project directory and development environment.
2. Inspect and validate the supplied XAU/USD historical CSV file.
3. Review all functional and non-functional requirements.
4. Design the system architecture and database schema.
5. Define the technical analysis methodology and calculation rules.
6. Identify architectural risks, mathematical assumptions, and external dependencies.
7. Create all required project documentation under docs/.
8. Create AGENTS.md containing persistent instructions for future coding agents.
9. Create a detailed implementation plan with task IDs, dependencies, acceptance criteria, and testing requirements.
10. Create a requirements traceability matrix linking requirements to implementation tasks and acceptance tests.

Do not implement application source code, APIs, dashboards, database migrations, or production integrations during this phase.

Do not proceed to Phase 1 or implement any V2–V5 capabilities during Phase 0.

At the end of Phase 0, provide a summary of all documents created, architectural decisions, assumptions, unresolved issues, and implementation readiness.

Stop and wait for explicit approval before starting implementation.

## 31. Versioned Product Roadmap

### 31.1 Phase, Release, and Approval Rules

Phase 0 is the planning prerequisite for V1. Phases 1–9 deliver V1. V2–V5 are sequential product releases with separately approved scope and implementation plans. Keep existing phase numbers and task IDs (for example, `P00-T01` and `P01-T01`). Assign later releases their own version-prefixed task IDs when their plans are approved. Product release numbers, HTTP API versions, and methodology and algorithm versions each follow their own compatibility rules. Preserve existing `/api/v1` clients as compatible capabilities are added. Plan and document migrations for breaking changes.

| Work scope | Existing phase and specification mapping |
| --- | --- |
| Phase 0 | Project foundation in §§6 and 30 and the planning gate below |
| V1 Phases 1–2 | Historical data and providers in §§7–8. Technical analysis and scenarios in §§9–13. |
| V1 Phases 3–4 | Historical state and database design in §§14–15. Backtesting and evaluation in §16. |
| V1 Phases 5–7 | REST API, dashboard, and AI Analyst in §§17–19 |
| V1 Phases 8–9 | Automation, notifications, and reporting in §§20–21. Production readiness in §26. |
| V1 shared and release criteria | CLI, security, testing, and initial acceptance in §§22–25. Workflow, Definition of Done, and deliverables in §§27–29. |

**Phase 0 gate.** Review the planning package and traceability matrix against §§6 and 30. Confirm the architecture, data model, and methodology are documented, the supplied XAU/USD CSV inspection and validation are recorded, and each V1 requirement maps to a task and a planned verification. Record assumptions, dependencies, unresolved decisions, and readiness in the handoff. Starting Phase 1 requires explicit approval.

Before starting V2, V3, V4, or V5, verify the preceding release gate and obtain explicit approval for the next release's requirements, dependencies, acceptance thresholds, and implementation plan. Record gate evidence and blockers in the development plan and progress log. Apply the reproducibility, point-in-time, historical traceability, data-quality, and decision-support constraints in §3 throughout. The extension points below are design requirements for the applicable release. In Phase 0 they belong in documentation.

### 31.2 V1 — Gold Technical Analysis

- **Requirements.** Deliver the XAU/USD spot scope in §§1–29, including Fibonacci retracement and extension, technical indicators, multi-timeframe and historical analysis, backtesting, and the specified CLI, API, dashboard, reports, automation, and notifications.
- **Dependencies.** Approved Phase 0 handoff, inspected XAU/USD historical CSV, documented trading-session rules, reference fixtures, and the application and storage stack in §4. Track external provider suitability and live integration credentials separately under the existing CSV-only and mock verification provisions.
- **Acceptance gate.** Satisfy §§24–25 and 28. Verify reference calculations, idempotent imports, look-ahead and confirmed-swing stability, and the initial verified analysis from the actual CSV. Replay an incremental update and verify the prior snapshot stays unchanged, targets are evaluated, and the comparison explains changes. Record live verification that remains pending under §28.
- **Architecture extension points.** Use the instrument registry and canonical OHLCV schema, market-data provider interface, deterministic analysis services, and versioned immutable snapshots as V1 boundaries. Keep instrument and session rules configurable across CLI, API, and dashboard.

### 31.3 V2 — Multi-Asset Analysis

- **Requirements.** Extend analysis to the SET Index and Thai equities, US stocks, silver (XAG/USD spot), forex, and cryptocurrency. Model identifiers, venue, quote currency, calendars, session boundaries, and volume availability per instrument. Preserve corporate-action and adjustment provenance where applicable, and report unsupported data or insufficient history explicitly.
- **Dependencies.** The V1 gate, documented provider coverage and usage rights, exchange calendars and timezones, adjustment policies for equities and indices where applicable, and representative point-in-time datasets for each asset group.
- **Acceptance gate.** Verify V1 gold regression tests and end-to-end ingest, analysis, snapshot, and retrieval for the SET Index, a Thai equity, a US stock, XAG/USD, a forex pair, and a cryptocurrency. Exercise holidays and shortened sessions, applicable daylight-saving changes, 24/7 bars, an equity corporate action, missing volume, and data-revision replay. Confirm instrument IDs and instrument-scoped queries keep data and results isolated.
- **Architecture extension points.** Extend the instrument registry and provider adapters with calendar, symbol-mapping, aggregation, and adjustment policies. Reuse the common analysis and reporting services and expose instrument capability metadata through compatible interfaces.

### 31.4 V3 — Macro & Fundamental Analysis

- **Requirements.** Add the US Dollar Index (DXY), US Treasury yields, real yields, Fed decisions and communications, inflation releases, and an economic calendar. Expose series definitions, units, source, observation period, publication time, revision vintage, and availability time. Keep technical signals and macro context individually traceable.
- **Dependencies.** The V2 gate, documented sources and usage rights, approved series definitions and maturities, timestamp and revision semantics, and historical release calendars and vintage data. Record coverage limits where a trustworthy point-in-time archive is unavailable.
- **Acceptance gate.** Verify all listed inputs against source fixtures. Replay an analysis before and after a release and after a subsequent revision. Show that each cutoff sees only the eligible vintage and that scheduled events, published results, missing observations, and stale feeds are distinguishable. Re-run the V1/V2 technical regressions.
- **Architecture extension points.** Add macro-series and event adapters beside market-data providers. Store vintage-aware macro observations and events in separate schemas, and compose macro context into analysis through an explicit `as_of` query and provenance references.

### 31.5 V4 — AI Market Intelligence

- **Requirements.** Add sourced news analysis, market sentiment, regime detection, and statistical models. Record evidence, model and feature versions, time cutoffs, uncertainty, and evaluation limits. Keep the V1 structured AI interpretation and deterministic fallback available.
- **Dependencies.** The V3 gate, news sources with permitted access and reuse, reliable publication and availability timestamps, deduplication rules, labeled or independently reviewed evaluation data where applicable, and approved time-based evaluation protocols.
- **Acceptance gate.** Trace factual and quantitative claims in a representative report to the source record or verified calculation. Reproduce regime and statistical outputs using pinned inputs and versions. Use chronological out-of-sample evaluation against predeclared baselines and thresholds, test leakage and delayed news, and verify graceful fallback for stale feeds or AI failure.
- **Architecture extension points.** Use news ingestion and evidence storage beside V3 feeds. Expose a versioned feature and model evaluation interface, and pass typed intelligence and evidence references to the existing report and AI layers.

### 31.6 V5 — Agentic Investment Research

- **Requirements.** Provide an MCP server so other AI agents can retrieve verified analysis snapshots, evidence, and report outputs directly. Support portfolio monitoring and automated research with source-linked results, bounded permissions, and audit records. Portfolio monitoring uses read-only holdings inputs. The platform remains a decision-support system under §3.
- **Dependencies.** The V4 gate, stable application-service and snapshot schemas, an approved MCP client/server compatibility target, identity and permission rules, authorized portfolio input sources, and agreed research schedules and limits.
- **Acceptance gate.** Connect a supported MCP client and verify it can retrieve an authorized instrument's historical snapshot and provenance. Test invalid arguments, access denial, and portfolio isolation. Replay a monitored portfolio and a scheduled research run, verifying evidence links, deduplication, audit history, and safe recovery after a tool or job failure. Verify MCP and agent permissions expose no trading or brokerage actions.
- **Architecture extension points.** Use a thin MCP adapter over existing query services and versioned schemas. Keep portfolio inputs and research orchestration behind separate application services. Apply per-tool authorization, quotas, and audit logging at the service boundary.
