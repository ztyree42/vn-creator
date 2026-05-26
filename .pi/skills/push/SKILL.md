---
name: push
description: Publish the current branch and handle push/auth failures.
---

# Push

## Procedure

1. Confirm `make all` has passed after the latest changes.
2. Confirm branch name and remote.
3. Push the branch.
4. If auth or permission is missing, inspect the repo's env docs and retry with the configured agent credentials.
5. If credentials are still unavailable, record the exact blocker in the workpad and create a Linear issue for the missing repo or token setup.
6. Update the PR if one already exists, or create one when the issue workflow calls for it.

Do not force-push unless the branch policy or issue explicitly requires it.
