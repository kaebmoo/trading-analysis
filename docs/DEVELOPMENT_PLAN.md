# V1 phased implementation plan

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

The canonical task ledger preserves PLAN §31 IDs. Prefixing any ID with V1- gives the brief’s display alias, for example P00-T01 = V1-P00-T01. [Progress](PROGRESS.md) records gate status.

## Execution and Definition of Done

Read approved inputs → define cases → implement only authorized tasks → run listed tests and earlier regressions → check criteria → update docs → independent review → resolve findings → rerun → obtain explicit owner approval. Every phase after P00 depends on the signed previous gate. Rows within a phase run in order. TC numbers in each row refer to same-numbered AC entries in [Acceptance criteria](ACCEPTANCE_CRITERIA.md). Ranges are inclusive.

Task DONE requires its artifact and passing applicable evidence. Phase completion additionally requires updated scope, risks, decisions, progress and test records, zero unresolved CRITICAL/HIGH findings, independent verdict and owner sign-off. P00 DONE rows mean planning deliverables were checked by the author. G0 is approved. On 2026-12-05 the owner authorized Phase 1 (P01-T01 to P01-T04) within C6, C7 and the recorded limits. Phase 2 requires separate owner authorization after independent review of Phase 1. TODO means unstarted, IN_PROGRESS means active, BLOCKED requires evidence, owner and unblock condition. Later phases remain TODO until authorized. Apply [testing](TESTING_STRATEGY.md) and [security](SECURITY.md) incrementally, including schema changes beyond P01.

## Phase 0 · Project foundation

Inspect evidence and prepare the design for G0. Restrict local source excerpts. Check premature implementation and unsupported assumptions.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P00-T01|Brief and PLAN|Inventory repository, environment, CSV and provider evidence|001|DONE|
|P00-T02|P00-T01|Specify architecture, M1, contracts and future boundaries|002|DONE|
|P00-T03|P00-T02|Cross-check requirements, handoff and review packet|003|DONE|

**Review gate** — Record TC-001–003 evidence, independent findings and the owner's scope in Progress. Required documentation includes all indexed planning documents.

## Phase 1 · Historical data engine

Establish a repeatable offline input prefix. Gate all data by rights from the first import. Calendar uncertainty, hostile files and stale corrections can contaminate every downstream result.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P01-T01|G0 approved, independent C3–C5 review complete, owner authorization recorded for 2026-12-05|Local project and registry milestone|004–006|DONE|
|P01-T02|P01-T01|Authorized daily import milestone|007–008, 011|DONE|
|P01-T03|P01-T02|Computed period query milestone|009|DONE|
|P01-T04|P01-T03|Provider integration milestone|010, repeat 011|DONE (P01-T04.5 BLOCKED under D13)|

### Phase 1 implementation checklist

Keep the four parent IDs as milestones. A dotted suffix identifies one independently accepted deliverable. Work in listed order. Each item depends on the preceding applicable item and its parent prerequisites. TC-006 repeats after every migration. TC-011 must pass before the import command is enabled. Evaluate each case at the milestone where its fixtures exist and repeat the composed path at phase exit. A missing D13 admission blocks only the optional live adapter. Track that child separately and continue with mock sync.

| Child ID | Deliverable | Acceptance tests | Status |
|---|---|---|---|
| P01-T01.1 | Locked Python environment | TC-004a | DONE |
| P01-T01.2 | Repository privacy rules | TC-004b | DONE |
| P01-T01.3 | Offline settings | TC-004c | DONE |
| P01-T01.4 | CI workflow | TC-004d | DONE |
| P01-T01.5 | Registry migration | TC-006a, TC-006b | DONE |
| P01-T01.6 | Instrument and series resolver | TC-005a | DONE |
| P01-T01.7 | Session profile resolver | TC-005b | DONE |
| P01-T01.8 | Local migration command | TC-004e | DONE |
| P01-T02.1 | Rights decision and private audit boundary | TC-011a, TC-011b, TC-011c | DONE |
| P01-T02.2 | Market input migration | TC-006a, TC-006b | DONE |
| P01-T02.3 | Bounded CSV parser | TC-007a, TC-007b | DONE |
| P01-T02.4 | Row and session validator | TC-007c, TC-007d, TC-007e | DONE |
| P01-T02.5 | Finality evaluator | TC-007f, TC-007g | DONE |
| P01-T02.6 | Revision writer | TC-008a, TC-008b, TC-008c, TC-008d | DONE |
| P01-T02.7 | Import receipt | TC-007h | DONE |
| P01-T02.8 | Point-in-time daily query | TC-008e | DONE |
| P01-T02.9 | Local import command | TC-007i, TC-011a | DONE |
| P01-T03.1 | Weekly and monthly period query | TC-009a, TC-009b, TC-009c, TC-009d | DONE |
| P01-T04.1 | CSV provider adapter | TC-010a | DONE |
| P01-T04.2 | Mock provider adapter | TC-010a | DONE |
| P01-T04.3 | Bounded external transport | TC-010b, TC-010c | DONE |
| P01-T04.4 | External provider admission record | TC-010d | DONE |
| P01-T04.5 | Approved spot adapter (conditional) | TC-010e | BLOCKED |
| P01-T04.6 | Local sync command | TC-010f, TC-011a, TC-011b, TC-011c | DONE |

