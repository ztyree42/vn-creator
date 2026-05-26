---
name: land
description: Shepherd an approved PR through conflicts, checks, comments, and merge.
---

# Land

## Goals

- Ensure the PR is conflict-free with `main`.
- Keep CI green and fix failures when they occur.
- Confirm outstanding review comments are addressed.
- Merge the PR once checks and feedback gates pass.
- Do not yield until the PR is merged or a true external blocker is recorded.

## Preconditions

- The Linear issue is in `Merging`.
- The PR has already gone through the `Human Review` workflow.
- `gh` is authenticated with permission to read PRs, checks, comments, and merge.
- You are on the PR branch with a clean working tree.

## Procedure

1. Locate the PR for the current branch.
2. Confirm the full local validation gate is green before any merge attempt.
3. If the working tree has uncommitted changes, commit with the `commit` skill and push with the `push` skill.
4. Check mergeability and conflicts against `origin/main`.
5. If conflicts exist, use the `pull` skill to merge or rebase against `origin/main`, resolve conflicts, rerun validation, commit, and push.
6. Check PR comments, inline review comments, review summaries, and bot review comments.
7. Address actionable feedback, or reply with a concise rationale when deferring or pushing back.
8. Watch checks until complete.
9. If checks fail, inspect logs, fix the issue, rerun validation, commit, push, and restart the land loop.
10. When checks are green, mergeability is clean, and feedback is addressed, squash-merge using the PR title/body.
11. Move the Linear issue to `Done`.

## Commands

```bash
branch=$(git branch --show-current)
pr_number=$(gh pr view --json number -q .number)
pr_title=$(gh pr view --json title -q .title)
pr_body=$(gh pr view --json body -q .body)

mergeable=$(gh pr view --json mergeable -q .mergeable)
if [ "$mergeable" = "CONFLICTING" ]; then
  # Run the pull skill, resolve conflicts, validate, commit, and push.
  exit 1
fi

python3 .pi/skills/land/land_watch.py

gh pr merge --squash --subject "$pr_title" --body "$pr_body"
```

## Failure Handling

- If checks fail, pull details with `gh pr checks` and `gh run view --log`, then fix locally, commit, push, and rerun the watch.
- If mergeability is `UNKNOWN`, wait and re-check.
- If the PR has merge conflicts, sync with `origin/main`, resolve, validate, push, and rerun the watch.
- Do not merge while unresolved human or bot review comments are outstanding.
- Do not enable auto-merge; the workflow land loop should observe checks and comments directly.
- If GitHub permissions prevent merge, record the exact blocker in the workpad and leave the issue in `Merging`.
