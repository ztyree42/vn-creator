---
name: commit
description: Create small, logical commits with clear messages and validation evidence.
---

# Commit

## Procedure

1. Review `git status --short`.
2. Confirm changes match the current issue scope.
3. Run the validation required by the issue, normally `make all`.
4. Stage only related files.
5. Commit with a concise imperative subject.
6. Mention relevant validation in the issue workpad or PR body.

Do not include unrelated cleanup in the same commit.
