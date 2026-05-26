# Quality

## Default Gate

Run:

```bash
make all
```

`make all` includes format checks, linting, strict production type checks, unit tests, coverage, and docs checks.

## Coverage

- Branch coverage is required.
- The repo-level threshold is 80%.
- Do not write low-value tests solely to satisfy coverage.

## Type Checking

- `src/` is checked with Pyright strict mode.
- Tests are validated by pytest but not type checked by default.
- Prefer simple concrete types over elaborate generic abstractions.
- Avoid broad `Any`, unexplained `cast()`, and unexplained `# type: ignore`.

## Gardeners

GitHub Actions creates one dated Linear docs-gardener issue per day after the
repository's first commit is at least 24 hours old. The goal is to keep docs true
by comparing them with current repo reality, not by maintaining timestamp
ceremony or future-dated active issues.

## Review Bar

- PRs must link the Linear issue.
- PRs must list validation evidence.
- PRs must satisfy the acceptance criteria or create explicit follow-up issues.
- Local validation must pass before moving to `Human Review`.
- Known PR comments, inline review comments, failed checks, and merge conflicts must be addressed before moving to `Human Review`.
- `Merging` means the human workflow approved landing.
- The `land` skill must still verify CI, mergeability, and unresolved feedback before merge.
- Protected-path or high-risk changes should be called out clearly in the PR and workpad.
