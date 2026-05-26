---
name: docs-gardener
description: Periodically inspect docs against repo reality and update stale or misleading documentation.
---

# Docs Gardener

## Procedure

1. Run `make docs-check`.
2. Compare `README.md`, `AGENTS.md`, `ARCHITECTURE.md`, `WORKFLOW.md`, `.pi/skills/*`, and `docs/*` against current repo files, issues, and recent PRs.
3. Check recent decisions and execution plans.
4. Update stale docs, `AGENTS.md`, or skills in-place when the correct update is clear.
5. Open a Linear follow-up issue when correctness is unclear or a larger doc/code mismatch is found.
6. Run `make all`.
7. Summarize changed docs, skill updates, and unresolved questions in the issue workpad and PR.

## Recurrence

Use `.github/workflows/docs-gardener.yml` to create the daily issue only when it
is due. Agents must not create future-dated successor docs-gardener issues
manually. If the scheduled workflow is missing or failing, record that as a
workflow setup gap instead of creating a future-dated active issue.

The generated issue should use:

- `type:maintenance`
- `risk:low`
- `scope:small`
- `area:docs`

Do not turn ambiguous doc review into timestamp or owner ceremony. The goal is truthfulness and usefulness.
