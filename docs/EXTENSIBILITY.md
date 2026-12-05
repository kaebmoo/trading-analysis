# Product architecture across releases

Concept · separate release approval required · [Documentation index](INDEX.md)

Extension boundaries for the [roadmap](PRODUCT_ROADMAP.md). V1 owns the shared services and history. Later boxes are conceptual.

```mermaid
flowchart LR
    V2[V2 instrument and session policies] --> B[V1 market and technical services]
    B --> E[Versioned evidence at a common cutoff]
    V3[V3 release and filing vintages] --> E
    V4[V4 news, features and evaluated models] --> E
    E --> Q[Application queries and reports]
    V5[V5 read-only holdings and risk] --> Q
    Q --> U[HTTP, CLI and dashboard]
    Q --> M[V5 permissioned MCP adapter]
    M --> A[Bounded research workflows]
```

| Keep stable in V1 | Extend at the owning release | Isolation rule |
|---|---|---|
| Series, instrument identity, calendar and provider protocols | Venue, adjustment, FX and asset profiles | Never relabel a series or reuse ticker text as identity |
| Knowledge filter, immutable manifests | Release, filing and event vintage references | Distinct typed records and clocks |
| Evidence references and rendering | Estimates, calibration, sourced news | Preserve origin, uncertainty and separate deterministic fallback |
| Service scopes, work and audit | Portfolio and research permissions | No order operations or arbitrary agent access |

Do not build empty future schemas, agent runtimes, distributed queues or services. Consider isolation only after measured resource conflicts, different security boundaries or independent release needs. See [compatibility](VERSION_COMPATIBILITY.md).
