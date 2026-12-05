.PHONY: check ci test migration-check lint typecheck secret-scan audit negative-control install
.NOTPARALLEL: ci

check: lint typecheck test secret-scan

ci: check migration-check audit

test:
	.venv/bin/python -m pytest -q

migration-check:
	.venv/bin/python -m pytest -q -k "tc_006"

lint:
	.venv/bin/ruff check .
	.venv/bin/ruff format --check .

typecheck:
	.venv/bin/mypy

secret-scan:
	bash -o pipefail -c 'git ls-files -z | xargs -0 .venv/bin/detect-secrets-hook --no-verify --baseline .secrets.baseline --'

audit:
	.venv/bin/pip-audit --skip-editable

negative-control:
	./scripts/ci_negative_control.sh

install:
	uv sync --frozen
