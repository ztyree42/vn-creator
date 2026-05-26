# Reliability

## Logging

- Use `src/vn_creator/logging.py` for runtime logging setup.
- Do not use `print()` for runtime diagnostics outside intentional CLI output.
- Log to stdout/stderr.
- Support `LOG_FORMAT=console` and `LOG_FORMAT=json`.
- Include stable contextual fields when they help diagnose failures.
- Do not log secrets, auth headers, tokens, raw environment dumps, or sensitive payloads.

## Required JSON Fields

- `timestamp`
- `level`
- `logger`
- `message`
- `app`
- `env`

## Optional Context Fields

- `operation`
- `work_item_id`
- `request_id`
- `trace_id`

## Errors

- Prefer explicit exceptions at boundaries.
- Include operation context in logs around failures.
- Convert low-level errors into user-facing messages at CLI or adapter boundaries.

## Integration Failures

When an external service, credential, or network dependency is unavailable, record the exact missing requirement in the issue workpad and provide the closest local proof.
