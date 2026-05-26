# Architecture

## Purpose

`vn-creator` starts as a Python application-service core. The starter app proves the packaging, CLI, config, logging, and validation harness.

## Source Layout

```text
src/vn_creator/
  cli.py
  config.py
  logging.py
  service.py
```

## Boundaries

- `cli.py` owns argument parsing and process exit codes.
- `config.py` owns environment parsing and typed settings.
- `logging.py` owns logging setup and JSON/console formatting.
- `service.py` owns application behavior independent of CLI details.

## Dependency Direction

```text
cli -> config
cli -> logging
cli -> service
service -> config
```

Avoid dependencies from core service code back into CLI code.

## Extension Points

Add web APIs, workers, databases, or external integrations through issue-driven work after the scaffold is generated. When adding a new adapter, document the boundary here and add validation in tests.
