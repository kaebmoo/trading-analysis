# V5 · Read-only portfolio monitoring

Concept · separate release approval required · [Documentation index](INDEX.md)

Defines the private holdings and risk boundary behind [permissioned tools](MCP_ARCHITECTURE.md).

Portfolio → authorized account → versioned holdings observation. Record owner, effective and received times, instrument IDs, quantity, units, cash, currency, source and correction lineage. Accept only authorized read-only imports. Restrict queries, caches, exports, keys and audit trails by owner and portfolio. Exclude holdings from external model contexts by default.

At cutoff join eligible holdings, actions, prices and FX under a pinned valuation policy. Value = quantity × unit multiplier × price × reporting-currency FX. Report missing/stale contributions and coverage. Suppress total risk when materially incomplete. Risk records pin valuation manifest, exposure weights, horizon, covariance/stress methodology, sample coverage and model version. Concentration, currency exposures and loss scenarios require signed assumptions about leverage, shorts and liabilities.

Replay a corrected holding and delayed FX quote. Confirm unchanged earlier valuation, denied cross-owner reads, deduplicated scheduled research and recovery after provider failure. No portfolio execution or order capability. See [G5](PRODUCT_ROADMAP.md).
