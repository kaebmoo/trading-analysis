# Progress and review handoff

G0 approved · Phase 1 exit recommendation APPROVED_WITH_CONDITIONS within C6 · R2-001 independently closed in R4 · owner resolved V1-G1-004 for synthetic imports · [Phase 1 exit approved by the owner under C6](#phase-1-exit-approved-under-c6--2026-12-08) · pre-P02 part of C7 met in the [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md) · Phase 2 not authorized, awaits the owner's separate scope decision · [R4 evidence](reviews/V1_GATE_1_RE_REVIEW_R4.md) · [Documentation index](INDEX.md)

Gate ledger for the [development plan](DEVELOPMENT_PLAN.md). Last author check 2026-12-07, Asia/Bangkok. [Agent team test of the R2-001 correction](#agent-team-test-of-the-r2-001-correction--2026-12-07) · [Follow-up R3 on R2-001](#follow-up-r3-and-second-correction-of-r2-001--2026-12-07) · [Re-review R2 and R2-001](#re-review-r2-and-correction-of-r2-001--2026-12-07) · [Audit remediation record](#phase-1-exit-audit-and-remediation-of-v1-g1-001-to-v1-g1-005--2026-12-07) · [Earlier P1-R1 remediation](#review-p1-r1-and-remediation--2026-12-07)

## G0 approved for Phase 0 only · 2026-12-05

The project owner replied **“อนุมัติ G0 ตาม R5 เฉพาะ Phase 0”** in this session (Asia/Bangkok). This confirms [D01–D15](DECISIONS.md) within their recorded limits, including the seven-table D05/D06 amendment. Weekly and monthly results carry their ordered daily inputs and are computed on read. D07–D13 remain deferred.

**Phase 1 authorization pending.** All 27 implementation tasks remain TODO. Only documentation and review may continue. P01-T01 requires a separate explicit owner instruction. C6 restricts development to synthetic data until written rights and the session calendar are approved. C7 requires corrections and independent review at the respective pre-P02, pre-P03 and pre-P04 gates. PLAN §25 actual-file acceptance remains on hold.

[Claude’s R5](reviews/V1_PHASE_0_REVIEW_REPORT_R5.md) returned **APPROVED WITH CONDITIONS**. C1–C5 are met at design level. P0-DATA-002 became VERIFIED. Of 31 findings, 7 are verified and 24 remain open (0 critical, 0 high, 13 medium, 9 low, 2 informational). The owner decision retains the [register's deadlines](REVIEW_REPORT.md). The [risk owners](RISK_REGISTER.md) remain accountable at those checkpoints.

The owner separately amended rights logging after R5. R6 verified the amendment and closed N11/N12. See the post-R6 entry below. Earlier records below describe the gate and files at each review.

## Phase 0 deliverables and R1–R2

| Task | Status | Author evidence |
|---|---|---|
| P00-T01 | DONE | Local inspection in `DATA_QUALITY_REPORT.md`, source review, repository and environment inventory |
| P00-T02 | DONE | [Architecture](ARCHITECTURE.md), methodology, controls and nine Mermaid diagrams |
| P00-T03 | DONE | [Traceability](REQUIREMENTS_TRACEABILITY.md), case/phase checks and [report](PHASE_0_SUMMARY.md) |

The author submitted the package as READY_FOR_INDEPENDENT_REVIEW. On 2026-12-05 Claude, the independent reviewer, returned **APPROVED WITH CONDITIONS**. The review recorded 0 critical, 0 high, 17 medium, 9 low and 3 informational findings. The author reproduced the original 34-document digest before editing the handoff. See the [review register](REVIEW_REPORT.md) for the evidence revision, deadlines and conditions C1–C7.

On 2026-12-05 the owner authorized adding `.gitignore` and testing the change with a dry run. Claude independently verified P0-SEC-001 in [R2](reviews/V1_PHASE_0_REVIEW_REPORT_R2.md). **C1 met · P0-SEC-001 VERIFIED.** R2 retained the verdict **APPROVED WITH CONDITIONS**.

| Severity | R2 total | Open at R2 | Verified at R2 |
|---|---:|---:|---:|
| Critical | 0 | 0 | 0 |
| High | 0 | 0 | 0 |
| Medium | 17 | 16 | 1 |
| Low | 11 | 11 | 0 |
| Informational | 3 | 2 | 1 |

R2 §2 pins the 38-file input set before publication of R2 and the updated register. The author confirmed the recorded SHA-256 values of the ignore rules and both private reports. The Git index is empty on `master` with zero commits. G0 was unsigned at R2. All 27 implementation tasks remain TODO. The G1 actual-file exercise is held on D02–D04.

## Review protocol

Use [G0 checklist](ACCEPTANCE_CRITERIA.md) and [reviewer.md](../reviewer.md). The independent reviewer writes docs/REVIEW_REPORT.md with finding ID, severity, file/line, description, evidence, expected behavior, correction, test, owner and resolution.

| Severity | Interpretation and disposition |
|---|---|
| CRITICAL | Unsafe disclosure, severe data loss or invalid core research. Stop affected work and resolve before approval |
| HIGH | Material incorrect results, leakage, authorization or unmet mandatory gate. Resolve before approval |
| MEDIUM | Bounded defect. Resolve or document owner, deadline and accepted residual risk |
| LOW | Minor defect. Track with owner |
| INFORMATIONAL | Observation or optional improvement |

Reviewer verdict is APPROVED, APPROVED WITH CONDITIONS or REJECTED. Neither a conditional verdict nor author task completion grants permission. Record reviewer, date, evidence revision, findings, retest and separate owner authorization with exact next-phase scope here. Do not create a verdict on the reviewer's behalf.

## Owner record after R2 · 2026-12-05

The owner selected single-user operation on a personal machine with SQLite and occasional CSV uploads. The owner approved the scoped D01–D06, D14 and D15 decisions and deferred D07–D13 to the specified milestones. The [decision log](DECISIONS.md) records the limits and dates. The owner authorized archiving the original brief and preparing a redacted R1 for independent confirmation.

## Independent re-review R3 · 2026-12-05

Claude marked P0-ARCH-001, P0-REQ-002, P0-REQ-003 and P0-REQ-005 **VERIFIED** and rechecked TC-002. **C1 and C2 met.** The verdict is **APPROVED WITH CONDITIONS**. At R3, 6 of 31 findings were verified. Open counts were 0 critical, 0 high, 14 medium, 9 low and 2 informational. G0 was unsigned at R3. See [R3 §7–11](reviews/V1_PHASE_0_REVIEW_REPORT_R3.md) and the [finding register](REVIEW_REPORT.md).

### Author checks on the package received after R3

- Reconstructed the 41-file R3 input by reversing the R3 register edits in memory and excluding R3 itself. SHA-256 of the per-file hash listing in path order matched R3 §2. The R3 report digest is `fd3df95cb5cdfdda67c9c8afbda0f7f6f7895dd62bb8fc4a42eec879034f6385`.
- Matched the C2 selections to the owner's session responses and compared the archived brief to the original attachment byte for byte. Rendered all nine diagrams offline to SVG with Mermaid 11.12.0.
- Compared the redacted R1 to the original. Only the seven declared lines differ. Both appendices match. A scan for exact numeric tokens matched one synthetic A4 constant. Its context and the original fixture support keeping it. The probability quoted in R3 lacks a stated sampling model.
- The 42 eligible files after R3 contained 239 working local links. All 47 requirement/test/criterion mappings and 30 task IDs reconciled. The three private paths were ignored and the Git index was empty.

## Independent re-review R4 · 2026-12-05

Claude retained **APPROVED WITH CONDITIONS**. At R4, 25 findings were OPEN and 6 VERIFIED. C1/C2 were met on the eight-table baseline. R4 confirmed the timing of deferred decisions and attached N5–N7 to existing findings. [R4](reviews/V1_PHASE_0_REVIEW_REPORT_R4.md) has SHA-256 `f9d6589f5518d8a959f4f9b7526bd013a5813daca4fe0352b625ae645c939e21`.

Before editing, the author reproduced the 42-file R4 input digest using the pre-R4 register hash. The subsequent tree had 43 eligible files. A read-only check confirmed 8,040 distinct prices with two textual forms each. On the R4 §5 model the combined collision estimates reproduce to the reported precision. The individual shares span approximately 0.10%–11.79%, so the stated 5–6% range per constant needs correction. For each constant x and half-width w in integer cents, count unique prices in [x−w,x+w] and divide by 2w+1. The combined estimate assumes independent uniform draws. The fixture provenance is the reason for retaining it.

## Owner amendment and author submission after R4 · 2026-12-05

The owner selected weekly/monthly computation on read and explicitly approved **seven physical application tables** and ordered daily revision references in the result. [D05/D06](DECISIONS.md) supersede the earlier allocation. This is a change to the scope verified in R3. At submission the seven-table design and C3–C5 awaited independent review. G0 was unsigned.

| Scope | Author submission | Next check |
|---|---|---|
| C2 amendment and C3 | [Seven tables, 88 columns, glossary and read rules](DATA_DICTIONARY.md) | Reviewer checks D05/D06, all keys and knowledge-time semantics. At P01 exit compare actual schema by TC-006a |
| C4, N5 | [Date-only evidence and replay rules](DATA_SOURCES.md) | Recalculate stale export, later witness, grace boundary and fresh same-price confirmation |
| C5, N1/N6/N7 | [24 child tasks](DEVELOPMENT_PLAN.md), [36 test/criterion pairs](ACCEPTANCE_CRITERIA.md), [matrix](REQUIREMENTS_TRACEABILITY.md) and [denial log](SECURITY.md) | Check each PLAN §§7–8 variant, computed period withdrawal and early TC-011 enforcement |
| C6 | D02 hold and synthetic-only fixtures | Owner/data lead verify actual rights, source and calendar exceptions before admission |
| C7 | Methodology findings retain their scheduled gates | Quant lead and independent reviewer before P02–04. N2 applies at D12, N3 before P02 and N4 at V4/V5 planning |

### Design revision submitted to R5

SHA-256 `83e79121b9de7bad9c6b9b9303f049641890076aa68bec0ad7bb25f9e3038da6` covers the ten design/index files edited after R4. Progress and the review register remain outside this digest so reviewer status updates leave the design identifier intact. The following command identifies a revision in zsh or bash at the repository root. On the later working tree it yields the post-R5 digest below.

```sh
shasum -a 256 docs/{ACCEPTANCE_CRITERIA,ARCHITECTURE,DATA_DICTIONARY,DATA_SOURCES,DECISIONS,DEPLOYMENT,DEVELOPMENT_PLAN,INDEX,REQUIREMENTS_TRACEABILITY,SECURITY}.md | shasum -a 256
```

### Author verification and limits

`git add -A --dry-run` listed 43 paths and excluded the three restricted files. `git ls-files --stage` was empty. Checked 277 relative links within the eligible set. The original four files and all historical review reports retained their recorded hashes. No application code, migrations or commits were produced.

Read-only checks parsed the dictionary, test and task tables. Every child test resolves to a criterion and a task. Recomputed the eight-row receipt, four period variants and three timezone conversions independently. All nine diagrams rendered to SVG offline. These checks establish specification consistency. Migration reflection, privacy probes, importer, audit failure, concurrency and recovery tests are implementation obligations. P0-SEC-002 remains due at P01-T01, including the proposed private audit directory.

## Post-R5 handoff · 2026-12-05

R5 §5 acknowledged the correction to the individual shares in R4. R5 verified the design fixtures, including 14 finality cases. The reviewer could not repeat the attachment comparison or diagram rendering. The author evidence for these checks is recorded above.

| Item | Responsibility and next check |
|---|---|
| D02 logging amendment | Security lead and independent reviewer to check [TC-011a–c](ACCEPTANCE_CRITERIA.md) against the revised [policy](SECURITY.md) at P01-T02.1 and on adapter integration. Successful private reads leave no rights-log trail. No new table |
| N11/N12 | Author clarified stored partials and preview, specified 13 daily projection fields in TC-008e and CLI exit 4 in TC-011c. Data lead to verify at P01-T02.5–.8 and CLI integration |
| N9 | Data lead at P01-T01.5–.7 and T02.2 to define identity hash inputs, permitted states including correction evidence, and receipt/generation behavior on file rejection. Reflect constraints at each migration |
| N10 | Owner and data lead at D03 admission to decide whether routine calendar extensions can fork a series, require re-import and split knowledge history |
| N8 | Data lead and reviewer before P03 to specify typed references for computed bars, series-before-stream lock order and lineage keys in the snapshot schema |

The logging amendment and N11/N12 edits followed R5. They were submitted for independent checking in R6. No reviewer finding was closed by the author. The private log path still needs ignore coverage and access controls under P0-SEC-002 before use. Follow [agent instructions](../AGENTS.md) on continuation.

### Evidence revisions

The R5 report has SHA-256 `3b7703ab041d1e932a2cf9711753ce66b38dc75cd19d31df5b7613ea8b0161d9`. Before editing, the ten-file digest matched R5 §2. The 43-path input digest also matched when substituting the reviewer's pre-update register hash. The earlier register bytes were not independently recovered.

At R6 submission the ten-file command above yielded `9d9a0e4cb03c18fb10df32499567510c7899fa65251c5e863bc1f9ccfd362e6b`. The records below allow comparison of the two uncommitted document sets.

<details>
<summary>R5 input hashes for paths changed during this handoff</summary>

For Progress and the review register use the two input hashes in R5 §2. For other changed paths use the following SHA-256 values. For unchanged paths use the file bytes. Exclude the R5 report itself from the original 43-path listing.

```text
a9f87f389cab50347c2bd31f57cedd082514a5b5c340e7ccb070b64c26c23b85  AGENTS.md
b4ddc69d059d9e7c958a1190e9f623a07ba20d97282c7a5a603ddf0c3d031fec  README.md
9695d1e01eb486b4ddd6f0dab054a213f39aff6ef8ae1fccc517f1802ab13641  docs/ACCEPTANCE_CRITERIA.md
c632b29ff0be7dae9e2c5f6579c542db59a7341c1ddc14bc5fe4a07d0e4e1577  docs/DATA_DICTIONARY.md
780bc02a17e693118bef260c5bbf3d88c5689dafa3048be09515ca387662f990  docs/DATA_SOURCES.md
74ca26175cf1dda5cbce884230959373dd881d18e4033ff7c028f30573018b72  docs/DECISIONS.md
9509b519eaf6dee43ff6ee930f64eca25483f03597fa12b991cd5d08d6f86d6b  docs/DEVELOPMENT_PLAN.md
804180e2f22f600b0e7a4742c174b7d7682583da2029511261cee8ff7762dd96  docs/INDEX.md
ccb8fce25b428218f3b46b08cb7f4fce7256b5f7a5cfe7a3e20241ebc3c1da2f  docs/PRODUCT_ROADMAP.md
fd3a07118021c5341aa05d5b9734d5cc336deb9cb25c05f64facd3bc56c77f46  docs/REQUIREMENTS_TRACEABILITY.md
f78436b3172b093f83157fe2a37623bfaa41ddca5690c36e4628c449ee9aa1d6  docs/RISK_REGISTER.md
caf06da9c5ca53699150dd301b9520b8def02589e0e6614bd95cff668b633abe  docs/SECURITY.md
```

</details>

### Author checks after G0

- `git status -sb --ignored`, `git check-ignore`, `git add -A --dry-run` and `git ls-files --stage` confirmed 44 eligible paths, the three restricted originals excluded and an empty index. Branch `master` has no commits. The handoff changed 14 Markdown files. The only AGENTS change was the gate banner. No staging, commit, push or configuration change.
- Read-only checks reconciled 306 relative links, 47 parent mappings, 30 tasks, 24 Phase 1 child tasks, 36 child test pairs, seven tables and 88 columns. Compared the 13 TC-008e names to PLAN §7 and checked the five TC-011 case groups. TC-003 now distinguishes the original unsigned submission from checks after an owner decision.
- Recomputed the eight-row receipt, four aggregate cases and three timezone conversions. Matched the archived brief to the attachment and verified hashes of the original inputs and review reports. The price-token scan found only the previously documented synthetic R1 fixture match.
- No application tests, migrations, real-data analysis or service calls ran for this handoff. These edits were submitted to R6.

### Status headers after R6 · 2026-12-05

[R6](reviews/V1_PHASE_0_REVIEW_REPORT_R6.md) retained APPROVED WITH CONDITIONS. Following the reviewer's remark, only line 3 of ARCHITECTURE.md and DEPLOYMENT.md changed to link here. The ten-file command above now yields `cf23d49976147ed9cd5fc15c7aa6d87c26231f7a46c6659d58ea97dcc9205604`. For either R5 or R6 input, use these original hashes alongside the relevant review records.

```text
64cda6614636d3a8bb515c55fe852684a852703ff633d6de419a78015e96e15b  docs/ARCHITECTURE.md
049416e89ef8682ccc47c0298446489e476ed03b1f4a69b2a11239eb72b7cfc7  docs/DEPLOYMENT.md
```

Restoring the previous headers in memory reproduced both hashes. Local links resolved and `git ls-files --stage` was empty. No commit or implementation. Phase 1 still requires separate owner authorization.

## Phase 1 owner authorization · given 2026-12-05, recorded 2026-12-06 (Asia/Bangkok)

```text
Owner authorization and limits
I am the project owner. I explicitly authorize Version 1.0 Phase 1: milestones P01-T01 to P01-T04 and their 24 child tasks in docs/DEVELOPMENT_PLAN.md. Record this authorization verbatim, with the date, in docs/PROGRESS.md before starting P01-T01.

Limits of this authorization:
- Condition C6 applies. Use synthetic fixtures only. Do not import, parse, analyze or copy values from data/raw or docs/DATA_QUALITY_REPORT.md. The PLAN §25 actual-file exercise is out of scope.
- New files under docs/ are not ignored by Git. Keep them free of source values.
- You may create a project-local virtual environment and install the pinned dependencies the approved plan requires. If Python 3.12 is not installed, tell me how you propose to install it before doing so.
- For PostgreSQL tests use only a disposable local instance created for this project. Never connect to, migrate or modify any existing database server. If no disposable instance is available, record the PostgreSQL half of TC-006 as BLOCKED with the evidence needed. Do not mark it passed.
- CI checks that need a remote runner cannot run without a push. Run the same commands locally, record the remote run as NOT VERIFIED, and do not push.
- No credentialed or live provider calls. Record P01-T04.5 as on hold under D13.

Baseline commit
Before writing any code, commit the current Phase 0 documentation as the baseline. Stage files by explicit path only. Never use `git add -A`, `git add .` or `-f`. Confirm with `git status --ignored` that the three restricted paths stay untracked. Do not push. After that, make no further commits without asking me.
```

### Baseline and Git record

On 2026-12-05 at 23:41:19 +0700, `master` received `a2607645474141ebe7659c1443cc42c130eaa4be` (“Add Phase 0 documentation baseline”). The baseline handoff records 45 paths staged by explicit path (44 Markdown files and `.gitignore`) and a `git status --ignored` check showing all three restricted paths ignored and untracked. The implementation branch `ai/delegate-20261205-2346` was created from that commit.

The local reflog for `origin/master` (github.com/kaebmoo/trading-analysis) records an update by push to the same commit on 2026-12-05 at 23:42:17 +0700. The Phase 1 implementation session did not make that push and has pushed nothing. The handoff also records that an uncommitted “Local baseline authorization” note appeared in this file around that time and the same outside process reverted it before commit. On 2026-12-06 the owner said a concurrent Codex session probably performed both actions. The actor is unconfirmed. **Open record item for the owner:** authorization for that push is unrecorded.

### Subsequent owner decisions (Asia/Bangkok)

- **Commits, 2026-12-05.** The owner selected “Commit ต่อ slice + เพดาน 45”. The planner may commit locally on `ai/delegate-20261205-2346` after a slice passes independent review, staging explicit paths only. The prohibition on broad or forced staging and pushing continues.
- **Implementer access, 2026-12-05.** The owner selected “อนุญาต ไฟล์อยู่ที่เดิม”. The Codex implementer may read the repository with the three restricted paths left in place. The do-not-read instruction relies on the implementer observing it and has no enforced access barrier.
- **Runtime, 2026-12-05 to 2026-12-06.** The development-machine inventory supplied to the owner lists 3.9.6, 3.10.11, 3.11.14, 3.13.9 and 3.14.3. Python 3.12 is absent. The owner replied “ควรใช้ที่มีอยู่ แต่จะใช้ version ไหนดี” and then “เห็นด้วยกับ Python 3.13.9 และ cluster PostgreSQL ใช้แล้วทิ้งบนพอร์ต 54329 (ถ้าไม่ทำให้เปลืองเนื้อที่บน disk)”. The [D15 amendment](DECISIONS.md) pins Homebrew CPython 3.13.9 locally, Ruff target `py312`, mypy `python_version = "3.12"` and `requires-python = ">=3.12,<3.14"`. The Python 3.12 trial runs only in remote CI. Its job passed at `b7b63b6` and `598d1ea` (corrected 2026-12-07).
- **PostgreSQL, 2026-12-06.** The owner reported that PostgreSQL was running on local port 5432. The planner identified it by read-only process and socket inspection, without connecting, as the machine's existing PostgreSQL 16.4 service with other databases in use. Never contact it. Subject to the disk-space condition above, tests may use the installed 16.4 binaries to create a project-only disposable cluster outside the repository, listening only on `127.0.0.1:54329`. Delete the cluster at the end of the work. Supply it through `TRADING_ANALYSIS_TEST_POSTGRES_URL`. When absent, skip the PostgreSQL cases with reason `BLOCKED: no disposable PostgreSQL instance` and record the PostgreSQL half of TC-006 as BLOCKED pending a run on that cluster.

P01-T01 starts after this record. C6 and C7 remain in force. Only the P01-T01 parent opens in this documentation slice. All 24 children remain TODO. The [baseline assessment](PHASE_1_BASELINE.md) precedes implementation. The next step is independent review of this slice. Phase 2 requires separate owner authorization after independent review of Phase 1.

**Slice 01 author checks, 2026-12-06.** The four acceptance `grep -c` commands each returned 1 (exit 0). The stale-gate grep returned no matches (exit 1, expected). File existence, index entry, baseline diff and whitespace checks exited 0. A read-only Python check (exit 0) verified the verbatim block, 164 relative links, permitted edit locations, 4 parent states, 24 TODO children and their 36 TC/AC pairs. `git status --porcelain --untracked-files=all` and `git diff --cached --exit-code` exited 0 with only the eight permitted worktree paths changed and nothing staged. Application, database and CI tests are outside this documentation slice. Independent review and the owner's push-authorization record item remain open.

## Phase 1 gate submission · 2026-12-06

**Phase 1 status: READY_FOR_INDEPENDENT_REVIEW**, submitted 2026-12-06 with the standing limits below. All 23 unconditional child tasks are DONE with reviewer-observed evidence on both engines. The one conditional task, P01-T04.5, is BLOCKED under D13 by the owner's instruction. The review gate allows this recorded conditional provider hold. The status is not an approval. The independent reviewer may return the submission. Only the owner can approve the gate, and Phase 2 needs separate explicit owner authorization after the review.

- **Task ledger.** P01-T04 is `DONE (P01-T04.5 BLOCKED under D13)`. The project owner owns the hold. Reopening D13 requires an explicit owner decision supported by dated primary evidence and written rights. [Development plan](DEVELOPMENT_PLAN.md#phase-1-implementation-checklist) · [D13 admission record](DATA_SOURCES.md#d13-admission-record--2026-12-06)
- **Git state.** Branch `ai/delegate-20261205-2346` had a clean worktree at `3abd749` before this documentation slice. The owner pushed through `b7b63b6`. The subsequent submission `598d1ea` is on `origin/master` (corrected 2026-12-07, see the P1-R1 record below).
- **Commands and results.** The reviewer ran the checks at `3abd749`. See [reviewer evidence Z](#reviewer-evidence-z-final-phase-1-code-state-observed-by-the-reviewer-on-2026-12-06-macos-arm64-cpython-3139-commit-3abd749), the [verification report](PHASE_1_VERIFICATION_REPORT.md) and the [Phase 1 summary](PHASE_1_SUMMARY.md).
- **Gate.** Independent review pending. Approver evidence for this gate is absent. Phase 2 and later work remain unstarted and unauthorized.
- **Earliest permitted action.** Independent review under [reviewer.md](../reviewer.md). The implementer waits for its findings, then resolves all CRITICAL and HIGH findings and reruns verification. Phase 2 requires separate explicit owner authorization after the review.

### Standing limits

1. **Remote CI (corrected 2026-12-07).** At `b7b63b6` the Python 3.12 job passed and 3.13.9 failed at interpreter setup (evidence Y). At `598d1ea` on `origin/master`, both jobs passed with the P1-D23 runner pin. The reviewer read the job and step conclusions only. [P1-R1 evidence](PROGRESS.md#p1-r1-remote-ci-evidence)
2. **Python 3.12 locally.** NOT VERIFIED. It is absent on the development machine. Local evidence is CPython 3.13.9 only.
3. **Provider admission.** P01-T04.5 and TC-010e are BLOCKED under D13. Phase 1 made no credentialed or live provider call. The reviewer verified the bounded transport only against an in-process scripted transport. TLS behaviour and wire logging are unverified until a provider is admitted.
4. **C6.** Synthetic fixtures only. The PLAN §25 / G1 actual-file exercise is out of scope and remains undone. Phase 1 imported, parsed or copied no restricted file. P0-DATA-003 stays OPEN.
5. **PostgreSQL.** The reviewer used a disposable local PostgreSQL 16.4 cluster created for this project. Evidence Y gives detailed PostgreSQL results for Python 3.12 at `b7b63b6`. At `598d1ea`, both CI jobs passed the PostgreSQL-enabled workflow. Per-job counts were not verified (corrected 2026-12-07).
6. **Permissions.** Permission tests assume a non-root runner.
7. **Registry setup (corrected 2026-12-07).** The original console check used the service API to create the rows required by `data import` and `data sync`. P01-RW2 now exposes profile, instrument and series registration through the CLI. [First import](../README.md#first-import)
8. **Sync adapter.** `data sync` works only with an adapter injected by a Python caller. The console script has none and returns `PROVIDER_NOT_CONFIGURED`.

## Phase 1 evidence log

Add one dated entry per completed child task with its ID, commands, exit codes, counts, skips and limits. The slice entries below describe the evidence available on their dates. For the subsequent push and remote results, see the [P1-R1 remote CI evidence](#p1-r1-remote-ci-evidence).

- **2026-12-06 · P01-T01.2 · DONE (implementer).** Using the throwaway arm64 CPython 3.13.9 bootstrap environment, `PYTHONPATH=src python -m pytest -q -p no:cacheprovider -k tc_004b` exited 0 with 47 passed, 4 deselected and 0 skipped. The tests cover 31 ignored paths, 15 eligible paths and one Git index check for the restricted paths. Separate `git check-ignore -q -- <path>` probes exited 0 for `data/raw` and both restricted document paths, and 1 for `data/samples/synthetic.csv` and `src/trading_analysis/data/__init__.py`, as expected. P0-SEC-002 is RESOLVED pending independent verification.
- **2026-12-06 · P01-T01.1 · IN_PROGRESS.** The same bootstrap environment supplied CPython 3.13.9, Hatchling 1.33.0, pytest 9.2.0, Ruff 0.17.6 and mypy 2.4.1. `PYTHONPATH=src python -m pytest -q -p no:cacheprovider -k tc_004a` exited 0 with 4 passed, 47 deselected and 0 skipped. The same command without `-k tc_004a` exited 0 with 51 passed and 0 skipped. `ruff check --no-cache .` exited 0. The initial `ruff format --check --no-cache .` exited 1 on an existing Markdown example in PLAN. After excluding Markdown from Ruff discovery, the command exited 0 on all 5 Python files. `PYTHONPATH=src mypy --cache-dir=/dev/null` exited 0 on 5 files. Read-only Python checks of both synthetic fixtures and Hatchling's wheel file selection (package initializer and empty typing marker) exited 0. `make -n check install` exited 0 on a dry run. `git status --porcelain --untracked-files=all` showed only the 16 authorized paths. It, `git diff --check` and `git diff --cached --exit-code` exited 0 with nothing staged. The independent reviewer still needs to generate the lock, compare two clean frozen installs and run the acceptance commands in the project environment, including `make check`. P0-REQ-004 remains OPEN. The remote Python 3.12 trial is NOT VERIFIED.

- **2026-12-06 · P01-T01.1 · DONE.** Reviewer-observed evidence from macOS arm64, CPython 3.13.9, commit `819cf68`. The implementer recorded the following reviewer results verbatim.

  - `uv lock` exit 0, 14 packages resolved. `uv sync --frozen` exit 0, 13 packages installed.
  - `make check` exit 0: Ruff check passed, 5 files formatted, mypy strict clean on 5 files, pytest 51 passed, 0 skipped.
  - `.venv/bin/python -m pytest -q -k tc_004a` exit 0, 4 passed. `-k tc_004b` exit 0, 47 passed.
  - Two clean `uv sync --frozen` installs into fresh directories produced identical `uv pip freeze` output: 12 distributions plus the editable project, direct versions pytest 9.2.0, Ruff 0.17.6, mypy 2.4.1. Zero runtime dependencies at that commit. TA-Lib absent.
  - NOT VERIFIED: the clean install on the target CI runner and the Python 3.12 leg, because nothing is pushed.

- **2026-12-06 · P01-T01.3 · DONE (implementer).** Local checks used the existing `.venv` on CPython 3.13.9. Initial checks caught a token-pattern match in the literal audit path and a mypy return-type issue. Both were corrected before the final runs below.

  - `make check` exited 0. Ruff lint passed, nine files were already formatted, strict mypy passed on nine files, and pytest reported 82 passed and 0 skipped.
  - `.venv/bin/python -m pytest -q -k "tc_004c"` exited 0 with 31 passed, 51 deselected and 0 skipped.
  - `.venv/bin/python -m pytest -q -k "tc_004a or tc_004b"` exited 0 with 51 passed, 31 deselected and 0 skipped.
  - `git status --porcelain --untracked-files=all` exited 0 with only the nine authorized paths changed. `git diff 819cf68122c84da78fb1dfb1b75b2efc8c664e18 -- tests/unit/test_environment.py tests/unit/test_privacy_rules.py .gitignore` exited 0 with no output. `git check-ignore -q .env.example` exited 1 as expected for an eligible file. `git diff --check` and `git diff --cached --exit-code` exited 0 with no whitespace problems or staged changes.
  - Worktree base `819cf68` on `ai/delegate-20261205-2346`. Lock regeneration and a frozen install for the new pins are pending with the independent reviewer. The target CI runner and Python 3.12 remain NOT VERIFIED. P0-REQ-004 is RESOLVED pending independent verification. Phase 1 remains within the recorded 2026-12-05 owner authorization and C6/C7 limits. The next action is independent review of this slice. Phase 2 still requires separate owner approval.

- **2026-12-06 · P01-T01.4 · IN_PROGRESS (implementer, round 1).** TC-004d local evidence on CPython 3.13.9 with detect-secrets 1.5.0 and pip-audit 2.10.1 already installed.

  - `.venv/bin/python -m pytest -q` and `make check` each exited 0 with 87 passed and 0 skipped. Ruff lint passed and checked formatting on 10 files. Strict mypy checked 10 files with no issues. `make secret-scan` exited 0 on the clean tracked files. An initial `make lint typecheck` exited 2 because Ruff requires `RUFF_NO_CACHE=true` rather than `1`.
  - `.venv/bin/python -m pytest -q -k "tc_004d"` exited 0 with 4 passed and 83 deselected. The `-k "tc_004c"` run exited 0 with 32 passed and 55 deselected. Neither selection had skips.
  - `bash -n scripts/ci_negative_control.sh` and `make negative-control` exited 0. The final control passed Ruff and mypy before pytest reported 1 injected failure and 87 passes. The clean run then passed all 87 tests. Both phase messages printed and Git status showed no leftover test. A separate existing-file probe exited 1 and preserved the file. With a synthetic AWS-style value temporarily appended to the tracked Makefile, `make secret-scan` exited 2 and reported an AWS Access Key finding. The probe restored the file.
  - `git ls-files -z` piped to `detect-secrets scan --no-verify` with `uv.lock` excluded exited 0. The baseline contains one Secret Keyword finding for the synthetic provider-key value in `tests/unit/test_settings.py`. This run reported no high-entropy document digests. `make -n ci` exited 0 and showed the audit after the offline checks.
  - Worktree base `e81cfc0` on `ai/delegate-20261205-2346`. Git status showed only the 10 allowed paths and nothing staged. The independent reviewer runs `uv lock`, `uv sync --frozen`, `make audit` with network access and `make negative-control`. Remote CI is NOT VERIFIED because no push was authorized. The Python 3.12 leg is NOT VERIFIED. Keep P01-T01.4 IN_PROGRESS until the migration check joins the workflow with P01-T01.5 and the reviewer runs the dependency scan and negative control. Phase 2 still requires separate owner authorization after independent Phase 1 review.

- **2026-12-06 · P01-T01.5 · IN_PROGRESS (implementer, slice 05 round 1).** With the PostgreSQL URL unset, `make check`, `.venv/bin/python -m pytest -q` and `pytest -q -k "tc_004 or tc_006"` each exited 0 with 91 passed and 1 skipped. `pytest -q -k tc_006a` exited 0 with 4 passed, 1 skipped and 87 deselected. All skips were `BLOCKED: no disposable PostgreSQL instance`.
  - With the supplied `TRADING_ANALYSIS_TEST_POSTGRES_URL`, `.venv/bin/python -m pytest -q -rs` exited 1 with 91 passed and 1 setup error. The sandbox denied the loopback connection to port 54329 before schema creation. Live PostgreSQL reflection and cleanup are BLOCKED pending the independent reviewer's run.
  - Offline PostgreSQL DDL compilation, the SQLite foreign-key PRAGMA readback and explicit mypy checking of both Alembic Python files exited 0. The migration import grep exited 1 with no matches. The standalone type tests passed locally (4 passed, exit 0) and were omitted from the submitted diff under the slice size fallback.
  - Worktree base `a99609d` on `ai/delegate-20261205-2346`. `git status --porcelain --untracked-files=all` and `git diff --check` exited 0 with only allowed paths changed and nothing staged. The reviewer regenerates `uv.lock` and runs the disposable PostgreSQL acceptance check. TC-006b follows in slice 06.

- **2026-12-06 · P01-T01.4 · DONE.** Reviewer-observed evidence from macOS arm64, CPython 3.13.9, commit `a99609d`, recorded verbatim below.

  - `uv lock` exit 0, 48 packages. `make audit` with network exit 0: pip-audit 2.10.1 reported no known vulnerabilities; the editable project was skipped.
  - `make negative-control` exit 0: with the injected test `make check` failed (1 failed, 87 passed), after removal `make check` passed (87 passed) including the secret scan; no leftover file.
  - A reviewer-planted AWS example key in a temporary tracked file made `make secret-scan` exit 2 with an AWS Access Key finding; the file was removed.
  - `make check` exit 0: Ruff clean, mypy strict clean, 87 passed, 0 skipped, secret scan clean. `pytest -k tc_004d` 4 passed.
  - Operational notes: the secret scan covers tracked files, so a new file is scanned once it is staged or committed; detect-secrets refuses to run while `.secrets.baseline` has unstaged changes.
  - NOT VERIFIED: the remote CI run, its PostgreSQL service container and the Python 3.12 leg, because nothing is pushed.

  The implementer's `.venv/bin/python -m pytest -q -k "tc_004d"` run exited 0 with 5 passed, 315 deselected and 0 skipped, including the new migration target and CI dependency assertions. `make -n ci` exited 0 and printed the offline checks followed by the TC-006 selection and dependency audit.

- **2026-12-06 · P01-T01.5 · Slice 05 reviewer evidence.** Reviewer-observed evidence from commit `e913298`, recorded verbatim below.

  - `uv lock` exit 0, 55 packages. `uv sync --frozen --extra postgres` exit 0.
  - `make check` with the PostgreSQL variable unset exit 0: 91 passed, 1 skipped with reason `BLOCKED: no disposable PostgreSQL instance`.
  - With `TRADING_ANALYSIS_TEST_POSTGRES_URL` pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: `pytest -q -rs` exit 0, 92 passed, 0 skipped. TC-006a reflection passed on both engines: exactly 3 application tables, zero differences from the hand-transcribed C3 copy, zero `aggregate_inputs` tables.
  - After the run the cluster contained 0 schemas named `ta_test_%` and 0 user tables.
  - The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T01.5 · IN_PROGRESS (implementer, slice 06 round 1).** TC-006b checks used the existing `.venv` on CPython 3.13.9.

  - With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `.venv/bin/python -m pytest -q` and `make check` each exited 0 with 254 passed and 66 skipped. Ruff lint and format, strict mypy on 24 source files including `alembic`, and the tracked-file secret scan passed. A direct offline scan of the three new test files reported zero findings (exit 0).
  - `make migration-check` exited 0 with 166 passed, 66 skipped and 88 deselected. `.venv/bin/python -m pytest -q -k "tc_006b"` exited 0 with 162 passed, 65 skipped and 93 deselected. The SQLite-only integration selection `.venv/bin/python -m pytest -q tests/integration -k "tc_006b and sqlite"` exited 0 with 65 passed, 70 deselected and 0 skipped. `.venv/bin/python -m pytest -q tests/unit/test_database_types.py` exited 0 with 97 passed and 0 skipped. Every offline skip was `BLOCKED: no disposable PostgreSQL instance`.
  - With the supplied PostgreSQL URL, `.venv/bin/python -m pytest -q -rs -x --tb=short` exited 1 with 3 passed and 1 setup error. The sandbox denied the connection to `127.0.0.1:54329` with `Operation not permitted` before schema creation. Live TC-006b and PostgreSQL cleanup verification are BLOCKED until the independent reviewer runs the suite on the disposable cluster.
  - Worktree base `e913298` on `ai/delegate-20261205-2346`. `git status --porcelain --untracked-files=all` showed only the allowed paths. `git diff --check` and `git diff --cached --exit-code` exited 0. The diff from `e913298` for the reflection test, hand-transcribed schema and lockfile was empty. SQLite database files were confined to pytest temporary directories. The injected revision existed only in a temporary Alembic directory.
  - Phase 1 remains within the recorded owner authorization and C6/C7. The independent reviewer runs TC-006b on both engines and verifies cleanup before P01-T01.5 can close. Phase 2 still requires separate owner authorization after independent Phase 1 review.

### Reviewer evidence C (P01-T01.5, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 7fc2585)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: `pytest -q -rs` exit 0, 320 passed, 0 skipped. This covers TC-006a reflection and TC-006b constraint probes, bounds round trips, rejection before persistence and the aborted-migration rollback on both SQLite and PostgreSQL.
- With the variable unset: `make check` exit 0, 254 passed, 66 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`; `make migration-check` exit 0, 166 passed, 66 skipped.
- After the runs the disposable cluster contained 0 schemas named `ta_test_%` and 0 user tables. The existing PostgreSQL service on port 5432 was never contacted.
- Scope note: three registry tables only. TC-006 repeats after the market-input migration (P01-T02.2), where the populated-upgrade path is exercised. P0-DATA-003 stays OPEN until then.

- **2026-12-06 · P01-T01.6 · IN_PROGRESS (implementer, slice 07 round 1).** With the PostgreSQL URL unset, `make check` and `.venv/bin/python -m pytest -q` each exited 0 with 294 passed and 79 skipped. Ruff lint and format, mypy and the tracked-file secret scan passed. The direct offline scan of new source and test files exited 0 with zero findings.
  - The `.venv/bin/python -m pytest -q -k "tc_005a"` selection exited 0 with 40 passed, 13 skipped and 320 deselected. The `.venv/bin/python -m pytest -q -k "tc_006"` selection exited 0 with 166 passed, 66 skipped and 141 deselected. Every offline skip was `BLOCKED: no disposable PostgreSQL instance`.
  - With the supplied PostgreSQL URL, `.venv/bin/python -m pytest -q -rs` exited 1 with 294 passed and 79 setup errors. Connection to `127.0.0.1:54329` failed with `Operation not permitted` before schema creation. The independent reviewer must run the full PostgreSQL suite and verify cleanup. Remote CI remains NOT VERIFIED.
  - The canonical import grep exited 0 and showed only standard-library and core imports. Worktree base `7fc2585` on `ai/delegate-20261205-2346`. Git status, the whitespace check and the staged-diff check exited 0 with only allowed paths changed and nothing staged. Phase 2 still requires separate owner authorization after independent Phase 1 review.

### Reviewer evidence D (P01-T01.6, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit ff0a276)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: `pytest -q -rs` exit 0, 373 passed, 0 skipped. TC-005a passed on SQLite and PostgreSQL.
- With the variable unset: `make check` exit 0, 294 passed, 79 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T01.7 · IN_PROGRESS (implementer, slice 08 round 1).** With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q` exited 0 with 337 passed and 81 skipped. Ruff lint and format, strict mypy and the tracked-file secret scan passed. The direct offline secret scan of the six new Python files exited 0 with zero findings.
  - `.venv/bin/python -m pytest -q -k "tc_005b"` exited 0 with 43 passed, 2 skipped and 373 deselected. Both `TZ=Asia/Bangkok` and `TZ=America/New_York` exited 0 with those same counts. Every offline skip had reason `BLOCKED: no disposable PostgreSQL instance`. The `ZoneInfo(` grep returned exit 1 with no matches.
  - With the supplied disposable PostgreSQL URL, `.venv/bin/python -m pytest -q -rs` exited 1 with 337 passed, 81 setup errors and 0 skips. The sandbox returned `Operation not permitted` on the connection to `127.0.0.1:54329` before schema creation. PostgreSQL acceptance and cluster cleanup verification are BLOCKED until the independent reviewer reruns the suite and checks the cluster. Port 5432 was never contacted.
  - Worktree base `ff0a276` on `ai/delegate-20261205-2346`. Git status showed only allowed paths and nothing staged. The independent reviewer regenerates `uv.lock` and runs the two-engine acceptance checks. Remote CI remains NOT VERIFIED. Phase 2 still requires separate owner authorization after independent Phase 1 review.

### Reviewer evidence E (P01-T01.7, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 50fd1e7)

- `uv lock` exit 0, 55 packages, tzdata 2026.6 (IANA 2026f) as a direct pin. `uv sync --frozen --extra postgres` exit 0.
- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: `pytest -q -rs` exit 0, 418 passed, 0 skipped. TC-005b passed on SQLite and PostgreSQL.
- With the variable unset: `make check` exit 0, 337 passed, 81 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`.
- `TZ=Asia/Bangkok` and `TZ=America/New_York` runs of `pytest -k tc_005b` both exit 0 with 43 passed and 2 skipped: the resolver does not depend on the process timezone.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T01.8 · DONE on SQLite (implementer, slice 09 round 2).**
  - With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` exited 0 with 355 passed and 83 skipped. Ruff lint and format, mypy and the tracked-file secret scan exited 0. A direct offline scan of the five new Python files exited 0 with zero findings.
  - `.venv/bin/python -m pytest -q -k "tc_004e"` exited 0 with 18 passed, 2 skipped and 418 deselected. `make migration-check` exited 0 with 166 passed, 66 skipped and 206 deselected. Every skip had reason `BLOCKED: no disposable PostgreSQL instance`.
  - In a temporary directory, the installed `trading-analysis db migrate` exited 0 twice and printed `db migrate: empty -> 0001` followed on the second run by `db migrate: 0001 -> 0001 (no change)`. `trading-analysis nope` exited 2. The tests also exercised `python -m trading_analysis` and verified the unchanged schema and data digest on SQLite.
  - With the supplied disposable PostgreSQL URL, `.venv/bin/python -m pytest -q -rs` exited 1 with 355 passed, 83 setup errors and 0 skips. The sandbox denied connection to `127.0.0.1:54329` with `Operation not permitted` before schema creation. The PostgreSQL cases and cluster cleanup check are BLOCKED pending the independent reviewer's run on the disposable instance. Port 5432 was never contacted.
  - Worktree base `50fd1e7` on `ai/delegate-20261205-2346`. `git status --porcelain --untracked-files=all`, `git diff --check`, and the README link check exited 0. Only allowed paths changed and nothing is staged. No application `*.db` files were found in the checked worktree. The ignored mypy cache contains its own `*.db` files.
  - The parent P01-T01 awaits the planner's record after independent review. Remote CI remains NOT VERIFIED. Phase 2 requires separate owner authorization after independent Phase 1 review.

### Reviewer evidence F (P01-T01.8 and the P01-T01 milestone, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 4b183d7)

- `uv lock --check` exit 0 (55 packages, lock unchanged). `uv sync --frozen --extra postgres` exit 0, console script installed.
- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 355 passed, 83 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (45 files) and the secret scan exit 0.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: `pytest -q -rs` exit 0, 438 passed, 0 skipped. TC-004e passed on SQLite and PostgreSQL. No leftover schema or table in the cluster.
- Smoke with a scratch SQLite database: `trading-analysis db migrate` printed `db migrate: empty -> 0001` (exit 0), then `db migrate: 0001 -> 0001 (no change)` (exit 0). `trading-analysis nope` exited 2 with a usage line and `error: invalid arguments`.
- All eight P01-T01 children are DONE on local evidence for both engines. Remote CI, its PostgreSQL service and the Python 3.12 leg remain NOT VERIFIED because nothing is pushed. The milestone is closed by the planner for task tracking only. It is not an approval: independent review at the Phase 1 gate and the owner's sign-off are still required.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.1 part 1 · IN_PROGRESS (implementer, slice 10 round 1).** On CPython 3.13.9 with `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `.venv/bin/python -m pytest -q` exited 0 with 506 passed and 83 skipped. All skips were `BLOCKED: no disposable PostgreSQL instance`. The `-k "tc_011a"` selection exited 0 with 146 passed and 443 deselected. The `-k "tc_004c"` selection exited 0 with 37 passed and 552 deselected. Neither selection skipped tests.
  - `make lint typecheck test` exited 0. `make check` exited 2 at the secret scan after Ruff lint, formatting, strict mypy across 49 files and the offline suite passed. The hook requested a baseline update after the already baselined synthetic provider key moved from line 156 to 171. The tracked baseline was restored. The direct scan of the four new files and the baseline-aware scan of 107 paths with the line corrected in a temporary baseline both exited 0 with zero new findings.
  - `git status --porcelain --untracked-files=all`, `git diff --check` and `git diff --cached --exit-code` exited 0. Only allowed paths changed and nothing is staged at base `4b183d7` on `ai/delegate-20261205-2346`. `grep -rn "caller_claims_local" src/` exited 0 with one field definition.
  - Disposable PostgreSQL was outside the implementer scope for this slice. The reviewer owns that run and the `make check` acceptance. Remote CI and Python 3.12 remain NOT VERIFIED. The Phase 1 gate is still pending. Slice 11 covers the real audit sink, TC-011b and TC-011c.

### Reviewer evidence G (P01-T02.1 part 1, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 3de2795)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 506 passed, 83 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (49 files) and the secret scan exit 0 after the reviewer updated one line number in `.secrets.baseline` (the baselined synthetic provider key in tests/unit/test_settings.py moved from line 156 to 171; recorded as a one-line mechanical fix by the reviewer).
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: `pytest -q -rs` exit 0, 589 passed, 0 skipped.
- `pytest -k tc_011a` selects 146 cases (71 policy, 75 service), all passing. `grep -rn "caller_claims_local" src/` returns the field definition only.
- Carried finding F1 (comment line and count for the grants file line in `.env.example`) is fixed in slice 11.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.1 part 2 · IN_PROGRESS (implementer, slice 11 round 1).** On macOS with CPython 3.13.9 and `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` exited 0. Ruff lint and format, mypy on 52 files and the tracked-file secret scan passed. Pytest reported 691 passed and 83 skipped, all `BLOCKED: no disposable PostgreSQL instance`. The scan required no baseline update. `.venv/bin/detect-secrets-hook --no-verify` on the three new Python files also exited 0.
  - `.venv/bin/python -m pytest -q` with `-k "tc_011b or tc_011c"`, `-k "tc_011a or tc_004c"` and `-k tc_004b` exited 0 with 183, 185 and 47 passed respectively and zero skips in each selection. The initial focused run exited 1 on four expected values with incorrect operation/destination casing. The initial `make check` exited 2 on one Ruff line-length finding. Both were corrected.
  - On the supplied disposable PostgreSQL URL at `127.0.0.1:54329`, `.venv/bin/python -m pytest -q -rs` exited 1 with 691 passed, 83 setup errors and zero skips. The sandbox returned `Operation not permitted` before schema creation. The independent reviewer must run this acceptance check from an environment that permits the loopback connection. Port 5432 was never contacted.
  - Worktree base `3de2795` on `ai/delegate-20261205-2346`. `git status --porcelain --untracked-files=all`, `git diff --check` and `git diff --cached --exit-code` exited 0. Only authorized paths changed, with no staged changes or repository `.private` directory. P01-T02.1 remains IN_PROGRESS pending the PostgreSQL acceptance run. Remote CI and Python 3.12 remain NOT VERIFIED. Submit this slice for independent review under the existing Phase 1 authorization. Phase 2 requires separate owner approval after the Phase 1 gate.

### Reviewer evidence H (P01-T02.1 part 2, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 11b3b36)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 691 passed, 83 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (52 files) and the secret scan exit 0 with no baseline change.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest` exit 0, 774 passed, 0 skipped.
- `pytest -q -k "tc_011b or tc_011c"` exit 0 with 183 passed and 0 skipped. TC-011a (146 cases), TC-011b and TC-011c pass at policy and service level with the real private log file under temporary directories. The CLI boundary repeats them in P01-T02.9 and P01-T04.6.
- No `.private` directory exists in the repository. The permission tests assume a non-root runner.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.2 part 1 · IN_PROGRESS (implementer, slice 12 round 2).** The TC-006b rollback rehearsal now applies the real migrations to head and checks revision `0002` before the existing seven-table assertion. On macOS arm64 with CPython 3.13.9 and `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `.venv/bin/python -m pytest -q` and `make check` each exited 0 with 695 passed and 87 skipped. Ruff lint passed, Ruff's format check reported 53 files already formatted, and mypy passed on 53 source files. The secret scan passed with no baseline change.
  - `.venv/bin/python -m pytest -q -k "tc_006a"` exited 0 with 8 passed, 5 skipped and 769 deselected. All five SQLite migration scenarios passed. `.venv/bin/python -m pytest -q -k "tc_004e or tc_006b"` exited 0 with 180 passed, 67 skipped and 535 deselected. `make migration-check` exited 0 with 170 passed, 70 skipped and 542 deselected. Every skip was `BLOCKED: no disposable PostgreSQL instance`.
  - With the supplied disposable PostgreSQL URL, `.venv/bin/python -m pytest -q -rs` exited 1 with 695 passed, 87 setup errors and 0 skips. The sandbox denied the connection to 127.0.0.1:54329 with `Operation not permitted` before schema creation. PostgreSQL acceptance and cluster cleanup verification are BLOCKED pending the independent reviewer's run. Port 5432 was never contacted.
  - `grep -n "aggregate_inputs" alembic src` exited 2 because both arguments are directories. The recursive `rg -n "aggregate_inputs" alembic src` exited 1 with zero matches.
  - Worktree base `11b3b36` on `ai/delegate-20261205-2346`. `git status --porcelain --untracked-files=all`, `git diff --check` and `git diff --cached --exit-code` exited 0 with only authorized worktree paths changed and nothing staged. P0-DATA-003 stays OPEN for constraint probes in slice 26 and the snapshot portion at the pre-P03 review. P01-T02.2 remains IN_PROGRESS through slice 26. Submit this slice for independent review under the existing Phase 1 authorization. Phase 2 requires separate owner approval after that gate.

### Reviewer evidence I (P01-T02.2 part 1, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit d6bc5de)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 695 passed, 87 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (53 files) and the secret scan exit 0 with no baseline change.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0, 782 passed, 0 skipped. The five TC-006a tests pass on SQLite and PostgreSQL: exactly seven application tables on a fresh database and after upgrading a populated 0001, zero differences against the hand-encoded C3 specification, agreement with the Core metadata, downgrade to three tables with registry rows intact, and re-upgrade. No leftover schema or table in the cluster.
- `grep -rn "aggregate_inputs" alembic src` returns no match.
- Slice 12 needed two rounds: round 1 failed on one existing rollback test that the planner's brief had wrongly excluded from the allowed files; round 2 changed two lines of that test.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.2 part 2 · DONE on SQLite (implementer, slice 26 round 1).** With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q` exited 0 with 855 passed and 247 skipped. Ruff lint and format, mypy on 54 files, the tracked-file secret scan and the direct offline scan of the new probe file exited 0. The baseline did not change.
  - The `tc_006b` selection exited 0 with 321 passed, 224 skipped and 557 deselected, including 159 new SQLite cases. The `tc_006a or tc_004e` selection exited 0 with 27 passed, 8 skipped and 1067 deselected. `make migration-check` exited 0 with 330 passed, 230 skipped and 542 deselected. Every offline skip was `BLOCKED: no disposable PostgreSQL instance`.
  - SQLite populated downgrade required deferring foreign-key checks in the migration transaction because `DROP TABLE` implicitly deletes self-referencing revisions. The minimum `timestamp` probe uses a physical `session_start` one microsecond earlier because the Core instant domain has no earlier value.
  - The PostgreSQL DDL was checked by reading and emitted offline with exit 0, confirming 12 triggers, two functions and all 21 null-safe receipt comparisons. The full `.venv/bin/python -m pytest -q -rs` with the supplied URL exited 1 with 855 passed, 247 errors and zero skips. Sandbox access to `127.0.0.1:54329` returned `Operation not permitted` before schema creation. PostgreSQL execution and cleanup verification are BLOCKED until the independent reviewer runs the suite on that endpoint.
  - Worktree base `d6bc5de` on `ai/delegate-20261205-2346`. Porcelain status, the whitespace check and the staged-diff check exited 0 with only authorized paths changed and nothing staged. Submit this slice for independent review under the existing Phase 1 authorization. Phase 2 requires a separate owner approval after the Phase 1 gate.

### Reviewer evidence J (P01-T02.2 part 2, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 196362c)
- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 855 passed, 247 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (54 files) and the secret scan exit 0 with no baseline change.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0, 1102 passed, 0 skipped. TC-006a and TC-006b pass on SQLite and PostgreSQL at seven tables: keys, foreign keys, every table-level CHECK, revision states, type bounds, direct SQL attempts on sealed rows, the one-time visibility marker, TRUNCATE on PostgreSQL, the aborted 0002 upgrade from a populated 0001 with the original digest, and downgrade with a revision chain present.
- The cluster held no leftover schema, table or function afterwards.
- P01-T02.2 is DONE on local evidence for both engines. P0-DATA-003 stays OPEN for the snapshot part at the pre-P03 review.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.3 · IN_PROGRESS (implementer, slice 13 round 1).** On macOS arm64 with CPython 3.13.9 and the PostgreSQL URL unset, `make check` and `.venv/bin/python -m pytest -q` each exited 0 with 923 passed and 247 skipped, all `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy on 58 files, the tracked-file secret scan and the direct scan of new files exited 0. The baseline required no update. The `tc_007a or tc_007b` selection exited 0 with 68 passed, 0 skipped and 1102 deselected.
  - The full `pytest -q -rs` run with the disposable PostgreSQL URL exited 1 with 923 passed, 0 skipped and 247 setup errors. The sandbox returned `Operation not permitted` at `127.0.0.1:54329` before schema creation. The independent reviewer owns the rerun from an environment with access to the disposable endpoint. The existing service on port 5432 was never contacted. Remote CI and Python 3.12 remain NOT VERIFIED.
  - Worktree base `196362c` on `ai/delegate-20261205-2346`. Porcelain status, whitespace and staged-diff checks exited 0 with only authorized paths changed and nothing staged. The forbidden-import grep exited 1 with no matches. Submit this slice for independent review under the existing Phase 1 authorization. Phase 2 requires separate owner approval after the Phase 1 gate.

### Reviewer evidence K (P01-T02.3, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 8c05409)
- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 923 passed, 247 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (58 files) and the secret scan exit 0 with no baseline change.
- `pytest -q -k "tc_007a or tc_007b"` exit 0 with 68 passed and 0 skipped.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0, 1170 passed, 0 skipped.
- The importer package and domain/bars.py import nothing from the database or service layers. The two CSV fixtures are synthetic.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.4 · DONE (implementer, slice 14 round 1).** On macOS arm64 with CPython 3.13.9 and the PostgreSQL URL unset, `make check` and `.venv/bin/python -m pytest -q` each exited 0 with 987 passed and 247 skipped, all `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy on 63 files, the tracked-file secret scan and the direct scan of the new files exited 0. The baseline required no update. The `tc_007c or tc_007d or tc_007e` selection exited 0 with 64 passed, 0 skipped and 1170 deselected. The first focused run exited 1 with two assertion failures, corrected by distinguishing the edited CSV field from the rule's reported field. The first `make check` exited 2 on a test tuple annotation, corrected before the passing run.
  - Full `pytest -q -rs` with the disposable PostgreSQL URL exited 1 with 987 passed, 0 skipped and 247 setup errors. The sandbox returned `Operation not permitted` at `127.0.0.1:54329` before schema creation. The independent reviewer owns the rerun with access to that endpoint. The validators have no database dependency, so this block does not hold the slice open. The existing service on port 5432 was never contacted. Remote CI and Python 3.12 remain NOT VERIFIED.
  - When `high == low`, any different open breaches the OHLC bounds. The tests assert rejection of that shape and acceptance of valid equality at the price bounds.
  - Worktree base `8c05409` on `ai/delegate-20261205-2346`. Porcelain status, whitespace and staged-diff checks exited 0 with only the eight authorized paths changed and nothing staged. The forbidden-import and clock grep exited 1 with no matches. The slice is ready for independent review under existing Phase 1 authorization. Phase 2 requires separate owner approval after the Phase 1 gate.

### Reviewer evidence L (P01-T02.4, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit c5cfb50)
- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 987 passed, 247 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (63 files) and the secret scan exit 0 with no baseline change.
- `pytest -q -k "tc_007c or tc_007d or tc_007e"` exit 0 with 64 passed and 0 skipped.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest` exit 0, 1234 passed, 0 skipped.
- The validators use no database, service or clock. The implementer correctly replaced one impossible case of the brief (a valid row cannot have high equal to low and a different open) with the rejection of that shape.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.5 · DONE (implementer, slice 15 round 1).** On macOS arm64 with CPython 3.13.9 and `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q -rs` each exited 0 with 1035 passed and 247 skipped, all `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy on 65 files, the tracked-file secret scan and the direct scan of both new Python files exited 0. The baseline required no update. The `tc_007f or tc_007g` selection exited 0 with 48 passed, 0 skipped and 1234 deselected.
  - With the disposable PostgreSQL URL, `.venv/bin/python -m pytest -q -rs` exited 1 with 1035 passed, 0 skipped and 247 setup errors. The sandbox returned `Operation not permitted` at `127.0.0.1:54329` before schema creation. The independent reviewer owns the rerun with access to that endpoint. The evaluator has no database dependency, so the connection block does not hold the slice open. Port 5432 was never contacted.
  - Worktree base `c5cfb50` on `ai/delegate-20261205-2346`. Porcelain status, whitespace, staged-diff and baseline-diff checks exited 0 with only the five authorized paths changed and nothing staged. The forbidden-import and clock grep exited 1 with no matches. Remote CI and Python 3.12 remain NOT VERIFIED. The slice is ready for independent review under existing Phase 1 authorization. Phase 2 requires separate owner approval after the Phase 1 gate.

### Reviewer evidence M (P01-T02.5, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit cbbfd71)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1035 passed, 247 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (65 files) and the secret scan exit 0 with no baseline change.
- `pytest -q -k "tc_007f or tc_007g"` exit 0 with 48 passed and 0 skipped.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest` exit 0, 1282 passed, 0 skipped.
- The evaluator depends only on core and domain and has no clock call. "No partial in a completed-bar query" (TC-007f) is proven with the daily query in P01-T02.8.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.6 part 1a · IN_PROGRESS (implementer, slice 16 round 1).** On macOS arm64 with CPython 3.13.9 and `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q` each exited 0 with 1095 passed and 247 skipped, all `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, strict mypy on 67 files and the secret scan passed. The direct `.venv/bin/detect-secrets-hook --no-verify --` scan of the two new Python files exited 0. The baseline required no update. Initial Ruff and mypy failures in the new files were corrected.
  - `.venv/bin/python -m pytest -q -k "tc_008a or tc_008b or tc_008c"` exited 0 with 60 passed, 1282 deselected and 0 skipped.
  - With `TRADING_ANALYSIS_TEST_POSTGRES_URL=postgresql+psycopg://ta_test@127.0.0.1:54329/postgres`, `.venv/bin/python -m pytest -q -rs` exited 1 with 1095 passed, 247 setup errors and 0 skips. The sandbox returned `Operation not permitted` before schema creation. PostgreSQL acceptance is BLOCKED pending the independent reviewer's rerun from an environment that can connect to this disposable instance. Port 5432 was never contacted.
  - At base `cbbfd71` on `ai/delegate-20261205-2346`, `git status --porcelain --untracked-files=all`, `git diff --check` and `git diff --cached --exit-code` exited 0 with only the five allowed paths changed and nothing staged. The forbidden-import and clock grep exited 1 with no matches.
  - Submit the pure planner for independent review under Phase 1 authorization. P01-T02.6 closes after slices 27 and 17. Remote CI and Python 3.12 remain NOT VERIFIED. Phase 2 requires separate owner approval after independent Phase 1 review.

- **2026-12-06 · P01-T02.6 part 1b · IN_PROGRESS (implementer, slice 27 round 2).** Round 1 was interrupted by the usage limit before it could record its results. Round 2 ran on macOS arm64 with CPython 3.13.9. With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q` each exited 0 with 1103 passed and 255 skipped. Ruff lint and format, mypy on 70 source files and the secret scan passed. The secret baseline required no update.
  - With the variable unset, `.venv/bin/python -m pytest -q -k "tc_008a or tc_008b or tc_008c or tc_007d"` exited 0 with 77 passed, 8 skipped and 1273 deselected. All eight SQLite writer tests passed. Every offline skip was `BLOCKED: no disposable PostgreSQL instance`.
  - `TRADING_ANALYSIS_TEST_POSTGRES_URL=postgresql+psycopg://ta_test@127.0.0.1:54329/postgres .venv/bin/python -m pytest -q -rs` exited 1 with 1103 passed, 255 setup errors and 0 skips. The sandbox returned `Operation not permitted` before schema creation. PostgreSQL is BLOCKED in the implementer sandbox. The independent reviewer reported 1358 passed and 0 skipped across both engines. Port 5432 was never contacted.
  - At `b7b63b6` on `ai/delegate-20261205-2346`, `git status --porcelain --untracked-files=all`, `git diff`, `git diff --check` and `git diff --cached --exit-code` exited 0 with only the six allowed paths in the working tree and no staged patch. `grep -n "\.update(\|\.delete(" src/trading_analysis/data/repositories/market_data.py` exited 0 and showed only the series lock, generation advance and NULL-marker update. The earliest next action is independent slice review. Slice 17 remains pending, and Phase 2 requires explicit owner approval after independent Phase 1 review.

### Reviewer evidence N (P01-T02.6 part 1a, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit b7b63b6)
- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1095 passed, 247 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (67 files) and the secret scan exit 0 with no baseline change.
- `pytest -q -k "tc_008a or tc_008b or tc_008c"` exit 0 with 60 passed and 0 skipped. Three hashes are checked against SHA-256 of JSON text written literally in the tests.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest` exit 0, 1342 passed, 0 skipped.
- The planner module depends only on core and domain and has no clock call.
- The existing PostgreSQL service on port 5432 was never contacted.

### Reviewer evidence O (P01-T02.6 part 1b, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit da8156c)
- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1103 passed, 255 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (70 files) and the secret scan exit 0 with no baseline change.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest` exit 0, 1358 passed, 0 skipped. `pytest -q -k "tc_008a or tc_008b or tc_008c or tc_007d"` exit 0 with 85 passed and 0 skipped, including the eight writer scenarios on both engines.
- After the runs the cluster held no leftover schema and no table in `public`.
- In the repository only the series lock (SQLite), the generation advance and the marker use `update()`; nothing uses `delete()`.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.6 part 2 · DONE on local evidence (implementer, slice 17 round 1).** On macOS arm64 and CPython 3.13.9 with `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `.venv/bin/python -m pytest -q` and `make check` exited 0 with 1116 passed and 268 skipped each. The timed full suite took 6.45s wall time, up 0.17s from the clean baseline (exit 0, 1103 passed and 255 skipped). Ruff lint and format, strict mypy on 71 files, the tracked secret scan and the direct scan of the new test file exited 0. The baseline required no update. Initial Ruff import ordering and mypy assertions on `InvalidInputError.rule` were corrected.
  - `.venv/bin/python -m pytest -q -k "tc_008d"` exited 0 in each of runs 1–10, with 13 passed, 13 skipped and 1358 deselected each time. `.venv/bin/python -m pytest -q tests/integration/test_revision_recovery.py` exited 0 in each of runs 1–5, with 13 passed and 13 skipped each time. Every skip was `BLOCKED: no disposable PostgreSQL instance`.
  - The SQLAlchemy connection probe to the supplied disposable URL exited 1 with `Operation not permitted` at `127.0.0.1:54329` before schema creation. Offline PostgreSQL dialect compilation exited 0 for the row lock, receipt reads, watermark, authorization lookup and NULL-guarded marker update. Each test worker creates and disposes its own engine from `migrated_url`. PostgreSQL execution and cluster cleanup are BLOCKED here and belong to the independent reviewer. Port 5432 was never contacted.
  - At `da8156c` on `ai/delegate-20261205-2346`, `git status --porcelain --untracked-files=all`, `git diff --check`, `git diff --cached --exit-code` and `git diff --exit-code -- .secrets.baseline` exited 0. Only allowed paths changed and nothing is staged. Next is independent slice review under the recorded Phase 1 authorization. The Phase 1 gate is pending, and Phase 2 requires separate explicit owner approval.

### Reviewer evidence P (P01-T02.6 part 2, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit df0cac1)
- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1116 passed, 268 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (71 files) and the secret scan exit 0 with no baseline change.
- `pytest -q -k "tc_008d"` with the variable unset, ten runs in a row: each exit 0 with 13 passed and 13 skipped.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs`, three runs in a row, each exit 0 with 1384 passed and 0 skipped. All thirteen TC-008d cases ran on PostgreSQL.
- After the runs the cluster held no leftover schema, no table in `public` and no other client connection.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.7 · IN_PROGRESS (implementer, slice 18 round 1).** On macOS arm64 with CPython 3.13.9 and the PostgreSQL URL unset, `make check` exited 0 with 1124 passed and 276 skipped. Ruff lint and format, mypy on 73 files and the tracked-file secret scan passed. The direct scan of the three new files initially flagged the literal synthetic SHA-256 digest and exited 1. It exited 0 with the fixture digest annotated locally. The baseline required no update.
  - `.venv/bin/python -m pytest -q -k "tc_007h"` exited 0 with 11 passed, 9 skipped and 1380 deselected. The unchanged writer and recovery suites exited 0 with 21 passed and 21 skipped. Every skip was `BLOCKED: no disposable PostgreSQL instance`. The SQLAlchemy connection probe exited 1 with `Operation not permitted` on `127.0.0.1:54329` before schema creation. The independent reviewer owns PostgreSQL execution and cleanup verification. Port 5432 was never contacted.
  - The fixture yields the four specified source-line issues plus two `LATE_SESSION` warnings. D5 and D6 lack accepted rows after the finality boundary, so the test preserves the validator's warnings as required by P1-D09 and the issue-union requirement. The task's four-location limit across all issues remains pending an owner or planner decision.
  - Worktree base `df0cac1` on `ai/delegate-20261205-2346`. Porcelain status, whitespace, staged-diff and compatibility-file checks exited 0. Only the eight authorized paths changed and nothing was staged. Independent review is next under existing Phase 1 authorization. Phase 2 requires separate explicit approval after the Phase 1 gate.

### Reviewer evidence Q (P01-T02.7, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 0cc38ce)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1124 passed, 276 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (73 files) and the secret scan exit 0 with no baseline change.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0 with 1400 passed and 0 skipped. `pytest -q -k "tc_007h"` exit 0 with 20 passed (ten cases on each engine).
- After the runs the cluster held no leftover schema, no table in `public` and no other client connection.
- Planner ruling of 2026-12-06 on TC-007h: the four required issue locations 2, 3, 4 and 5 are source lines and are exactly those four; the two file-level `LATE_SESSION` warnings for D5 and D6 are correct and stay. P01-T02.7 is DONE on this evidence, subject to the independent reviewer's confirmation at the Phase 1 gate.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.8 · DONE on local evidence (implementer, slice 19 round 1).** On macOS arm64 with CPython 3.13.9 and `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q` each exited 0 with 1133 passed and 285 skipped. Ruff lint and format, strict mypy on 77 files, the tracked secret scan and the direct `detect-secrets-hook --no-verify` scan of new Python files exited 0. The secret baseline required no update.
  - `.venv/bin/python -m pytest -q -k "tc_008e"` exited 0 with 9 passed, 9 skipped and 1400 deselected. All skips were `BLOCKED: no disposable PostgreSQL instance`. The SQLite regression compared 13 cutoffs in both modes. The date-only mutation first disagreed at `2000-01-07T12:00:00+00:00`.
  - The PostgreSQL projection-test probe exited 1 with one setup error. The sandbox returned `Operation not permitted` at `127.0.0.1:54329` before schema creation. Offline compilation of the new read statements for psycopg exited 0. The independent reviewer owns PostgreSQL execution and cleanup verification. Port 5432 was never contacted.
  - Worktree base `0cc38ce` on `ai/delegate-20261205-2346`. Porcelain status, whitespace, staged-diff and baseline-diff checks exited 0 with only the nine allowed paths changed and nothing staged. Independent slice review is next. The Phase 1 gate remains pending, and Phase 2 requires separate owner authorization.

### Reviewer evidence R (P01-T02.8, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit e1bbcb3)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1133 passed, 285 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (77 files) and the secret scan exit 0 with no baseline change. The tests under tests/regression are collected.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0 with 1418 passed and 0 skipped. `pytest -q -k "tc_008e"` exit 0 with 18 passed (nine cases on each engine), including the prefix-equivalence regression over thirteen cutoffs with a separately migrated database per cutoff.
- After the runs the cluster held no leftover schema, no table in `public` and no other client connection.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.9 part 1 · IN_PROGRESS (implementer, slice 28 round 1).** On macOS arm64 with CPython 3.13.9 and `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` exited 0. Ruff lint and format, mypy on 79 files and the tracked secret scan passed. The full pytest suite reported 1165 passed and 317 skipped. The direct `.venv/bin/detect-secrets-hook --no-verify --` scan of both new Python files exited 0. The baseline required no update.
  - With the variable unset, `.venv/bin/python -m pytest -q -k "tc_011a or tc_011b or tc_011c"` exited 0 with 361 passed, 32 skipped and 1089 deselected. Running `test_import_rights.py`, `test_import_receipt.py` and `test_daily_query.py` together with `.venv/bin/python -m pytest -q` exited 0 with 48 passed and 48 skipped. All skips were `BLOCKED: no disposable PostgreSQL instance`. The three unavailable-log configurations ran on SQLite.
  - The PostgreSQL `test_tc_011a_import_records_before_load_and_uses_grant[postgresql]` probe exited 1 with one setup error. The sandbox returned `Operation not permitted` at the authorized `127.0.0.1:54329` before schema creation. PostgreSQL execution and cleanup verification are BLOCKED in this sandbox and pending independent review. Port 5432 was never contacted.
  - At `e1bbcb3` on `ai/delegate-20261205-2346`, porcelain status, whitespace, staged-diff and baseline-diff checks exited 0. Only the six allowed paths changed and nothing was staged. Independent slice review is next. The CLI follows in slice 20 under the existing Phase 1 authorization. The Phase 1 gate is pending, and Phase 2 requires separate explicit owner approval.

### Reviewer evidence S (P01-T02.9 part 1, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 522f865)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1165 passed, 317 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (79 files) and the secret scan exit 0 with no baseline change.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0 with 1482 passed and 0 skipped. `pytest -q tests/integration/test_import_rights.py` exit 0 with 64 passed (32 cases on each engine).
- After the runs the cluster held no leftover schema, no table in `public` and no other client connection.
- The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T02.9 part 2 · DONE on implementer evidence (slice 20 round 1).** On macOS arm64 and CPython 3.13.9 with `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q` exited 0 with 1190 passed and 337 skipped each. Ruff lint and format, mypy (81 files), the tracked secret scan and the direct scan of the two new Python files exited 0. The baseline required no update.
  - The `tc_007i or tc_011a` selection exited 0 with 196 passed, 45 skipped and 1286 deselected. The CLI migration suite exited 0 with 18 passed and 2 skipped. The new CLI module had 25 passed and 20 skipped. All skips were `BLOCKED: no disposable PostgreSQL instance`. The console script smoke in a temporary SQLite directory migrated to `0002` (exit 0), then reported `GRANT_MISSING` with empty stdout (exit 3).
  - The disposable PostgreSQL probe at 127.0.0.1:54329 exited 1 with one setup error (`Operation not permitted` before schema creation). PostgreSQL execution and cleanup verification are BLOCKED in this sandbox and owned by the independent reviewer. Port 5432 was never contacted.
  - At base `522f865` on `ai/delegate-20261205-2346`, porcelain status showed only the allowed paths. Whitespace, staged-diff and baseline-diff checks exited 0. Submit slice 20 for independent review before slice 21 opens P01-T03.

- **2026-12-06 · P01-T02 milestone · DONE for task tracking.** P01-T02.1 (TC-011a–c), P01-T02.2 (TC-006a–b), P01-T02.3 (TC-007a–b), P01-T02.4 (TC-007c–e), P01-T02.5 (TC-007f–g), P01-T02.6 (TC-008a–d), P01-T02.7 (TC-007h), and P01-T02.8 (TC-008e) are DONE on recorded local evidence. P01-T02.9 (TC-007i, TC-011a) is DONE on implementer evidence with CLI PostgreSQL verification assigned to the reviewer. Remote CI, its PostgreSQL service and the Python 3.12 leg remain NOT VERIFIED. P0-DATA-003 stays OPEN for the snapshot portion at the pre-P03 review. The Phase 1 gate and separate owner authorization for Phase 2 remain pending.

### Reviewer evidence T (P01-T02.9 part 2 and the P01-T02 milestone, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 057fc10)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1190 passed, 337 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (81 files) and the secret scan exit 0 with no baseline change.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0 with 1527 passed and 0 skipped. The two CLI test files exit 0 with 65 passed on both engines.
- Console script run by hand in an empty directory on SQLite: `db migrate` exit 0; `data import` for a registered synthetic series without a grants file exit 3 with `error: UNAUTHORIZED: GRANT_MISSING` on stderr, nothing on stdout, one DENY line in the private log, and the same result for a nonexistent CSV path (the file is never opened).
- Recorded gap for the Phase 1 gate: Phase 1 has no command that registers an instrument, session profile or series; on a fresh database `data import` ends in `UNKNOWN_SYMBOL` until those rows are created through the service API. The approved Phase 1 task list contains no such command.
- After the runs the cluster held no leftover schema, no table in `public` and no other client connection. The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T03.1 part 1 · IN_PROGRESS (implementer, slice 21 round 1).** On macOS arm64 and CPython 3.13.9 with `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` exited 0 with 1213 passed and 340 skipped. Ruff lint and format, mypy on 85 files and the tracked secret scan passed. A direct `detect-secrets-hook --no-verify` scan of the four new Python files exited 0. The baseline required no update.
  - `.venv/bin/python -m pytest -q -k 'tc_009a or tc_009b' -rs` exited 0 with 23 passed, 3 skipped and 1527 deselected. All skips were `BLOCKED: no disposable PostgreSQL instance`. The SQLite fixtures covered the New York calendar, split periods, exact volume and zero writes. The domain import grep exited 0 with only standard-library and core/domain dependencies.
  - With the supplied PostgreSQL URL, `.venv/bin/python -m pytest -q -x -k 'tc_009 and postgresql'` exited 1 with one setup error before schema creation (`Operation not permitted` on 127.0.0.1:54329). PostgreSQL acceptance and cleanup verification are BLOCKED in this sandbox and assigned to the independent reviewer. Port 5432 was never contacted.
  - At base `057fc10` on `ai/delegate-20261205-2346`, porcelain status showed only the seven allowed paths. Whitespace, staged-diff and baseline-diff checks exited 0. The next action is independent review of slice 21. The Phase 1 gate remains pending and Phase 2 requires separate owner approval.

### Reviewer evidence U (P01-T03.1 part 1, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 1243136)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1213 passed, 340 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (85 files) and the secret scan exit 0 with no baseline change.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0 with 1553 passed and 0 skipped. `pytest -q -k "tc_009a or tc_009b"` exit 0 with 26 passed (twenty unit cases and three integration cases on each engine).
- The pure module `domain/periods.py` imports no database, service or clock code.
- After the runs the cluster held no leftover schema, no table in `public` and no other client connection. The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T03.1 part 2 · DONE on implementer evidence (slice 22 round 1).** On macOS arm64 and CPython 3.13.9 with `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q` each exited 0 with 1221 passed and 347 skipped. Ruff lint and format, mypy on 87 files, the tracked secret scan and the direct scan of both new test files exited 0. The baseline required no update.
  - `.venv/bin/python -m pytest -q tests/integration/test_period_query_revisions.py` exited 0 on runs 1–5, each with 7 passed and 6 skipped. `.venv/bin/python -m pytest -q -k "tc_009c or tc_009d"` exited 0 on runs 1–5, each with 7 passed, 6 skipped and 1555 deselected. All skips were `BLOCKED: no disposable PostgreSQL instance`. The six-batch prefix regression's latest-state mutant first disagreed at 2024-05-01T12:00:00+00:00.
  - The concurrent-case probe using the supplied disposable PostgreSQL URL exited 1 with one setup error. The sandbox denied the connection at 127.0.0.1:54329 before schema creation. The independent reviewer owns three full PostgreSQL-enabled acceptance runs and cleanup verification. Port 5432 was never contacted.
  - Worktree base `1243136` on `ai/delegate-20261205-2346`. Porcelain status and the diff, whitespace, staged-diff and baseline checks exited 0. Only allowed paths changed, with no existing test edits or staged changes. Independent slice review is next under the recorded Phase 1 authorization.

- **2026-12-06 · P01-T03 milestone · DONE for task tracking.** P01-T03.1 covers TC-009a, TC-009b, TC-009c and TC-009d, with TC-011a repeated at the guarded period boundary. Part 1 has reviewer evidence U and part 2 has local implementer evidence. PostgreSQL verification for part 2 is assigned to the independent reviewer. The remote CI run, CI PostgreSQL service and Python 3.12 leg remain NOT VERIFIED. The Phase 1 gate and separate owner approval for Phase 2 remain pending.

### Reviewer evidence V (P01-T03.1 part 2 and the P01-T03 milestone, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 0af0699)

- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1221 passed, 347 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (87 files) and the secret scan exit 0 with no baseline change. `pytest -q -k "tc_009c or tc_009d"`, five runs in a row: each exit 0 with 7 passed and 6 skipped.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs`, three runs in a row, each exit 0 with 1568 passed and 0 skipped, including the concurrent-correction case and the period prefix-equivalence regression over thirteen cutoffs.
- No existing test file changed in that slice. After the runs the cluster held no leftover schema, no table in `public` and no other client connection. The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T04.1 and P01-T04.2 · IN_PROGRESS pending independent verification (slice 23 round 1).** On macOS arm64 and CPython 3.13.9 with `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q` each exited 0 with 1238 passed and 347 skipped, all `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (92 files), the tracked secret scan and the direct secret scan of all six new files exited 0. The baseline required no update.
  - `.venv/bin/python -m pytest -q -k "tc_010a"` exited 0 with 17 passed, 1568 deselected and 0 skipped. The first full run exposed a collection-time provider import in the new unit tests. After isolating the imports, the unit file followed by the existing CLI file with `-k 'tc_010a or offline_receipt_and_retry'` exited 0 with 18 passed, 1 PostgreSQL skip and 43 deselected.
  - The forbidden-import grep exited 1 with no matches. On branch `ai/delegate-20261205-2346` at base `0af0699`, porcelain status and diff checks showed only allowed worktree paths, no existing test changes and no staged changes.
  - PostgreSQL acceptance is BLOCKED in the implementer sandbox. The independent reviewer owns the full zero-skip run against the disposable cluster on port 54329. The Phase 1 gate remains pending. Independent slice verification is next.

### Reviewer evidence W (P01-T04.1 and P01-T04.2, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 7cf301a)
- With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1238 passed, 347 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (92 files) and the secret scan exit 0 with no baseline change. `pytest -q -k "tc_010a"` exit 0 with 17 passed and 0 skipped.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0 with 1585 passed and 0 skipped.
- `grep -rn "httpx\|sqlalchemy\|socket\|urllib\|requests\|settings\|os.environ" src/trading_analysis/data/providers` at that commit: no match. The CSV and mock adapters use no credentials, network or database.
- P01-T04.1 and P01-T04.2 are DONE on this evidence. After the runs the cluster held no leftover schema, no table in `public` and no other client connection. The existing PostgreSQL service on port 5432 was never contacted.

- **2026-12-06 · P01-T04.3 · IN_PROGRESS (slice 24 round 1).** On macOS arm64 and CPython 3.13.9 with `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `.venv/bin/python -m pytest -q -k "tc_010b or tc_010c"` exited 0 three consecutive times with 42 passed and 0 skipped each. All provider HTTP requests used `MockTransport`. Ruff lint/format, mypy (94 source files), `make secret-scan` and the direct new-file secret scan exited 0. Both forbidden-pattern greps returned no matches (exit 1).
  - `make check` exited 2. `.venv/bin/python -m pytest -q` exited 1. Both reported 1 failed, 1279 passed and 347 PostgreSQL skips. The TC-010a/TC-007i/TC-004a selection exited 1 with the same failure, 37 passed and 12 PostgreSQL skips. `test_tc_010a_file_errors_and_empty_script` still expects invalid data on CSV row overflow. The implementation returns unavailable as requested. The owner must authorize updating the existing expectation beyond the single added assertion permitted in this round.
  - Worktree at `7cf301a` has only slice-authorized paths and no staged changes. The reviewer owns lock regeneration and the disposable PostgreSQL run. The Phase 1 gate is pending independent review. Resume acceptance after the owner resolves the CSV test expectation.
- **2026-12-06 · P01-T04.3 · DONE (slice 24 round 2).** Round 1 failed on F1 because the CSV row-limit test still expected `PROVIDER_DATA_INVALID`. With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset, `make check` and `.venv/bin/python -m pytest -q` each exited 0 with 1280 passed and 347 PostgreSQL skips. Ruff, mypy (94 source files) and the secret scan passed in `make check`. `.venv/bin/python -m pytest -q -k "tc_010b or tc_010c"` exited 0 three times with 42 passed and zero skips each. `.venv/bin/python -m pytest -q -k "tc_010a or tc_007i or tc_004a"` exited 0 with 38 passed and 12 PostgreSQL skips. Both forbidden-pattern greps returned no matches (exit 1).
  - Worktree at `7cf301a`. `git status --porcelain --untracked-files=all` and `git diff --check` exited 0 with only allowed paths and the reviewer's lockfile change. The disposable PostgreSQL run remains for the independent reviewer. The Phase 1 gate remains pending independent review.
- **2026-12-06 · P01-T04.4 · DONE.** TC-010d is a documented evidence review. Admission is BLOCKED for both candidates because required evidence and written rights are missing. [D13 admission record](DATA_SOURCES.md#d13-admission-record--2026-12-06)
- **2026-12-06 · P01-T04.5 · BLOCKED.** D13 holds the external spot adapter and TC-010e. The project owner owns D13 and the data lead collects dated primary evidence for every missing item and written rights. An explicit owner decision reopening D13 is required before the adapter and TC-010e with permitted fixtures and mock credentials. Live verification requires a separate record. TC-010e was neither run nor counted as passed. No credentialed or live provider call was made in Phase 1. [D13 admission record](DATA_SOURCES.md#d13-admission-record--2026-12-06)

### Reviewer evidence X (P01-T04.3, P01-T04.4 and P01-T04.5, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit d34a42a)
- After `uv lock` (anyio 4.16.0, h11 0.16.0, httpcore 1.0.9, httpx 0.29.0 added) and `uv sync --frozen --extra postgres`. With `TRADING_ANALYSIS_TEST_POSTGRES_URL` unset: `make check` exit 0, 1280 passed, 347 skipped, every skip `BLOCKED: no disposable PostgreSQL instance`. Ruff lint and format, mypy (94 files) and the secret scan exit 0 with no baseline change. `pytest -q -k "tc_010b or tc_010c"`, three runs in a row: each exit 0 with 42 passed and 0 skipped.
- With the variable pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329: full `pytest -q -rs` exit 0 with 1627 passed and 0 skipped.
- The bounded transport was verified only against an in-process scripted transport. No socket was opened, no real host was contacted and no credential was used. It uses only the public HTTPX transport interface.
- TC-010d is a documented review: the D13 admission record marks missing evidence for both candidates and admission is BLOCKED. P01-T04.5 is BLOCKED under D13; TC-010e was not run and is not counted as passed.
- After the runs the cluster held no leftover schema, no table in `public` and no other client connection. The existing PostgreSQL service on port 5432 was never contacted.

### Reviewer evidence Y (remote CI run, P01-T01.4 and TC-004d, read by the reviewer on 2026-12-06 with the owner's explicit permission, read-only)
- The owner pushed the task branch themselves on 2026-12-06 at 08:45 +0700, up to commit b7b63b6 (the slice 16 state), and said so in chat. The delegated run did not push and has not pushed since. At the time of evidence Y the later commits were local. The later push placed `598d1ea` on `origin/master` (corrected 2026-12-07).
- That push started GitHub Actions run 47594692329 of workflow "CI" (event `push`, head b7b63b6). Overall conclusion: failure.
- Job `checks (3.12)`: success. Interpreter CPython 3.12.16. Every step succeeded, including the PostgreSQL 16 service container, `uv sync --frozen --extra postgres` and `make ci`. Lines from its log: Ruff "All checks passed!", "67 files already formatted", mypy "Success: no issues found in 67 source files", pytest "1342 passed in 49.65s" (no skip reported), migration check "560 passed, 782 deselected in 40.63s".
- Job `checks (3.13.9)`: failure at the step `actions/setup-python@v5`, before installation or any check. Log: "The version '3.13.9' with architecture 'x64' was not found for Ubuntu 26.04." The public runner manifest (`actions/python-versions`) publishes 3.13.9 for Ubuntu 22.04 and 24.04 only; for 26.04 the 3.13 series starts at 3.13.13. This is a runner-image defect in the workflow, not a failing test.
- What this verifies and what it does not: for commit b7b63b6 only, the remote run, the CI PostgreSQL service and the Python 3.12 leg are VERIFIED PASS. That run supplied no 3.13.9 check result. Both legs later passed at `598d1ea`, including the P1-D23 fix (corrected 2026-12-07). Local evidence on CPython 3.13.9 is unchanged.

- **2026-12-06 · P01-T04.6 · DONE on local evidence (slice 25 round 2).** macOS arm64, CPython 3.13.9, PostgreSQL variable unset. `make check` exit 0 (1299 passed, 362 skipped, Ruff, mypy on 97 files and tracked secret scan passed). `.venv/bin/python -m pytest -q -k "tc_010f or tc_011"` exit 0 (389 passed, 56 skipped). The standalone offline smoke exited 0 (1 passed), and the sync-first import-isolation selection exited 0 (13 passed, 10 skipped). Every skip was `BLOCKED: no disposable PostgreSQL instance`. The direct new-file secret scan and Git checks exited 0, with the baseline unchanged. Temporary console migration exited 0 and sync exited 4 with `PROVIDER_NOT_CONFIGURED` and no writes. The PostgreSQL connection probe to port 54329 exited 1 (`Operation not permitted`) before schema creation. The independent reviewer owns the full run and cleanup verification. Base `d34a42a` on `ai/delegate-20261205-2346`, only allowed paths, no staged changes. The runner fix awaited remote verification at slice 25. Both legs later passed at `598d1ea` (corrected 2026-12-07). Independent review is next under the Phase 1 authorization. Phase 2 requires separate owner approval.

### Reviewer evidence Z (final Phase 1 code state, observed by the reviewer on 2026-12-06, macOS arm64, CPython 3.13.9, commit 3abd749)

Whole-suite commands
- `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` -> exit 0. Ruff lint "All checks passed!", Ruff format "97 files already formatted", mypy "Success: no issues found in 97 source files", pytest 1299 passed and 362 skipped (every skip `BLOCKED: no disposable PostgreSQL instance`), secret scan clean with no baseline change.
- Full suite with `TRADING_ANALYSIS_TEST_POSTGRES_URL` pointing at the project's disposable PostgreSQL 16.4 cluster on 127.0.0.1:54329 (`.venv/bin/python -m pytest -q -rs`) -> exit 0, 1661 passed, 0 skipped.
- `make ci` with the same PostgreSQL URL (the command the CI workflow runs: checks, migration check, dependency audit) -> exit 0: 1661 passed; migration check 560 passed, 1101 deselected; pip-audit "No known vulnerabilities found" (the editable project itself is skipped by the tool). The audit needed network access to the public advisory service; nothing else used the network.
- `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make migration-check` -> exit 0, 330 passed, 230 skipped, 1101 deselected.
- `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make negative-control` -> exit 0: with the injected test `make check` failed as required (1 failed, 1299 passed, 362 skipped, "negative control: injected failure detected"); after removal it passed (1299 passed, 362 skipped, "negative control: clean run passed"); no leftover file.
- Installed console script run by hand in a scratch directory with SQLite and no grants file: `db migrate` exit 0; `data sync` for a registered synthetic series exit 4 `PROVIDER_NOT_CONFIGURED` with empty stdout; `data sync` with `--start` after `--end` exit 2 with usage only; `data import` for the same series exit 3 `UNAUTHORIZED: GRANT_MISSING`.
- After the runs the cluster held no leftover schema, no table in `public` and no other client connection. The existing PostgreSQL service on port 5432 was never contacted. `git status --porcelain --untracked-files=all` was empty at 3abd749.

Per test ID (`.venv/bin/python -m pytest -q -k "tc_<id>"`, real pytest exit codes; "S" = SQLite with the variable unset, "P" = the disposable PostgreSQL cluster; every S skip is a PostgreSQL-parametrized case, and the P run has zero skips)

| Test | S exit | S result | P exit | P result |
|---|---|---|---|---|
| TC-004a | 0 | 4 passed | 0 | 4 passed |
| TC-004b | 0 | 47 passed | 0 | 47 passed |
| TC-004c | 0 | 39 passed | 0 | 39 passed |
| TC-004d | 0 | 5 passed | 0 | 5 passed |
| TC-004e | 0 | 19 passed, 2 skipped | 0 | 21 passed |
| TC-005a | 0 | 40 passed, 13 skipped | 0 | 53 passed |
| TC-005b | 0 | 43 passed, 2 skipped | 0 | 45 passed |
| TC-006a | 0 | 9 passed, 6 skipped | 0 | 15 passed |
| TC-006b | 0 | 321 passed, 224 skipped | 0 | 545 passed |
| TC-007a | 0 | 32 passed | 0 | 32 passed |
| TC-007b | 0 | 36 passed | 0 | 36 passed |
| TC-007c | 0 | 31 passed | 0 | 31 passed |
| TC-007d | 0 | 10 passed, 1 skipped | 0 | 11 passed |
| TC-007e | 0 | 24 passed | 0 | 24 passed |
| TC-007f | 0 | 24 passed, 1 skipped | 0 | 25 passed |
| TC-007g | 0 | 25 passed | 0 | 25 passed |
| TC-007h | 0 | 11 passed, 9 skipped | 0 | 20 passed |
| TC-007i | 0 | 18 passed, 12 skipped | 0 | 30 passed |
| TC-008a | 0 | 23 passed, 3 skipped | 0 | 26 passed |
| TC-008b | 0 | 9 passed, 4 skipped | 0 | 13 passed |
| TC-008c | 0 | 37 passed, 2 skipped | 0 | 39 passed |
| TC-008d | 0 | 13 passed, 13 skipped | 0 | 26 passed |
| TC-008e | 0 | 9 passed, 9 skipped | 0 | 18 passed |
| TC-009a | 0 | 12 passed, 2 skipped | 0 | 14 passed |
| TC-009b | 0 | 12 passed, 2 skipped | 0 | 14 passed |
| TC-009c | 0 | 4 passed, 3 skipped | 0 | 7 passed |
| TC-009d | 0 | 3 passed, 3 skipped | 0 | 6 passed |
| TC-010a | 0 | 17 passed | 0 | 17 passed |
| TC-010b | 0 | 35 passed | 0 | 35 passed |
| TC-010c | 0 | 7 passed | 0 | 7 passed |
| TC-010d | 5 | no test selected | 5 | no test selected |
| TC-010e | 5 | no test selected | 5 | no test selected |
| TC-010f | 0 | 13 passed, 9 skipped | 0 | 22 passed |
| TC-011a | 0 | 184 passed, 38 skipped | 0 | 222 passed |
| TC-011b | 0 | 50 passed, 5 skipped | 0 | 55 passed |
| TC-011c | 0 | 163 passed, 7 skipped | 0 | 170 passed |

Notes on the table: a test name may carry more than one ID, so the rows overlap and do not sum to the suite total. TC-010d is a documented evidence review with no automated test (pytest exit 5 means nothing was selected); its result is the D13 admission record. TC-010e has no test because the adapter does not exist; it was not run and is not passed.

## Review P1-R1 and remediation · 2026-12-07

Phase 1 is **submitted for independent re-review**. P1-R1 reported 0 CRITICAL, 0 HIGH, 3 MEDIUM, 4 LOW and 7 INFORMATIONAL findings. **APPROVED WITH CONDITIONS** was the reviewer's recommendation. A different reviewer must inspect the changes and verification evidence. Phase 2 still requires separate owner authorization. [Independent review, §§5, 6 and 10](reviews/V1_PHASE_1_REVIEW_REPORT.md)

**Owner decisions 1–7**, stated by the owner in chat on 2026-12-07 (Asia/Bangkok).

1. Fix code and documentation for P1R-001 through P1R-003.
2. Permit the P1-R1 reviewer to read remote CI with read-only `gh`. The reviewer recorded successful runs 47668369495 and 47667259330. [Remote CI evidence](#p1-r1-remote-ci-evidence)
3. Acknowledge the remaining unverified items and defer them until before real data use. These are TLS, D13 primary evidence, two clean installs on the reviewer machine and real-data verification.
4. Commit the two review documents locally on `master` by explicit path. The resulting commit was `92d0c44`.
5. For P1R-005, shorten only the displayed `LATE_SESSION` summary. Preserve stored issues, P1-D09 and TC-007h.
6. For P1R-004, correct the sample file. A commit or preview with zero valid rows keeps exit 0 and prints the fixed warning.
7. Delegate implementation to Codex, with Claude as planner and acceptor.

**Assumptions A1–A7**, approved by the owner together with the plan on 2026-12-07.

- **A1.** P01-RW1 through P01-RW5 are Phase 1 rework within P01-T01 through P01-T04. P1-D24 through P1-D28 record the change.
- **A2.** Registry commands carry no market data. Their writes are confined to the three registry tables and use the existing services without a rights gate or audit record.
- **A3.** Use `GuardedMarketData.daily` and `.periods` for `data show`. Authorize `query` at `local_session` for a terminal or `local_file` for a pipe or redirect. Recheck authorization before writing.
- **A4.** The commands wrap existing services without a schema change, migration or new dependency.
- **A5.** Change existing test expectations only where a slice changes the exact stdout or stderr text. Preserve every assertion and its strength.
- **A6.** For final verification the acceptor runs SQLite and creates and deletes a disposable PostgreSQL 16.4 cluster at `127.0.0.1:54329`. Port 5432 is excluded.
- **A7.** C6 limits the work to synthetic data. Raw data files, the private quality report and the original Phase 0 review report are excluded from access.

### Remediation tasks

The original submission covered 24 child tasks, 36 TC/AC pairs and 23 implementation decision records. The remediation adds five tasks, five pairs and five decision records. The pairs below are defined before implementation. [Change record](DECISIONS.md) · [Acceptance checklist](ACCEPTANCE_CRITERIA.md) · [Traceability matrix](REQUIREMENTS_TRACEABILITY.md)

| Task | Deliverable | Findings | Test / acceptance | Status |
|---|---|---|---|---|
| P01-RW1 | Fixed error hints | P1R-001, P1R-003 | TC-011d / AC-011d | DONE |
| P01-RW2 | Registry commands | P1R-001 | TC-004f / AC-004f | DONE |
| P01-RW3 | Guarded `data show` | P1R-002 | TC-009e / AC-009e | DONE |
| P01-RW4 | Sample dates and import summary display | P1R-004, P1R-005 | TC-007j / AC-007j | DONE |
| P01-RW5 | README first-import walkthrough and corrected push and CI records | P1R-001, P1R-006 | TC-004g / AC-004g | DONE |

### P1-R1 remote CI evidence

On 2026-12-07 the P1-R1 reviewer used `gh run list` and `gh run view` read-only with the owner's permission. The reviewer made no push or rerun and did not open logs. [Review appendix §10](reviews/V1_PHASE_1_REVIEW_REPORT.md)

| Run | Head and event | Reviewer observation |
|---|---|---|
| 47668369495 | `push` to `master`, head `598d1ea8ed79e672a399d237e0b2917cbe6641a7` | Created 2026-12-06T15:40:35Z, completed 2026-12-06T15:43:31Z, conclusion `success`. Jobs `checks (3.13.9)` and `checks (3.12)` and every step in both jobs succeeded, including `uv sync --frozen --extra postgres` and `make ci`. |
| 47667259330 | `ai/delegate-20261205-2346`, same head | Conclusion `success`. |

This supersedes the earlier remote-verification limit for the P1-D23 runner. Per-job test counts and individual pip-audit output lines remain unverified.

**Git state at the start of this run.** The worktree was clean on `ai/delegate-20261207-0626`, with local `master` at the same commit, `92d0c44`. That commit contains the two review documents committed locally on the owner's instruction and has not been pushed. The local `origin/master` reference points to `598d1ea`.

**P1R-006 timestamp correction, 2026-12-07.** The review's §5 gives 2026-12-06 15:54 +0700 for the push to `origin/master`. The local `git reflog show --date=iso origin/master` records `598d1ea update by push` at **22:40:33 +0700** that day. The task branch reflog records creation of the commit at **15:54:00 +0700**. The authorization record for that push is still missing. The earlier open authorization item for the 2026-12-05 baseline push also remains with the owner.

### Slice 01 author checks and handoff · 2026-12-07

`env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` exited 0. Ruff lint and format, mypy and the tracked secret scan passed. Pytest reported 1,299 passed and 362 skipped with the disposable PostgreSQL URL unset. These results cover the existing suite. The five remediation pairs await implementation.

The decision, CI-run and acceptance-ID greps exited 0. The approval-claim grep returned no matches (exit 1, expected). `git diff --check` and `git status --porcelain` exited 0. The worktree on `ai/delegate-20261207-0626` has nine modified documentation files and nothing staged. The next action is independent inspection of this documentation diff and repetition of the slice acceptance commands. All five remediation tasks remain IN_PROGRESS.

### Remediation evidence and handoff · 2026-12-07

Slice 01 (`8cc7c21`) recorded the scope, acceptance pairs and corrected push and CI evidence. The implementer ran each selection below on the slice 06 worktree with `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL .venv/bin/python -m pytest -q -k SELECTOR`. Each command exited 0. Skips were disposable PostgreSQL cases.

| Task | Implementation commit | Selector | Passed | Skipped | Deselected |
| --- | --- | --- | ---: | ---: | ---: |
| P01-RW1 · fixed hints | `9ec9520` | `tc_011d` | 15 | 4 | 1831 |
| P01-RW2 · registry | `d0b0699` | `tc_004f` | 37 | 37 | 1776 |
| P01-RW3 · bar display | `34b8129` | `tc_009e` | 44 | 35 | 1771 |
| P01-RW4 · sample and summary | `e203d0b` | `tc_007j` | 8 | 8 | 1834 |
| P01-RW5 · README and closing records | this slice (uncommitted) | `tc_004g` | 1 | 0 | 1849 |

**Implementer, SQLite, macOS arm64, CPython 3.13.9.** `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` exited 0 with 1404 passed and 446 skipped. Ruff lint, formatting on 105 files, mypy on 105 files and the tracked secret scan passed. The combined command `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL .venv/bin/python -m pytest -q -k "tc_004f or tc_004g or tc_007j or tc_009e or tc_011d"` exited 0 with 105 passed, 84 skipped and 1661 deselected. In an empty directory outside the checkout, the installed console script inserted all seven sample rows, then printed seven daily, two weekly and two monthly bars. The README examples matched all printed fields after substituting the documented UUID and hash placeholders.

**Measured by Claude, planner and acceptor of this run, at `e203d0b` on 2026-12-07, macOS arm64, CPython 3.13.9.** The acceptor reported that `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` exited 0 with 1403 passed and 446 skipped. Ruff lint, formatting on 104 files, mypy on 104 files and the tracked secret scan passed. With `TRADING_ANALYSIS_TEST_POSTGRES_URL` pointing to the disposable PostgreSQL 16.4 cluster the acceptor created on `127.0.0.1:54329`, the full suite exited 0 with 1849 passed and 0 skipped. The acceptor never contacted port 5432. The acceptor will repeat both runs on this slice's final commit and report those results to the owner. Those measurements are pending.

**Verification limits.** PostgreSQL was unverified in the implementer sandbox. Owner decision 3 defers TLS, D13 primary evidence, two clean installs on the reviewer machine and real-data verification until before real data use. The `make ci` dependency audit needs network access and was not run in this remediation. Remote CI for these commits remains unverified. Nothing was pushed.

**Git state.** Branch `ai/delegate-20261207-0626`, HEAD `e203d0b`, local `origin/master` at `598d1ea`. Modified paths were `README.md`, `docs/SECURITY.md`, `docs/PROGRESS.md`, `docs/DEVELOPMENT_PLAN.md`, `docs/REQUIREMENTS_TRACEABILITY.md`, `docs/PHASE_1_SUMMARY.md`, `docs/PHASE_1_VERIFICATION_REPORT.md` and `docs/RISK_REGISTER.md`. The new untracked file was `tests/regression/test_readme_walkthrough.py`. Nothing was staged.

**Gate and independence.** Phase 1 is submitted for independent re-review. Approver evidence is absent. Phase 1 is not approved and G1 has not been reached. The acceptor belongs to the model family that wrote the earlier Phase 1 code, and P1-R1 was written in the same session. These measurements do not constitute independent review. The earliest permitted gate action is independent re-review of `92d0c44..HEAD` by a different reviewer once this slice is committed, followed by the owner's explicit decision. Phase 2 requires separate owner authorization.

### Final acceptor measurements, merge and push record · 2026-12-07

**Measured by Claude, planner and acceptor of this run, at `6e5af5b` on 2026-12-07, macOS arm64, CPython 3.13.9.** These are the measurements the previous record left pending. `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` exited 0 with 1404 passed and 446 skipped. Ruff lint, formatting on 105 files, mypy on 105 files and the tracked secret scan passed. With `TRADING_ANALYSIS_TEST_POSTGRES_URL` pointing to a disposable PostgreSQL 16.4 cluster on `127.0.0.1:54329`, `make check` exited 0 with 1850 passed and 0 skipped. `make migration-check` passed 560 cases on each engine. `make negative-control` detected the injected failure (1 failed, 1404 passed) and the clean run passed. The acceptor followed the README "First import" section by hand with the installed console script in an empty directory outside the checkout. Every command exited 0 and the outputs matched the README. The cluster was stopped and its data directory deleted. Port 5432 was never contacted. These measurements are not independent review.

**Merge, on the owner's instruction.** The owner wrote in chat on 2026-12-07 “merge ทุก branch เข้า main”. The repository's main branch is `master`. Claude fast-forwarded local `master` from `92d0c44` to `6e5af5b` at 13:15:18 +0700 with `git merge --ff-only ai/delegate-20261207-0626`. There was no merge commit and no conflict. `ai/delegate-20261205-2346` (`598d1ea`) was already contained in `master`. No branch remained unmerged.

**Pushes.** The local reflog records `update by push` at `6e5af5b` for `origin/ai/delegate-20261207-0626` at 13:09:03 +0700 and for `origin/master` at 13:30:09 +0700 on 2026-12-07. Claude did not run either push and holds no record of who did. That record stays with the owner. The owner then wrote in chat “บันทึกแล้ว commit และ push master”. On that instruction Claude added this record and committed it on `master` by explicit path. The session's permission settings denied Claude's `git push origin master`, so the push of this record is left to the owner. This supersedes the earlier statement that nothing was pushed.

**Still open with the owner.** The authorization records for the `598d1ea` push and for the 2026-12-05 baseline push remain missing. Remote CI for `6e5af5b` and for the commit that adds this record was not read.

**Gate.** The merge and the pushes are not an approval. Phase 1 remains submitted for independent re-review. Approver evidence is absent, Phase 1 is not approved and G1 has not been reached. The earliest permitted gate action is independent re-review of `92d0c44..6e5af5b` by a different reviewer, followed by the owner's explicit decision. Phase 2 requires separate owner authorization.

## Phase 1 exit audit and remediation of V1-G1-001 to V1-G1-005 · 2026-12-07

The independent Phase 1 exit audit at `7cc500d` recommended **REJECTED** and rated Phase 2 **NOT_READY**. It reported three HIGH findings (V1-G1-001 to V1-G1-003), one MEDIUM (V1-G1-004) and one LOW (V1-G1-005). The audit, its checklist and the readiness report are preserved unchanged. [Audit](reviews/V1_GATE_1_AUDIT_REPORT.md) · [Gate checklist](reviews/V1_GATE_1_CHECKLIST.md) · [Phase 2 readiness](reviews/V1_PHASE_2_READINESS_REPORT.md)

**Owner authorization**, written by the owner in chat on 2026-12-07 (Asia/Bangkok) and recorded verbatim before any code change.

> ผมเป็นเจ้าของโครงการและอนุมัติให้แก้ V1-G1-001 ถึง V1-G1-005 ภายใน Phase 1 รวมถึงเพิ่ม regression tests และปรับเอกสารที่เกี่ยวข้อง ให้ลงมือแก้ ทดสอบ และส่งหลักฐานสำหรับ independent re-review การอนุมัตินี้ไม่ครอบคลุมการเริ่ม Phase 2 การใช้ข้อมูลตลาดจริง การเชื่อมต่อผู้ให้บริการจริง หรือการ commit/push

**Scope.** Correct the five findings inside Phase 1, add permanent regression tests, update the affected documents, run the checks on both stores and submit the evidence for independent re-review. The finding IDs stay as issued so each result traces back to the audit.

**Limits stated by the owner in the same message.**

- No Phase 2 work, no real market data, no real provider connection, no commit and no push.
- Synthetic data and disposable stores only. For PostgreSQL create this run's own cluster on `127.0.0.1:54329`, confirm `data_directory` before use, then stop and delete only that cluster. Port 5432, `data/raw`, real databases and the documents restricted under C6/A7 are excluded.
- Each HIGH finding needs a permanent regression test that fails on the unfixed code because of the defect, then passes on SQLite and PostgreSQL. Expected values come from the audit's cases, never from the production code's output.
- Sealed history is never overwritten. A material change to schema, contract, rights or methodology goes to the owner as an old/new proposal first.
- V1-G1-004 stores the source percentage only where the existing policy permits it and never widens rights. If the contract cannot express that permission, record the options and ask the owner about that point alone.
- No self-approval, no gate closure. The run ends at “ready for independent re-review”.

**Git state at the start of this run.** `master` at `7cc500db72adbe1401f038d19785ba11d06d69d8`, equal to the audited revision. The worktree held the auditor's four uncommitted paths: one added index row in `docs/REVIEW_REPORT.md` and the three new audit documents under `docs/reviews/`. No other tracked or untracked change existed, so every finding applies to the current HEAD as audited. Those four paths belong to the auditor and stay as found.

### Audit remediation tasks

The five tasks sit inside the existing milestones P01-T02 and P01-T04. Their acceptance pairs were defined on 2026-12-07 before implementation. DONE records the author's evidence on both stores and awaits independent re-review. `TC-007l` is skipped because it reads like `TC-0071`. [Acceptance checklist](ACCEPTANCE_CRITERIA.md) · [Change record P1-D29 to P1-D33](DECISIONS.md) · [Traceability matrix](REQUIREMENTS_TRACEABILITY.md)

| Task | Finding | Deliverable | Test / acceptance | Status |
|---|---|---|---|---|
| P01-RW6 | V1-G1-001 | Later-row confirmation bound to rows accepted by revision planning at the same generation | TC-007k / AC-007k | DONE |
| P01-RW7 | V1-G1-002 | One receipt instant from validation through storage and publication | TC-008f / AC-008f | DONE |
| P01-RW8 | V1-G1-003 | Paginated provider reads bound to one source edition | TC-010g / AC-010g | DONE |
| P01-RW9 | V1-G1-004 | Source change percentage kept in private receipt evidence where the CSV profile permits | TC-007m / AC-007m | DONE |
| P01-RW10 | V1-G1-005 | Current status of the five P1-R1 additions in the acceptance checklist | Documentary check under TC-003 / AC-003 | DONE |

### Audit remediation evidence and handoff · 2026-12-07

**Status: submitted for independent re-review.** The [remediation handoff](PHASE_1_AUDIT_REMEDIATION_HANDOFF.md) gives each finding's root cause, changed files, before and after results, residual risk and the effect on earlier sealed history. Decisions P1-D29 to P1-D33 record old and new behaviour. No schema, migration, dependency, hash envelope or methodology changed.

**Measured by Claude, author of this remediation, on 2026-12-07, macOS arm64, CPython 3.13.9, worktree on `7cc500d`.** PostgreSQL results use a 16.4 cluster created for this run on `127.0.0.1:54329`. `SHOW data_directory` returned the run's temporary directory before first use. Port 5432 was never contacted. All inputs were synthetic.

| Check | SQLite only | SQLite and PostgreSQL |
|---|---|---|
| New cases on the audited source `7cc500d` (`git archive` tree first on `PYTHONPATH`) | – | exit 1, 21 failed, 7 passed. The failures reproduce V1-G1-001 to V1-G1-004 on both stores. The passes are the controls |
| `make check` | exit 0, 1424 passed, 458 skipped | exit 0, 1882 passed, 0 skipped |
| `make migration-check` | exit 0, 330 passed, 230 skipped | exit 0, 560 passed |
| `-k tc_007k` · `tc_007m` · `tc_008f` · `tc_010g` | 4 · 3 · 3 · 7 passed, 3 skipped each | 7 · 6 · 6 · 10 passed |
| `make negative-control` | exit 0, injected failure detected, clean run passed | not run |
| `make audit` | exit 0, no known vulnerabilities | – |

Ruff lint, formatting on 106 files, mypy on 106 files and the tracked secret scan passed inside `make check`. A direct `detect-secrets-hook` run over every changed and new path exited 0. Every skip is `BLOCKED: no disposable PostgreSQL instance`.

**Remaining issues.** Four points await the owner: the permission reading for V1-G1-004, the optional evidence version 2, the error code for a changed edition and the Phase 1 decision itself. Remote CI for these changes, local Python 3.12, real data and live providers remain unverified. Earlier receipts written by the audited code are not rewritten. The handoff gives read-only rules to identify affected ones.

**Git state at submission.** `master` at `7cc500d` with nothing staged, committed or pushed. Six source files, two existing unit test files and eleven documents were modified. `tests/regression/test_gate1_audit.py` and `docs/PHASE_1_AUDIT_REMEDIATION_HANDOFF.md` were new. The auditor's four uncommitted paths were as found. The disposable PostgreSQL cluster was stopped and its data directory deleted.

**Commit, on the owner's instruction.** After the submission summary the owner wrote in chat on 2026-12-07 “commit”. This supersedes the no-commit limit above for these changes. The no-push limit stands. The instruction named no scope or branch. Claude's reading was the whole worktree, on a new branch because `master` is the default branch. Claude created `claude/gate1-audit-remediation` from `master` at `7cc500d` and made two local commits, staging explicit paths only.

1. The auditor's four paths with their bytes unchanged: the three audit documents under `docs/reviews/` and the index row in `docs/REVIEW_REPORT.md`. They are kept apart because the auditor wrote them and the remediation documents link to them.
2. This remediation, including this record.

`master` stays at `7cc500d`. Nothing was pushed or merged, and either commit can be dropped before any push. The three restricted paths stayed ignored and untracked. Before committing, `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` exited 0 with 1424 passed and 458 skipped. The PostgreSQL cluster had already been deleted. The source and test files are byte-identical to those of the two-store measurement above, and only documents changed after it.

**Merge, on the owner's instruction.** The owner then wrote in chat on 2026-12-07 “merge”. Claude fast-forwarded local `master` from `7cc500d` to `a1e6143` at 18:42:13 +0700 with `git merge --ff-only claude/gate1-audit-remediation`. There was no merge commit and no conflict. `master` now holds the two commits recorded above: `80d85cb` with the auditor's documents and `a1e6143` with this remediation. No other branch was unmerged. On merged `master`, `env -u TRADING_ANALYSIS_TEST_POSTGRES_URL make check` exited 0 with 1424 passed and 458 skipped. PostgreSQL was not rerun after the merge. Local `origin/master` stays at `7cc500d` and nothing was pushed. This supersedes the statements above that `master` stays at `7cc500d` and that nothing was merged. The owner then wrote “commit”, and Claude committed this merge record on `master` by explicit path. Nothing was pushed.

**Pushes, correction.** The commit and merge records above say that nothing was pushed. The local reflog shows otherwise. It records `update by push` for `origin/claude/gate1-audit-remediation` at `a1e6143` at 18:41:30 +0700, for `origin/master` at `a1e6143` at 18:42:28 +0700, fifteen seconds after the fast-forward, and for `origin/master` at `c681331`, the merge record, at 18:44:14 +0700. Claude ran no push in this run, wrote both records from a check made before the pushes appeared, and holds no record of who made them. That record stays with the owner. The owner's authorization excluded pushes and no later instruction to Claude named one. Remote CI for these commits was not read. This supersedes every statement in this section and in the remediation handoff that nothing was pushed.

**Gate and independence.** This is the author's submission. It is not a review and approves nothing. The same model family planned, accepted and reviewed earlier Phase 1 work. Approver evidence is absent, Phase 1 is not approved and G1 has not been reached. A commit or a merge is not an approval. The earliest permitted action is independent re-review of `7cc500d..a1e6143`, on `master` and on `claude/gate1-audit-remediation`, by a different reviewer, followed by the owner's explicit decision. Phase 2 requires separate owner authorization and the C7 and D07 dispositions.

### Re-review R2 and correction of R2-001 · 2026-12-07

**Independent re-review R2.** Codex, who wrote the exit audit and none of the remediation, re-reviewed `a1e6143` with the same code on `c681331`. The recommendation is **APPROVED_WITH_CONDITIONS** for the Phase 1 exit within the authorized synthetic scope, with Phase 2 **NOT_READY**. It is a recommendation. The owner's Phase 1 decision is not recorded. [R2 report](reviews/V1_GATE_1_RE_REVIEW_R2.md)

| Finding | Status after R2 |
|---|---|
| V1-G1-001, V1-G1-002, V1-G1-003 · HIGH | Resolved for new batches |
| V1-G1-004 · MEDIUM | Technical verification passed, owner disposition pending. The owner decides whether the CSV profile switch permits keeping the source change percentage |
| V1-G1-005 · LOW | Resolved |
| R2-001 · MEDIUM · new | The handoff's third recovery rule told an operator to supersede an unverified receipt with a fresh sync. Documentation corrected in this entry, reviewer confirmation pending |

**Owner instruction**, pasted by the owner in chat on 2026-12-07. Scope: correct R2-001 in Phase 1 documents only, keep the pending work in the working tree, record the correction here, and change no production code, sealed history or reviewer report. No staging, commit, push or Phase 2. On the lower findings the instruction reads:

> คง V1-G1-004 เป็น “technical verification passed, owner disposition pending” ให้เจ้าของตัดสินเรื่องสิทธิ์เก็บ Change % ส่วน evidence v1 และ exit code 2 คงตามสัญญาปัจจุบัน

Evidence version 1 with the optional `change_percent` key and exit code 2 for a changed source edition therefore stay as the current contract. P1-D32 and P1-D33 are unchanged.

**Correction.** Only the [remediation handoff](PHASE_1_AUDIT_REMEDIATION_HANDOFF.md#effect-on-earlier-sealed-history) and this ledger changed. No acceptance pair is added: the correction is documentary and R2 names its three-generation case as the acceptance example.

- Rule 3 no longer says to supersede an unverified receipt with a fresh sync. It states that a sync carries no correction authority, that a changed price on a final bar is rejected with `FINAL_VALUE_CONFLICT`, and that the sync still issues a receipt and a generation. A new generation, receipt or matching checksum is therefore insufficient for using those prices.
- Without an authoritative edition, the receipt and the cutoffs and watermarks from its generation onward are recorded as unverified and the sessions are left out of calculations.
- With a verified edition and correction authority, the existing correction is used with the stored revision named as predecessor, then row dispositions, revision IDs and prices read back are checked, including replay of the earlier view.
- The same section's replay row said an import with new evidence corrects an affected bar. It now says that changing a final bar needs explicit correction authority. Three open-decision lines carry the status above.

**Document check against the reviewer's example.** Each element was compared with the corrected text.

| Element confirmed by the reviewer on both stores | Handoff statement | Author's reproduction on SQLite |
|---|---|---|
| Generation 1 holds mixed closes (20, 25) | Example row 1 | (20, 25). Thursday final by LATER_ROW, Friday partial |
| Generation 2 syncs the verified (21, 25) edition. Thursday is rejected with `FINAL_VALUE_CONFLICT`, Friday is UNCHANGED and reads stay (20, 25) | Example row 2 and the recovery paragraph | Same dispositions. Receipt `WITH_ISSUES`, valid 1, rejected 1. Latest read (20, 25) |
| A correction naming the predecessor gives generation 3 with (21, 25) | Step 3, step 4 and example row 3 | Thursday UPDATED as revision 2 with `previous_id` equal to the named revision. Friday UNCHANGED on its first revision. Latest read (21, 25) |
| The earlier watermark or cutoff still returns (20, 25) | Step 4 and the sentence after the example | Watermark 1, watermark 2 and the original cutoff each return (20, 25) |
| Without source evidence the receipt and cutoffs stay unverified and out of calculations | First recovery bullet | Not a runnable case |

The author's reproduction used a temporary SQLite file outside the repository and synthetic values. The archived `7cc500d` source, first on the import path, wrote generation 1. This worktree wrote generations 2 and 3. The author did not rerun PostgreSQL: the two-store confirmation is the reviewer's. The script was temporary and is not in the repository.

**Limits found while checking.** A correction import records the named predecessor and does not compare it: a preview with a wrong predecessor on a source row still planned UPDATED. Only the administrative correction rejects a mismatch. The console's `--correction` option carries no predecessor and Phase 1 has no administrative command. The handoff states these limits and makes the `previous_id` check part of the procedure. No code was changed.

**Checks.** `git diff --stat` shows this correction in two paths, `docs/PHASE_1_AUDIT_REMEDIATION_HANDOFF.md` and `docs/PROGRESS.md`. No file under `src/`, `tests/` or `alembic/` differs from `c681331`. The reviewer's report and the review register have the SHA-256 values they had before the correction, `a7ec2539…cf7470cb` and `02dc2112…78623b5f`. Local links in both changed documents resolve. No test was run, because no code or test changed.

**Git state.** `master` at `c681331`, equal to local `origin/master`. Nothing staged, committed or pushed by this correction. The working tree holds the author's uncommitted edits to the handoff and this ledger, including the earlier push correction, and the reviewer's two uncommitted paths: the R2 report and its row in `docs/REVIEW_REPORT.md`.

**Gate.** R2 is a recommendation and this correction is the author's. Neither approves Phase 1. Approver evidence is absent. The earliest permitted action is the owner's Phase 1 disposition on the R2 evidence, with reviewer confirmation of this R2-001 correction and the owner's V1-G1-004 disposition still open. Phase 2 requires separate owner authorization and the C7 and D07 dispositions.

### Follow-up R3 and second correction of R2-001 · 2026-12-07

**Independent follow-up R3.** The reviewer inspected the working-tree handoff and this ledger on `c681331` and kept **R2-001 open, MEDIUM**. The three-generation description is correct when Friday stays partial. Two instructions still led to a wrong acceptance decision. The Phase 1 recommendation stays APPROVED_WITH_CONDITIONS within C6 and Phase 2 stays NOT_READY. [R3 report](reviews/V1_GATE_1_RE_REVIEW_R3.md)

**Owner instruction**, pasted by the owner in chat on 2026-12-07. Correct the documents to close R2-001 under R3, editing only the handoff and this ledger. Keep the pending working-tree work. Change no code, reviewer report or sealed history. No staging, commit, push or Phase 2. Keep V1-G1-004 as “technical verification passed, owner disposition pending”. The owner also asked for an agent team to test the corrected text.

**Correction in the [remediation handoff](PHASE_1_AUDIT_REMEDIATION_HANDOFF.md#effect-on-earlier-sealed-history).**

| R3 point and owner item | Earlier text | Corrected text |
|---|---|---|
| Rule 3 and recovery step 1 · item 1 | Equality showed that the receipt read the edition alone. Step 1 ended with “nothing further is needed” | Equality shows only that the input bars hashed for the range agree. It shows neither a single file nor the acceptance of any row. Dispositions, revision IDs, finality and read-back at the watermark are checked in every case |
| Recovery step 4 and the example · item 2 | Every other row had to be UNCHANGED | Each row is checked against the outcome its own evidence predicts. The example keeps Friday UNCHANGED while it is still partial and adds the outcome where a trusted capture makes it final and UPDATED. Both read (21, 25) at generation 3 and (20, 25) at watermarks 1 and 2 |
| CSV correction · item 3 | The named predecessor was checked only after the write | Preview and note the generation, read the stored revision ID at that generation and compare it with the intended predecessor, commit with `expected_generation`, then check `previous_id`. The statement that the console's `--correction` carries no predecessor stays |

The corrected text also says that the hashed bars include the adapter's calendar partial flag, so a checksum is rebuilt as of the receipt's instant, and that a REJECTED row leaves its session unverified. R3 did not ask for these two sentences.

**Status.** R2-001: documentation corrected, reviewer confirmation pending. The author does not close it. V1-G1-004: technical verification passed, owner disposition pending. Evidence version 1 and exit code 2 stay as the current contract. The V1-G1-004 status here follows the instruction above and was written before the next subsection, which another session added at 19:51:03 +0700. See the concurrent-edit note in the [agent team test record](#agent-team-test-of-the-r2-001-correction--2026-12-07).

### V1-G1-004 owner decision on Change Percent

**2026-12-07 · V1-G1-004 resolved for synthetic Phase 1 imports under C6.** The project owner replied “ได้” followed by “สำหรับ change %” in this chat when asked whether the CSV profile should control retention once import and storage are permitted. With those permissions in place, `keep_change_percent=true` permits retaining supplied source percentages in private receipt evidence for audit. With the switch disabled, the importer omits the field. Real-source retention requires separate written rights for that source. The independent R2 review verified both settings under TC-007m. [Decision P1-D33](DECISIONS.md) · [R2 evidence](reviews/V1_GATE_1_RE_REVIEW_R2.md)

### Agent team test of the R2-001 correction · 2026-12-07

At the owner's request, four subagents of the remediation author tested the corrected handoff text after the edit. They belong to the author's model family and were briefed by the author, so their results are author evidence and not independent review. Each agent could only read the repository and wrote under the session's temporary directory. All data were synthetic. PostgreSQL ran on a 16.4 cluster created for this test on `127.0.0.1:54329`. `SHOW data_directory` returned the test directory before use and port 5432 was not contacted. Generation 1 of every store was written by the archived `7cc500d` source, placed first on the import path, and the later generations by this worktree.

| Agent | Scope | Result |
|---|---|---|
| SQLite | Rule 3, the recovery steps and both generation 3 outcomes through the services | 9 of 9 items passed |
| PostgreSQL | The same items with separately written scripts in its own schemas | 9 of 9 items passed. Its schemas were dropped afterwards |
| Console | The step 3 guard, the stale case, option syntax and stored facts, through the console command on SQLite | 8 of 8 steps passed on behaviour |
| Suite and documents | Regression, scope, links and the text against the R3 criteria | `make check` exit 0 with 1424 passed and 458 skipped on SQLite, and 1882 passed with 0 skipped on both stores. `make migration-check` 330 passed and 230 skipped, then 560 passed. `tc_007k`, `tc_007m`, `tc_008f` and `tc_010g` gave 7, 6, 6 and 10 passed on both stores. Both R3 required edits, its predecessor paragraphs and its closure criteria were judged met on the text |

**Observed on both stores.**

- Generation 1 stores (20, 25) with Thursday final by LATER_ROW and Friday partial. Its checksum equals that of an edition C (20, 25) that was never read, and differs from editions A and B.
- Generation 2 rejects Thursday with `FINAL_VALUE_CONFLICT` and leaves Friday UNCHANGED. The receipt is `WITH_ISSUES` with valid 1 and rejected 1 and carries edition B's checksum. The latest read and the read at watermark 2 return (20, 25).
- Generation 3 with Friday still partial: Thursday UPDATED as revision 2 with `previous_id` equal to its generation 1 revision, Friday UNCHANGED on its first revision. With a trusted capture at or after Friday's finality boundary: both rows UPDATED and Friday final at 25. Both outcomes read (21, 25), and watermark 1, watermark 2 and the original cutoff read (20, 25).
- The guard works: the preview reports the generation, the pinned daily read returns the stored revision ID, and the commit with `expected_generation` succeeds. After an intervening batch the commit is refused and every table count and the series generation are unchanged.
- A correction import with a wrong named predecessor is planned UPDATED and stores the wrong value in `authority.corrections`. An administrative correction with a wrong predecessor has its row rejected with `PREDECESSOR_MISMATCH`.

**Refinements made after the tests.** No tested statement was contradicted by the code. The agents found wording that was imprecise or incomplete, and the handoff now says the following.

- The calendar partial flag is set at the adapter's reading when it loads the file, at or just before `imported_at`. A receipt taken across a finality boundary can show a false mismatch, which errs toward unverified.
- A matching receipt is still unverified until the checks pass, and the handoff states when a session passes. Unverified applies per session and watermark.
- A trusted capture finalizes a stored partial only at or after the session's finality boundary, its close plus grace.
- A stale commit raises the rule `STALE_PREVIEW` in the service. The console prints `INVALID_INPUT: The series generation has changed since preview` with exit 2.
- A request identical to a committed one is replayed whatever `expected_generation` says, so a correction must be a new request. A sync whose bars hash to an earlier receipt's checksum is likewise a replay.
- Step 2 covers every disposition, and a session without correction authority stays unverified.
- The intended predecessor and each row's expected outcome are fixed before the preview.
- An administrative `PREDECESSOR_MISMATCH` still commits a receipt and a generation and uses up its authorization reference.
- The console prints counts and issue lines only. Per-row dispositions, evidence kinds and `previous_id` are read from the store. `data sync` has no preview.
- The example's reads include partial bars. Rule 3 needs the operator's record of the adapter, which is not a stored fact.

**Concurrent edit.** At 19:51:03 +0700, while the agents were running, another session wrote `docs/DECISIONS.md`, this ledger and the handoff. It added the subsection “V1-G1-004 owner decision on Change Percent” above, changed one line of P1-D33 and replaced the first open-decision line of the handoff. This author made none of those edits, did not witness the owner reply they cite and left them as written. The pending V1-G1-004 status in the two entries before that subsection follows the instructions given to this author and predates it. The owner settles which record stands. The R2-001 text was not touched by that edit.

**Checks after the refinements.** Local links in the handoff and this ledger resolve. This author's changes are confined to those two documents. No file under `src/`, `tests/` or `alembic/` differs from `c681331`. The reviewer's R2 report, R3 report and review register keep their SHA-256 values, beginning `a7ec2539`, `ebfa1207` and `168eaf6a`. Nothing is staged. The test cluster was stopped and its data directory deleted.

**Git state.** `master` at `c681331`, equal to local `origin/master`. Nothing staged, committed or pushed in this correction. The working tree holds this author's uncommitted edits to the handoff and this ledger, the other session's edits to `docs/DECISIONS.md`, the handoff and this ledger, and the reviewer's three uncommitted paths.

**Gate.** R2-001: documentation corrected and tested by the author's agents, reviewer confirmation pending. The author does not close it. Nothing here approves Phase 1. The earliest permitted action is independent confirmation of the R2-001 correction, then the owner's Phase 1 disposition. Phase 2 requires separate owner authorization and the C7 and D07 dispositions.

### Independent confirmation R4 · 2026-12-07

Codex independently verified the revised recovery procedure and closed R2-001. The two-store `make check` passed all 1,882 tests and the separate focused run passed all 18 cases. The [owner's Change Percent decision](#v1-g1-004-owner-decision-on-change-percent) is the current disposition for V1-G1-004. The earlier pending entries record its status before the owner replied. The reviewer recommendation is APPROVED_WITH_CONDITIONS within C6. The next gate decision belongs to the owner for Phase 1 exit. C7, D07 and separate authorization still govern Phase 2. [R4 report](reviews/V1_GATE_1_RE_REVIEW_R4.md)

**Pre-commit review · 2026-12-07.** The owner asked for another review and a commit if it passed. At `67a4450` on `master`, the source, tests and migrations matched the R4 baseline and the handoff matched the SHA-256 recorded in R4. Codex reran `make check` (1,882 passed) and the focused R4 cases (18 passed) on SQLite and a disposable PostgreSQL 16.4 cluster, with zero skips. The seven Phase 1 documentation files passed the link and secret checks. The owner's instruction covers this local documentation commit. Phase 1 exit awaits the owner's separate decision.

## Pre-P02 D07 owner selections

**2026-12-08 · Owner choices O1–O8 recorded.** On 2026-12-07 the owner selected **“ตามที่แนะนำ”** in the proposal session and assigned the central record to **“session หลัก”**. Commit `67a4450` contains the source response, M2 proposal and C7 acceptance slice. [Full D07 decision](DECISIONS.md#d07-owner-selections-for-m2) · [Source response](PHASE_2_METHOD_DECISIONS.md#owner-response--2026-12-07)

- **O1–O3.** Restart after a missing expected session. Use anchor replacement option B with `COMPLETED` as the sixth state under PLAN §10.4. Apply no age limit to the active grid.
- **O4–O5.** Keep the documented windows and use the available zone term for F when there is no setup. STRONG requires same-direction structure. ADX is a qualifier.
- **O6–O7.** Label a 2 × ATR projection for one missing bound. Use 20, 60 and 60 daily sessions by daily, weekly and monthly origin. The default minimum target distance is 0.5 × daily ATR14 at confirmation.
- **O8.** The trend-class availability pass mark is 100% where S, A and M are available. Setup-slot bounds remain unapproved pending independent remeasurement.

**Next gate action.** An independent reviewer checks the revised methods, recomputes the fixtures and setup-slot measurements, and assesses the eleven technical defaults. C7 remains open. Phase 1 exit awaits the owner's decision and Phase 2 implementation requires separate authorization.

**Independent C7 review · 2026-12-08.** Ten synthetic daily medium walks passed the proposed O8 bounds. The review identified an invalid negative-price tail in the mirrored fixture, a spacing qualification for B2 and an outstanding CI-versus-design disposition for P0-TEST-001. Phase 2 remains NOT_READY. [Measurements and remaining approvals](reviews/V1_PRE_P02_C7_M2_REVIEW.md)

**Independent C7 re-review · 2026-12-08.** Codex verified all 59 TC/AC mappings, the revised mirror, B2 and the larger-leg/tie branches. All ten daily O8 paths passed again. The recorded daily bounds and look-ahead CI schedule resolve the earlier pending decisions. Two acceptance corrections remain for zone role on a wick touch and output manifest identity. Review calculations used synthetic inputs on the uncommitted documentation at `70be814`. The index is empty. Phase 1 exit and a separate Phase 2 scope await the owner after the applicable review gates. [Results and closure criteria](reviews/V1_PRE_P02_C7_M2_REVIEW_R2.md)

**Pre-P02 C7 closed · 2026-12-08.** The owner requested closure and a local commit conditional on independent approval. A separate Codex reviewer returned APPROVED after verifying the zone boundary, manifest identity on replay, the D07 record of O2 and all 59 mapped acceptance pairs. All eleven M2 defaults are accepted for design. The reviewed inputs were on `70be814`. The local commit contains documentation and review evidence. The D07 schedule requires CI at each delivered task and in full at Phase 2 exit. Phase 1 exit and separate authorization for a defined Phase 2 scope await the owner. C6 and the later C7 gates continue to apply. [independent R3 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md)

**Author check of `ec6471e` · 2026-12-08.** At the owner's request the author of the M2 proposal re-read the closure commit. This is author evidence and not independent review. Relative links resolve, the 59 TC/AC pairs are unique and traced, `src`, `tests` and `alembic` equal `c681331`, and `make check` passed with 1,424 passed and 458 PostgreSQL cases skipped. Five documentation inconsistencies were corrected: the status line of this ledger, a stale sentence under the second Phase 2 acceptance table, the missing inputs of TC-019d, the status and §5 mirror wording in the method decision package, and the provenance of the R3 input hashes. The SHA-256 values listed in the R3 report describe the working tree before the ledger update and match no committed revision. Rebuilding the R2-reviewed files from `70be814` shows that `ec6471e` differs from them only by the AC-020c and AC-023f corrections, the O2 sentence in the Fibonacci document and status wording. A checkout of the closure commit contains the later status wording. In a follow-up check, reversing only those status edits in the six files read with `git show ec6471e:docs/<file>` reproduced all six SHA-256 values in the R3 report. No finding status, decision or gate was changed by this check.

## Phase 1 exit approved under C6 · 2026-12-08

The project owner approved Phase 1 exit on 2026-12-08 (Asia/Bangkok) with the instruction “อนุมัติปิด Phase 1 ตามผลตรวจ R4 ภายใต้ C6 บันทึกลง PROGRESS.md”.

The owner accepted R4’s **APPROVED_WITH_CONDITIONS** recommendation for the synthetic-data scope under C6. Suspect historical inputs require verification for each affected session before reuse. Real-source admission remains subject to written rights and approval of the session calendar. [R4 gate disposition](reviews/V1_GATE_1_RE_REVIEW_R4.md)

Pre-P02 C7 is complete. Starting Phase 2 requires separate owner authorization specifying its scope. [Independent C7 review](reviews/V1_PRE_P02_C7_M2_REVIEW_R3.md)