**Review gate** — Reconcile the seven-table boundary by reflection on both stores, complete the [Phase 1 acceptance checklist](ACCEPTANCE_CRITERIA.md), and record any conditional provider hold. Require offline install and command evidence, registry/profile configuration, rights decisions, schema diff, import and replay receipts. Never mark an unimplemented adapter DONE. Before authorizing Phase 2 resolve its methodological findings and re-review D07.

### Phase 1 review remediation · 2026-12-07

The original submission contains 24 child tasks. The owner assigned five additional review tasks within the four existing milestones. Their acceptance pairs are defined before implementation. [Owner record and findings](PROGRESS.md#remediation-tasks)

| Task | Deliverable | Acceptance tests | Status |
|---|---|---|---|
| P01-RW1 | Fixed hints for registration, activation and audit-directory permissions | TC-011d | DONE |
| P01-RW2 | Registry commands over profile and registry services | TC-004f | DONE |
| P01-RW3 | Guarded daily, weekly and monthly bar display | TC-009e | DONE |
| P01-RW4 | Importable sample, zero-valid warning and bounded late-session summary | TC-007j | DONE |
| P01-RW5 | First-import README walkthrough and corrected push and CI evidence | TC-004g | DONE |

### Phase 1 exit audit remediation · 2026-12-07

The independent exit audit at `7cc500d` reported findings V1-G1-001 to V1-G1-005. On 2026-12-07 the owner authorized their correction inside Phase 1. Acceptance pairs were defined before implementation. DONE records author evidence on both stores and awaits independent re-review. [Owner record and limits](PROGRESS.md#phase-1-exit-audit-and-remediation-of-v1-g1-001-to-v1-g1-005--2026-12-07)

| Task | Deliverable | Acceptance tests | Status |
|---|---|---|---|
| P01-RW6 | V1-G1-001 · later-row confirmation bound to rows accepted at the same generation | TC-007k | DONE |
| P01-RW7 | V1-G1-002 · one receipt instant through validation, storage and publication | TC-008f | DONE |
| P01-RW8 | V1-G1-003 · paginated provider reads bound to one source edition | TC-010g | DONE |
| P01-RW9 | V1-G1-004 · permitted source change percentage in private receipt evidence | TC-007m | DONE |
| P01-RW10 | V1-G1-005 · current status of the P1-R1 additions in the acceptance checklist | Documentary, TC-003 recheck | DONE |

## Phase 2 · Technical analysis engine

Produce hand-verifiable technical evidence without storage side effects. Bound configuration and precision. Watch seed drift, repainting and correlated evidence.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P02-T01|Phase 1 approval|Implement pure indicators and warm-up|012–014|TODO|
|P02-T02|P02-T01|Add confirmed legs, divergence and structure reducers|015–017|TODO|
|P02-T03|P02-T02|Add signed Fibonacci geometry, selection and transition rules|018–019|TODO|
|P02-T04|P02-T03|Build zones, independent timeframe trend, typed scenarios and bundle|020–023|TODO|

**Review gate** — Pass all assigned automated cases and applicable manual checks. Required documentation includes M1 versions, independent vectors, thresholds and comparison deltas.

## Phase 3 · Continuous analysis

Preserve decisions while evaluating every new bar. Restrict mutable state, fence writers and isolate corrections. Watch delayed evidence and duplicate decisions.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P03-T01|Phase 2 approval|Migrate history and implement manifests, sealing and live pointer|024|TODO|
|P03-T02|P03-T01|Implement frozen obligations, daily outcome ledger and overlays|025|TODO|
|P03-T03|P03-T02|Integrate update/replay orchestration, comparisons, analyze/compare CLI and deterministic report core|026–027|TODO|

**Review gate** — Pass all assigned automated cases and applicable manual checks. Required documentation includes schema, lifecycle, outcome and December replay guide.

## Phase 4 · Backtesting and evaluation

Measure historical analytical accuracy independently of live state. Enforce compute limits, isolate sealed holdout and reject future inputs. Watch overlapping labels.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P04-T01|Phase 3 approval|Implement sequential isolated runner, replay storage and CLI|028|TODO|
|P04-T02|P04-T01|Calculate all horizon populations and accuracy statistics|029|TODO|
|P04-T03|P04-T02|Add chronological folds, purging, baseline, uncertainty and sensitivity views|030|TODO|

**Review gate** — Pass all assigned automated cases and applicable manual checks. Required documentation includes experiment manifest, exclusion ledger, metrics and reproducibility instructions.

## Phase 5 · REST API

Expose governed versioned services and durable jobs. Authenticate from first route. Watch object-level leaks, stale previews and retry collisions.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P05-T01|Phase 4 approval|Implement scoped queries, probes, registry and schemas|031|TODO|
|P05-T02|P05-T01|Add bounded writes, report core, job leases and polling|032|TODO|
|P05-T03|P05-T02|Audit permissions, file controls, error hygiene and contracts|033|TODO|

**Review gate** — Pass all assigned automated cases and applicable manual checks. Required documentation includes OpenAPI, API_REFERENCE.md, examples and version policy.

## Phase 6 · Interactive dashboard

Expose seven backend-driven research pages. Protect session credentials and private caches. Watch unfinished bars and historical hindsight.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P06-T01|Phase 5 approval|Deliver overview, chart and manual analyzer|034|TODO|
|P06-T02|P06-T01|Deliver timeline, evaluation, management and deterministic AI page shell|035|TODO|

**Review gate** — Pass all assigned automated cases and applicable manual checks. Required documentation includes user guide, legends, page flows and screenshots using synthetic data.

## Phase 7 · AI Analyst

Explain verified evidence in Thai and English. Deny unapproved egress. Test hallucination, injection, provider outages and cost caps.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P07-T01|Phase 6 approval|Build typed evidence, prompts, mock and OpenAI-compatible adapters with validator|036|TODO|
|P07-T02|P07-T01|Connect explanations, report selection, chat and bilingual UI|037|TODO|

**Review gate** — Pass all assigned automated cases and applicable manual checks. Required documentation includes provider settings, prompt registry, claim schema and fallback guide.

## Phase 8 · Automation and notifications

Deliver reproducible reports on finalized market periods. Check destinations and allowlist. Watch overlapping triggers, latency and uncertain sends.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P08-T01|Phase 7 approval|Complete localized four-format rendering, storage, export and report CLI|038|TODO|
|P08-T02|P08-T01|Implement schedules, durable occurrences and scheduler CLI|039|TODO|
|P08-T03|P08-T02|Add Telegram commands, event rules, outbox delivery and reconciliation|040|TODO|

**Review gate** — Pass all assigned automated cases and applicable manual checks. Required documentation includes format examples, scheduler, alert preferences and recovery runbook.

## Phase 9 · Production readiness

Prove G1 end to end and rehearse recovery. Scan images and dependencies, restrict database and keys. Watch restore drift and blocked rights.

| Task | Depends on | Deliverable | TC / AC suffix | Status |
|---|---|---|---|---|
|P09-T01|Phase 8 approval|Package local and Compose modes, CLI parity, probes, restore and benchmarks|041–043|TODO|
|P09-T02|P09-T01|Finalize CI matrix and all regression and security gates|044|TODO|
|P09-T03|P09-T02|Run §25 acceptance, reconcile outputs and assemble G1 review evidence|045–047|TODO|

**Review gate** — Pass all assigned automated cases and applicable manual checks. Required documentation includes USER_GUIDE.md, operations, README commands, release and verification summary.

## Sequencing constraints

CLI commands ship with their services. TC-041 checks final parity. Enforce rights and role checks before exposing any source or write. Phase 3 provides deterministic comparison content, Phase 5 the job contracts, Phase 6 preview/export via a basic renderer, Phase 7 validated explanations, Phase 8 full rendering and distribution. Earlier gates use contract fixtures for later integrations and re-run after binding. CI starts with Phase 1. No live keys are required for automated tests.

V2–V5 require sequential [release gates and prerequisites](PRODUCT_ROADMAP.md). Assign new version-prefixed task IDs only after authorization. No implementation work is scheduled for them here.
