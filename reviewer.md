Act as an independent Principal Software Architect and Quantitative Analysis Reviewer.

Review the trading-analysis repository.

Read AGENTS.md, DEVELOPMENT_PLAN.md, PROGRESS.md, ARCHITECTURE.md, and ANALYSIS_METHODOLOGY.md.

Review the implementation against the requirements and acceptance criteria.

Focus especially on:

1. Mathematical correctness of Fibonacci Retracement and Extension.
2. Technical indicator calculation accuracy.
3. Swing detection and confirmation logic.
4. Look-ahead bias and indicator repainting.
5. Historical snapshot immutability.
6. Target tracking and intrabar ambiguity.
7. Market data quality.
8. Backtesting methodology.
9. Database integrity.
10. API security.
11. AI-generated numerical hallucinations.
12. Test quality and coverage.
13. Architectural consistency.
14. Production deployment readiness.

Independently verify critical calculations. Do not assume that passing existing tests proves correctness.

Create or update:

`docs/REVIEW_REPORT.md`

Classify findings by severity:

- CRITICAL
- HIGH
- MEDIUM
- LOW
- INFORMATIONAL

Each finding must include:

- Finding ID
- Severity
- Affected file and line
- Description
- Evidence
- Expected behavior
- Recommended correction
- Acceptance test

Do not mark the project approved if unresolved critical or high-severity findings remain.

Do not modify production implementation unless explicitly authorized.

Return a clear verdict: APPROVED, APPROVED WITH CONDITIONS, or REJECTED.