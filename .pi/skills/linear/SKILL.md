---
name: linear
description: Interact with Linear issues, labels, comments, and workflow states.
---

# Linear

## Issue Rules

- Read the current issue before changing code.
- Reuse one active comment headed `## Agent Workpad`.
- Treat `blocked` as a signal to inspect the blocker and document the exact missing input.
- Use risk, scope, and area labels to size work and choose validation.
- Keep acceptance criteria and validation checklists current.
- Create child or follow-up issues when a task is too large, ambiguous, or reveals new work.
- Every child or follow-up issue must be attached to the same Linear project as
  the current issue. Before creating an issue, fetch the current issue's
  `team { id key }` and `project { id name slugId }`, then include both
  `teamId` and `projectId` in `issueCreate`.
- If the current issue has no Linear project, do not create an orphan issue.
  Record the missing project as a workflow blocker in the workpad.

## State Rules

- Move `Todo` to `In Progress` when beginning active work.
- Move `In Progress` to `Human Review` after a branch, PR, validation evidence, and feedback sweep are ready.
- Move `Rework` to `Human Review` after requested changes are addressed and validation passes.
- Move `Merging` to `Done` after the PR lands and linked follow-up issues are created.
- Do not move `Human Review` to `Merging`; that transition represents external approval.

Do not create extra completion comments outside the workpad.
