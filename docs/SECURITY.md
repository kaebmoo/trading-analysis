# Security controls and trust boundaries

V1 design · [Gate and review status](PROGRESS.md) · [Documentation index](INDEX.md)

V1 threat model for [API and other interfaces](API_DESIGN.md). Data usage restrictions also apply to derived outputs and backups.

| Boundary and threat | Mandatory control | Negative verification |
|---|---|---|
| Caller → service, cross-scope access | TLS off loopback, rotatable high-entropy keys with server-side digest and constant-time verification. Deny by default. Read own permitted instruments, research isolated jobs, operator live publication, admin imports/registry. Scope every lookup, comparison, cursor, export and job by principal. Local CLI uses OS permissions and same policies. | Other user's ID and cross-series pair reveal nothing. Revoke and retry |
| Browser → API | Explicit origins, no wildcard credentials, server-side key storage per session, CSRF protection for cookie flows, no shared private caches | Cross-origin write denied, a client without display rights cannot access licensed data |
| CSV → storage | Stream ≤10 MiB and 100,000 rows by default, field/precision/time limits, strict UTF-8, random temporary names in private directory. Reject symlinks, archives, path traversal and malformed schemas. Never execute uploaded content | Oversize rejected before analysis, adversarial filenames cannot escape |
| Inputs → SQL and files | Bound parameters, allowlisted sort keys and paths, separate migration role, read-only queries, immutable history permissions, sanitized filenames, HTML escaping and spreadsheet formula neutralization on untrusted text | SQL payload, HTML tag and formula payload remain inert |
| Provider and bot → app | TLS, fixed hosts, no arbitrary URLs or redirects, timeouts, schema checks, per-principal rate limits. Telegram private Chat ID allowlist and command permissions checked before processing | Forged destination or external URL fails closed |
| Evidence → LLM | Source permission, minimal typed evidence, separate untrusted strings, no executable tools, SQL, files, secrets or shell. Validate responses before display | Prompt injection, fabricated or misattributed values force fallback |
| Jobs → resources | Bounded queues, one expensive job per principal, configured grid/time/byte limits and cost quotas. Suggested 60 reads/min and 5 writes/min per principal | Reject oversized grid, throttle flood without stalling readiness |
| Storage → logs/backups | Secret manager or environment variables, encrypted volumes and backups, restricted access, retention by rights, apply the rights logging rules below | Canary tokens absent from errors, traces, snapshots, exports and logs |

The Phase 0 [ignore rules](../.gitignore) exclude raw data, local documents quoting source observations, environment files and SQLite databases from ordinary staging. Inspect staged content for private configurations and copies under other names. Phase 1 adds safe placeholders in the root `.env.example`. Never log auth headers, query keys, chat IDs, API/LLM secrets, Telegram token-bearing paths or raw prompts. Rotate compromised keys, quarantine suspect inputs, disable affected delivery and record incident scope and recovery. Scan secrets, dependencies, images and licenses in CI. No brokerage/order permissions in any release.

## Phase 1 rights enforcement and logging

P01-T01 reserves the ignored path `.private/audit/rights.jsonl`. Create private directories with owner-only access and a mode-0600 file. Resolve the configured path inside that root and reject symlinks. Check ignore coverage before enabling the project-local sink. The proposed path rule belongs to P0-SEC-002 in P01-T01.

Keep the local grants file `.private/rights/grants.json` and the audit log `.private/audit/rights.jsonl` at mode 0600. Create `.private`, `.private/rights` and `.private/audit` at mode 0700. If the audit writer finds group or other permissions on an audit directory or the log, its fixed second diagnostic line is `hint: make the audit directories owner-only (chmod 700) and the audit log owner-only (chmod 600), then retry`.

Under P1-D25 the registry commands manage metadata without a rights gate or rights audit record. Under P1-D26 `data show` authorizes operation `query` at `local_session` for terminal output and `local_file` for a pipe or redirect. It rechecks current rights immediately before writing the buffered CSV.

