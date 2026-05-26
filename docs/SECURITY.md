# Security

## Secret Handling

- Real secrets must never be committed.
- `.env` is ignored by git.
- `.env.example` documents variable names with safe placeholders only.
- Agents may add environment variable names, config fields, docs, and tests.
- Agents must not invent, store, print, or exfiltrate real credentials.

## Runtime Credentials

Symphony and orchestration credentials are runner/operator concerns, such as:

- Linear auth
- GitHub auth
- Agent/orchestration auth

Application credentials are project concerns and must be documented through typed config and `.env.example`.

## Protected Paths

Changes to these paths require explicit review notes and stronger validation
before merge:

```text
.github/workflows/**
.pi/**
WORKFLOW.md
AGENTS.md
ARCHITECTURE.md
docs/SECURITY.md
pyproject.toml
uv.lock
```

Protected paths are review gates, not edit bans. Call them out in the PR and
workpad before moving the issue to `Human Review`.
