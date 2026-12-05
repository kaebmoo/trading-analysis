# Compatibility and change control

V1 proposal · pending independent review · [Documentation index](INDEX.md)

Rules for evolving the [V1 contracts](API_DESIGN.md) and historical readers across product releases.

| Version axis | Change rule |
|---|---|
| Product V1–V5 | Sequential owner gates. New product scope does not renumber HTTP or old tasks |
| HTTP and CLI | Keep /api/v1, field meanings, defaults, units and error behavior. Test old clients with additive optional fields. Enum additions can break consumers. Breaking changes require parallel version, migration guide, deprecation window and measured client transition |
| Methodology and detector | New formula, warm-up, tie, threshold semantics, timing, label or bug fix affecting outputs → new version, reference deltas, explicit review and separate replay. Parameter-only override → new config hash |
| Engine and inputs | Pin build, dependencies, calendar/profile, mapping, source and revision manifest independently. Carry correction lineage |
| Schema and snapshot | Alembic version for storage, explicit payload version for serialization. Keep original bytes/digest and old readers. Read-only adapters may project old data with missing fields labeled |
| Reports, models and tools | Version templates, prompts, validators, models, evidence paths and tool contracts separately. Keep validated historical artifacts |

For a breaking change inventory dependents, publish ADR and fixtures, migrate a restored copy, run old/new in parallel, compare golden histories and test rollback. Approve switch only after previous release regressions pass. No silent recomputation of past snapshots.
