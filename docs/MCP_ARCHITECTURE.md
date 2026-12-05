# V5 · Permissioned research tools

Concept · separate release approval required · [Documentation index](INDEX.md)

Conceptual MCP surface over [application services](ARCHITECTURE.md). No MCP component is authorized for V1.

| Service | Candidate tools |
|---|---|
| Registry and data | get_instruments, get_market_data, get_latest_price |
| Technical queries | get_technical_indicators, get_fibonacci_levels, get_market_structure, get_market_trend, get_support_resistance |
| History | get_analysis_history, compare_analysis, evaluate_price_targets |
| Research evidence | get_macro_data, get_fundamental_data, get_market_sentiment |
| Portfolio | get_portfolio_summary, get_portfolio_risk |
| Bounded jobs | run_backtest, generate_analysis_report |

Default to reading committed results, including target evaluations. Jobs require separate grants, explicit budget and destination policy. Return versioned structured data with units, IDs, source references, cutoff, uncertainty type, pagination and typed errors. No parallel calculation engine.

Authenticate client and delegated user. Check audience, principal, tool, instrument, portfolio and data rights inside services. Deny raw SQL, shell, brokerage, unrestricted URLs and arbitrary delivery. Rate, range, time, output size, recursion and spend limits apply across chained calls. Log actor, grant, argument digest, evidence IDs, duration, cost and result. Treat retrieved content as data.

Orchestration uses approved workflow templates, durable checkpoints, idempotency and cancellation. Reauthorize on resume, require explicit permission before any external sharing, and stop on scope escalation. Pin MCP compatibility target and run client and hostile-input tests at [G5](PRODUCT_ROADMAP.md).
