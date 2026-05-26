# 0001: Project Harness

## Status

Accepted

## Context

This project starts from an opinionated Python application-service harness intended for agent-first development and future Symphony orchestration.

## Decision

Use the standard harness stack:

- Python 3.12
- `uv`
- `Makefile`
- Ruff
- Pyright strict mode for `src/`
- pytest with branch coverage
- GitHub Actions CI and scheduled docs-gardener issue creation
- Linear issue workflow
- Symphony-ready `WORKFLOW.md`

## Consequences

- New work should be issue-shaped and validation-driven.
- Core tooling is intentionally not configurable in v1.
- Web, worker, database, infrastructure, and other adapters should be added through normal issue-driven development.
