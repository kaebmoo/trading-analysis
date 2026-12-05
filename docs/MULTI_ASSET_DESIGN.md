# V2 · Instrument and market policies

Concept · separate release approval required · [Documentation index](INDEX.md)

Extends [market inputs](DATA_SOURCES.md) without asset-specific branches in the indicator engine.

An instrument has a permanent ID, asset class and units. Listings and provider aliases have venue and validity intervals. Distinguish index points, share price, metal weight, FX base/quote and token pair. Pin tick precision, trusted volume kind, quote basis, calendar, trade date, overnight boundaries, half days, DST and 24/7 conventions. Add 4H, 1H or 15-minute intervals only from eligible finer-grained observations. Disambiguate minute codes from monthly 1M.

Keep raw and adjusted series separate. Corporate actions have announcement, effective and knowledge times, factor vintage and source. Rebuild split or total-return series only from eligible actions. Retain delisted instruments and historical index membership. Adjust volume consistently when defined. Validate per-asset price domain before applying log returns or percentage geometry.

Cross-asset comparisons pin a reporting currency, observable FX path, conversion time, return basis and maximum staleness. Align by common knowledge instants with missing-market flags. Never forward-fill closed sessions into synthetic candles. Calendar profiles and configuration overrides are versioned per instrument. Validate representative coverage under [G2](PRODUCT_ROADMAP.md).