From P01-T02 use one policy function for import, preview, sync, storage, receipt reads, backups and disclosure. Inputs are actor, series, purpose, destination, current grant version and expiry. Missing, ambiguous, expired or revoked rights deny the operation. Validate before access and again before commit, display or transmission. Serialize grant updates with the final local publish check. Historical cutoffs never restore a revoked grant.

Apply the [owner's post-R5 decision](DECISIONS.md) at the service boundary. Check the actual effects and destination of the whole request. A caller-supplied “local” flag is insufficient.

| Request | Required action |
|---|---|
| Permission missing or invalid, or destination unknown | Refuse access. Attempt a durable DENY with the reason, including for a local read. With a working log, CLI exit 3 |
| Authorized owner read shown only in the private local session | Return results without an ALLOW event, even if the log is unavailable. Eligible examples include daily or on-read period queries, receipt lookup and an in-memory preview. No persistent cache, file output, public endpoint or onward transmission |
| Authorized write, export or disclosure to another service | Require durable ALLOW before protected work. Cover imports, sync, corrections, withdrawals, backups, reports saved to disk, redirected or piped output, API responses and LLM/Telegram delivery. Check the grant for the specific destination |

A grant that itself requires an access record still requires logging. If a request changes destination or gains a side effect, authorize and log the new operation before proceeding. A revoked grant blocks release even after an earlier ALLOW. Attempt DENY and discard unpublished work.

Append required events outside the market transaction. Allow only UTC time, generated correlation ID, actor alias, opaque series ID, operation, destination class, grant version, ALLOW/DENY and a stable reason code. Validate each field against local identifiers or enums. Exclude filenames, source values, credentials, chat IDs, URLs, free text and payloads. Serialize appends, flush durably and restrict rotation and retention per the audit policy. If a required append fails, block the operation, return AUDIT_UNAVAILABLE (CLI exit 4) and emit a sanitized diagnostic on stderr. This includes failure to record DENY. Keep access denied and never fall back to a public log. A durable record cannot be promised during an outage. ALLOW records permission only. The import receipt or delivery result records completion.

Use fake storage and disclosure sinks for future capabilities in TC-011. Re-run the same denied-use cases when binding each adapter. P05 introduces database audit storage with comparable failure isolation. Preserve earlier logs for the applicable retention period.

## Grounded language and reproducible reports

Python constructs a typed bundle from committed IDs, with market quality, timeframe results, evidence units, conflicting indicators, scenarios, prior comparisons and target outcomes. Version prompts for daily, weekly, monthly, annual, comparison and backtest interpretation. OpenAI-compatible and mock adapters return Pydantic-validated claim types, evidence paths and permitted relationships. Validate entity, unit, sign, comparison and cutoff as well as value. Render numerical/date tokens and named facts server-side from approved references. For enforceable V1 grounding use a localized catalog of claim templates selected and ordered by the model. Reject arbitrary numeric prose, unknown evidence and unsupported probabilities, including spelled-out numbers. Apply identical rules to chat.

Reports cover direction, recovery vs confirmed reversal, each timeframe, structure, retracement/extension, zones/confluence, momentum/volatility, agreement and contradictions, previous outcomes, three conditional paths, invalidation, limitations and conclusion. Missing evidence must be stated. Label model interpretation and deterministic calculations separately. On invalid output, outage, quota or missing key serve deterministic templates and record reason.

Store original validated output, evidence digest, renderer, prompt/model/schema versions and final bytes. Reproduce using stored content without calling the model again. UTF-8 Thai/English Markdown, JSON, HTML and long-form CSV (section, field, value, evidence ID). Include source, cutoff, analysis time, methodology, quality, calculations, conditions, limitations and snapshot ID in every format. Use sanitized instrument key, timeframe, date, analysis ID, language and format in filenames. PDF is optional.
