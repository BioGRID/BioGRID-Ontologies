.PHONY: validate check test lint format

validate:
	uv run validate-obo

check: validate lint test

test:
	uv run pytest

lint:
	uv run ruff format --check .
	uv run ruff check .

format:
	uv run ruff format .
	uv run ruff check --fix .
