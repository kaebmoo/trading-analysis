# Project charter

V1 proposal · pending independent review · [Documentation index](INDEX.md)

Defines the mandate, stakeholders and release boundaries for the [requirements](REQUIREMENTS.md) under [PLAN](../PLAN.md).

## Outcome

A researcher should be able to recover what the system concluded, from which evidence and rules, then assess what happened as later sessions arrive. V1 serves XAU/USD spot. Deliver historical ingestion, technical analysis, continuous comparison, walk-forward evaluation, CLI, REST, interactive charts, Thai/English interpretation, scheduled reports and Telegram alerts. Success is reproducibility, honest uncertainty and traceability. No profitability target or automatic trading.

## Authority and accountability

The owner sets rights, scope, risk tolerance and approval. The architect owns service and storage contracts. The data lead owns series semantics. The quant lead owns formulas and validation. Security/operations own controls, integration permissions and recovery. QA and a reviewer independent of the author verify evidence and findings. A person may hold multiple delivery roles. The reviewer and approval authority must remain independent of the author's self-check.

Phase 0 authorizes inspection and design documents only. Preserve PLAN and the existing continuation/review prompts. Defer project scaffolding and dependencies to Phase 1. G0 is a prerequisite. Phases 1–9 deliver V1 through separate review gates. The [roadmap](PRODUCT_ROADMAP.md) adds assets, macro/issuer data, intelligence and bounded agents later. No brokerage, execution, production hosting or third-party dissemination is authorized by planning.

## Success and constraints

Apply [acceptance cases](ACCEPTANCE_CRITERIA.md) and sign gates in [Progress](PROGRESS.md). Maintain private local CSV capability without service keys. Rights, calendar and historical availability materially constrain the actual-file exercise. Record a missing prerequisite explicitly. Changes to approved scope, formulas, contracts or release criteria require documented impact and owner approval.
