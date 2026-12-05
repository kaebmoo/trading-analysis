# System architecture and continuous analysis

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

Proposed V1 modular monolith. Read the [decision log](DECISIONS.md) for alternatives, [dictionary](DATA_DICTIONARY.md) for the ER model and [extension map](EXTENSIBILITY.md) for later releases.

## V1 operating profile

The owner selected single-user operation on a personal machine with SQLite and occasional manual CSV uploads. The [C2 decision record](DECISIONS.md) sets out the approved allocation of mechanisms across phases. The diagrams describe the complete logical V1 capabilities. The local CLI can run services inline. The worker sequence applies when durable jobs are enabled. Batch uploads can span several market sessions. D08 is the decision point for how to evaluate conditions discovered on upload.

## System context

Under the post-R4 D05/D06 amendment, Phase 1 persists daily revisions in seven application tables. Weekly and monthly candles are calculated on read at one pinned cutoff and generation. The result carries an ordered list of source revisions. The [dictionary](DATA_DICTIONARY.md) specifies how a later snapshot identifies a computed candle.

```mermaid
flowchart LR
    U[Researcher or operator] -->|CLI or browser| P[Trading analysis]
    F[Local CSV] --> P
    M[Approved spot provider] --> P
    P -->|permitted evidence| L[Optional LLM]
    L -->|untrusted interpretation| P
    P -->|authorized reports| U
    P <-->|restricted bot| T[Telegram]
```

## Components and dependencies

```mermaid
flowchart TB
    UI[Streamlit and Plotly] --> API[FastAPI]
    API --> S[Python application services]
    CLI[CLI] --> S
    W[Scheduler and bot adapters] --> S
    S --> D[Pure domain calculations and event rules]
    S --> P[Repository, clock and provider protocols]
    A[SQLAlchemy, HTTPX, CSV and mock adapters] -. implement .-> P
    A --> DB[(SQLite or PostgreSQL)]
    S --> R[Evidence validation and rendering]
```

One package and release, several process roles. Keep PLAN §5 directories with `src/trading_analysis` and command `trading-analysis`. No legacy installation exists to migrate. The composition root injects settings, units of work, provider implementations and clocks. Domain code accepts typed, ordered data and returns values/events. No network, SQL, UI state, prompts or system clock inside calculations. Application services enforce authorization and transactions for all callers. FastAPI owns the HTTP schema. Streamlit calls HTTP only. CLI and workers call the same services in process.

| Owner | Contract and boundary |
|---|---|
| Registry and calendars | Resolve stable instrument, ticker alias and permitted series/profile at cutoff. List expected sessions, periods and capability flags |
| Data | Preview/import/sync → receipt and changes by earliest affected timestamp. Quality and market queries return only authorized revisions |
| Technical | Indicators → confirmed swings → structure → setup selection and geometry → zones → trend → conditional scenarios. Breaks reference pre-step levels |
| Analysis | Run, retrieve, compare and evaluate. Own live pointer, immutable snapshots, evidence and outcome ledger |
| Evaluation | Run isolated clock and store experiments. Reuse analysis steps, never move live pointer |
| Reporting and AI | Obtain snapshot and comparison by ID. Render deterministic evidence, optionally validate interpretation. Persist artifact and lineage |
| Operations | Claim durable work, schedule by market completion, dispatch allowed outbox events, audit outcomes |

Versioned YAML defaults → instrument overrides → permitted, bounded run overrides. Pydantic Settings supplies deployment and secrets separately. Resolve once, reject unknown fields, persist canonical nonsecret effective configuration. Record engine build, methodology, per-detector versions, seed, dependency and calendar versions. No service assumes every instrument has volume or a fixed global close.

## Data flow

```mermaid
flowchart LR
    F[Bytes or feed batch] --> V[Mapping and validation]
    V --> Q[Quarantine and receipt]
    V --> B[Versioned bars]
    B --> G[Final period aggregation]
    G --> I[Pinned input manifest]
    I --> C[Calculations and prior outcome evaluation]
    C --> H[Atomic snapshot and comparison]
    H --> O[Outbox and reports]
    H --> A[Historical queries]
```

## Continuous analysis sequence

