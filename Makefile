.PHONY: setup format lint typecheck test coverage integration docs-check docs-gardener-issue all run health symphony-up symphony-status symphony-stop symphony-logs

setup:
	uv sync

format:
	uv run ruff format .
	uv run ruff check . --fix

lint:
	uv run ruff format . --check
	uv run ruff check .

typecheck:
	uv run pyright

test:
	uv run pytest tests/unit

coverage:
	uv run pytest tests/unit --cov --cov-report=term-missing

integration:
	uv run pytest tests/integration

docs-check:
	uv run python scripts/docs_check.py

docs-gardener-issue:
	uv run python scripts/create_docs_gardener_issue.py

all: lint typecheck test coverage docs-check

run:
	uv run vn-creator health

health:
	uv run vn-creator health

symphony-up:
	./scripts/symphony-up

symphony-status:
	./scripts/symphony-status

symphony-stop:
	./scripts/symphony-stop

symphony-logs:
	./scripts/symphony-logs
