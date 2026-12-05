# V3 · Releases, filings and historical vintages

Concept · separate release approval required · [Documentation index](INDEX.md)

Adds economic and issuer evidence beside [V2 market series](MULTI_ASSET_DESIGN.md).

Economic series carry units, frequency, geography, seasonal basis and maturity. Cover DXY, nominal Treasury and real yields, Fed decisions/communications, CPI, PCE, employment and economic calendars. A scheduled event has schedule revisions. Its realized observation has reference period, public release instant, received/available times, provider and vintage. Preserve revisions and retractions. Never interpolate an unpublished release from its period end.

Issuer filing → version → fact includes issuer, period, filing acceptance/publication, accounting basis, currency, units, original/restated flag and source location. Earnings, dividends and valuation ratios reference eligible statements, action-adjusted share basis and contemporaneous price. Flag negative/zero denominators and stale FX. Cross-asset correlations declare sampling, lag, common eligible observations and count. Correlation conveys no causality.

At T filter by knowledge time first, then select the newest eligible vintage for each period. Keep scheduled, released, revised, missing and stale distinct. Example synthetic release due at 10:00, available 10:03, corrected at 12:00. At 10:02 no value, 10:04 original, 12:01 revised. Repeat with a filing restatement. Without an archive deny strict historical claims. Source rights, series definitions and filing normalization precede [G3](PRODUCT_ROADMAP.md).
