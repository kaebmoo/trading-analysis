.PHONY: check test lint typecheck install

check: lint typecheck test

test:
	.venv/bin/python -m pytest -q

lint:
	.venv/bin/ruff check .
	.venv/bin/ruff format --check .

typecheck:
	.venv/bin/mypy

install:
	uv sync --frozen