```mermaid
sequenceDiagram
    participant U as Import service
    participant B as Database
    participant W as Analysis worker
    participant E as Domain engine
    participant R as Report worker
    U->>B: Commit revisions, receipt and dependent work
    W->>B: Claim job and read head plus all open obligations
    B-->>W: Consistent revision manifest and lineage
    loop Each unseen eligible daily session
        W->>E: Evaluate prior conditions and targets on frozen levels
        W->>E: Advance indicators, confirmations and setup states
    end
    E-->>W: New eligible cards, events, snapshots and differences
    W->>B: Check head and input generation, commit bundle and outbox
    R->>B: Claim report, load committed evidence
    R->>B: Append validated artifact and delivery intents
```

### Publication boundary

1. First import records actual observation time. Build eligible history from the seed origin, without pretending past live decisions occurred. Publish the initial bundle at the actual decision time. Each child snapshot declares timeframe, horizon and its own last completed end. Bind all children to one knowledge cutoff. Use explicit unavailable states.
2. Incremental analysis reads all outstanding cards, including older issues. Process every unseen daily bar, even when only publishing one bundle at the batch cutoff. Apply prior predicates before new registrations. Recompute higher periods only when affected. Carry unchanged timeframe snapshots by reference and overlay newer outcome events as of the bundle. Avoid duplicate issues for an unchanged period.
3. **Delayed upload** can assess already armed targets on subsequently observed full bars. In live mode confirmations discovered only on upload cannot arm a target retrospectively. Publish decisions with actual availability, censor missed opportunities and offer a separate daily reconstruction. Versioned transitions distinguish bar time from decision time.
4. New sessions alone never replace anchors. Follow the [setup lifecycle](FIBONACCI_METHODOLOGY.md). Corrections rebuild dependent aggregates, recursive state and selection on a new branch. Show a correction diff. Preserve old forecasts and original evaluations. Evaluate outstanding obligations against subsequent eligible bars using their frozen rules. Corrections alone produce no fresh forecasts on the same period. An approved configuration or method change starts a new stream. Keep a frozen evaluator for pre-change obligations until expiry. Never pool outcomes under the new version.
5. Claim by unique run key. For automatic live work hash the stream, ordered eligible revision IDs, calendar and resolved versions. Exclude poll time and mutable job state. For explicit replay also key by requested cutoff, predecessor state and experiment. Compute outside the write lock over immutable inputs. In a short transaction compare expected head and input generation, append events, snapshots, comparison, completed job and outbox, then advance the live head. On conflict reload and retry. SQLite uses a serialized writer, PostgreSQL locks the stream row. Crash before commit publishes nothing. Crash after commit resumes durable work. Same data and settings give a no-op unless explicitly rerun in isolation.
6. Comparison returns IDs, both times and cutoffs, old/new close, Δ and 100Δ/old, class/score, changed indicators, swing confirmations, anchor IDs/levels, zones, reached/pending/expired/ambiguous targets, invalidations and new cards with event reasons. Mark incomparable units or changed methodology explicitly. History queries return the original state or an explicitly timestamped outcome overlay.

## Historical analysis lifecycle

```mermaid
flowchart TD
    A[Requested cutoff and mode] --> B[Pin eligible revisions and prior state]
    B --> C[Compute and validate]
    C --> D[Seal snapshot and digest]
    D --> E[Retrieve original evidence]
    D --> F[Append later outcome events]
    F --> G[Compare with successor]
    D --> H[Separate replay on corrected inputs]
    H --> G
```

## December walkthrough

The supplied file ends on **2026-12-04**. No snapshot exists yet. If rights and reconstruction assumptions are approved, S0 would model data through that session. December monthly input would still end in November if complete. Preserve S0, its manifest and original anchors. Actual production creation time would be later. Strict queries before first receipt cannot assert this file was available.

At a **hypothetical** end-of-December 2026 upload, compare checksum and overlap, retain unchanged bars, append revisions and evaluate every intervening session. For an illustrative S0 bullish card with resistance R, invalidation S and target X, two later qualifying closes arm X in daily replay. A following high ≥ X and low > S gives a touch. Low ≤ S in that bar produces ambiguity. A live batch cannot backdate the two decisions. If both confirming bars arrive together, apply their close predicates in order, but arm no earlier than publication of the batch decision. If the horizon has passed, record the missed opportunity as unarmed. The comparison must identify which mode produced each event. Other targets can remain pending across year-end.

If no replacement condition occurs, year-end S1 references the same setup. A qualifying confirmed successor has a new ID and links back. Include completed December only after the last scheduled session and all inputs finalize. Compare S0 and S1 with actual imported values when available. Verify S0's digest remains unchanged. No year-end price, hit, date of final session or market direction is assumed.
