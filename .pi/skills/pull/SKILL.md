---
name: pull
description: Sync the branch with origin/main and record sync evidence.
---

# Pull

## Procedure

1. Record current branch and short SHA.
2. Fetch `origin`.
3. Merge or rebase from `origin/main` according to the project's current branch policy.
4. Resolve conflicts narrowly.
5. Run `make all` after conflict resolution.
6. Record merge source, result, and resulting short SHA in the issue workpad.

Do not discard local work unless explicitly instructed.
