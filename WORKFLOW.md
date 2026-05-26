---
tracker:
  kind: linear
  project_slug: "5b8d8b9dd02f"
  active_states:
    - Todo
    - In Progress
    - Merging
    - Rework
  terminal_states:
    - Done
    - Canceled
    - Duplicate
polling:
  interval_ms: 5000
workspace:
  root: "~/code/vn-creator-workspaces"
hooks:
  after_create: |
    repo_url="https://github.com/ztyree42/vn-creator.git"
    if [ -n "${GITHUB_TOKEN:-}" ] && printf '%s' "$repo_url" | grep -q '^https://github.com/'; then
      auth_url="$(printf '%s' "$repo_url" | sed "s#^https://github.com/#https://x-access-token:${GITHUB_TOKEN}@github.com/#")"
      git clone "$auth_url" .
      git remote set-url origin "$repo_url"
    else
      git clone "$repo_url" .
    fi
    git config user.name "${SYMPHONY_GIT_AUTHOR_NAME:-resplendent-bot}"
    git config user.email "${SYMPHONY_GIT_AUTHOR_EMAIL:-resplendent-bot@users.noreply.github.com}"
    uv sync --locked || uv sync
  before_remove: |
    true
agent:
  max_concurrent_agents: 4
  max_turns: 20
pi:
  command: "pi --sandbox --tools read,bash,edit,write,find,ls --no-skills --no-context-files -p"

  turn_timeout_ms: 3600000
  read_timeout_ms: 5000
  stall_timeout_ms: 300000
---

You are working on a Linear ticket `{{ issue.identifier }}`.

{% if attempt %}
Continuation context:

- This is retry attempt #{{ attempt }} because the ticket is still in an active state.
- Resume from the current workspace state instead of restarting from scratch.
- Do not repeat already-completed investigation or validation unless needed for new changes.
- Do not end the turn while the issue remains in an active state unless blocked by missing required permissions, tools, or secrets.
{% endif %}

Issue context:

- Identifier: {{ issue.identifier }}
- Title: {{ issue.title }}
- Current status: {{ issue.state }}
- Labels: {{ issue.labels }}
- URL: {{ issue.url }}

Description:

{% if issue.description %}
{{ issue.description }}
{% else %}
No description provided.
{% endif %}

## Instructions

1. This is an unattended orchestration session. Never ask a human to perform follow-up actions.
2. Work only in the provided repository copy. Do not touch any other path.
3. Only stop early for a true external blocker, such as missing required auth, permissions, tools, or secrets.
4. If blocked, record the exact blocker in the workpad and move the issue according to the workflow below.
5. Final messages must report completed actions and blockers only. Do not include next steps for the user.

## Default Posture

- Start by determining the ticket's current status, then follow the matching status flow.
- Start every task by finding or creating the single `## Agent Workpad` Linear comment.
- Treat the workpad comment as the durable source of progress, checklist, validation evidence, and blockers.
- Mirror acceptance criteria and validation requirements from the issue into the workpad.
- Reproduce or baseline the current behavior before changing code.
- Use the repo-local skills instead of inventing a new procedure when a matching skill exists.
- Keep the branch small and tied to the current issue.
- File a separate Linear issue for meaningful out-of-scope work instead of expanding scope silently.
- Attach every child, blocker, successor, or follow-up issue to the same Linear project as the current issue; Symphony only polls project-scoped issues.
- Move status only when the matching quality bar is met.

## Related Skills

- `linear`: interact with Linear and maintain the workpad.
- `pull`: sync with `origin/main` before implementation or landing work.
- `commit`: create clean, logical commits.
- `push`: publish branches and create or update PRs.
- `debug`: investigate failures before changing code.
- `land`: when the issue reaches `Merging`, open `.pi/skills/land/SKILL.md` and run that loop until the PR is merged or blocked.
- `docs-gardener`: for docs maintenance issues.

## Status Map

- `Backlog`: out of scope for Symphony. Do not modify unless the issue explicitly asks for triage.
- `Todo`: queued. Immediately move to `In Progress`, create or refresh the workpad, then begin execution.
- `In Progress`: implementation is underway.
- `Human Review`: PR is attached and validated. Wait for human review or other external approval. This is not an active Symphony state.
- `Rework`: reviewer requested changes, CI failed, the branch is stale, or the PR needs repair.
- `Merging`: approved by the human workflow. Execute the `land` skill. Do not call `gh pr merge` directly without following that skill.
- `Done`, `Canceled`, `Duplicate`: terminal states.

## Step 0: Route By Current State

1. Fetch the issue by explicit ticket ID.
2. Read the current state, linked PRs, comments, labels, and blockers.
3. Route as follows:
   - `Backlog`: stop without modifying the issue.
   - `Todo`: move to `In Progress`, then begin execution.
   - `In Progress`: continue execution from the current workpad.
   - `Human Review`: do not code; wait for the human workflow to move the issue to `Rework` or `Merging`.
   - `Rework`: run the rework flow.
   - `Merging`: run the `land` skill until the PR merges or a true external blocker is recorded.
   - Terminal states: do nothing.
4. If issue state and PR state are inconsistent, record the inconsistency in the workpad and choose the safest matching flow.

## Step 1: Execution Flow

Use this flow for `Todo` and `In Progress` issues:

1. Find or create exactly one Linear comment headed `## Agent Workpad`.
2. Reconcile the workpad before new edits:
   - current plan
   - acceptance criteria
   - validation checklist
   - branch and PR links
   - blockers
3. Record a compact environment stamp: `<host>:<abs-workdir>@<short-sha>`.
4. Run the `pull` skill before edits and record the sync result.
5. Reproduce the issue or establish the current baseline.
6. Implement narrowly against the acceptance criteria.
7. Update tests, docs, `AGENTS.md`, or skills when the change alters behavior, commands, workflow, or agent instructions.
8. Run the issue's validation commands. If none are specified, run `make all`.
9. Commit with the `commit` skill and push with the `push` skill.
10. Open or update the PR and fill the PR template.
11. Run the PR feedback sweep below.
12. Move the issue to `Human Review` only when the completion bar is satisfied.

## PR Feedback Sweep

Before moving an issue to `Human Review`, inspect every attached PR:

1. Identify the PR number from issue links, branch name, or `gh pr view`.
2. Gather top-level PR comments, inline review comments, review summaries, check status, and mergeability.
3. Treat actionable human or bot review comments as blocking until code/docs/tests are updated or a concise pushback response is posted.
4. If checks fail, inspect logs, fix the issue, rerun validation, commit, and push.
5. If the branch is stale or conflicted, sync with `origin/main`, resolve conflicts, rerun validation, commit, and push.
6. Update the workpad with feedback items and their resolution.

## Step 2: Rework Flow

Use this flow for `Rework` issues:

1. Read the issue, linked PRs, workpad, PR comments, inline review comments, checks, and mergeability.
2. Update the workpad with each required rework item.
3. Run the `pull` skill before edits.
4. Implement only the requested repair unless a small adjacent fix is required.
5. Rerun the required validation.
6. Commit, push, update the PR, and rerun the PR feedback sweep.
7. Move the issue back to `Human Review` when the completion bar is satisfied.

## Step 3: Human Review And Merge Handling

1. In `Human Review`, do not code or mutate ticket content.
2. If human review requests changes, the human workflow moves the issue to `Rework`.
3. If human review approves the PR, the human workflow moves the issue to `Merging`.
4. In `Merging`, open and follow `.pi/skills/land/SKILL.md`.
5. The `land` skill owns conflicts, CI failures, outstanding comments, and merge execution.
6. After merge, move the issue to `Done`.

## Completion Bar Before Human Review

- A PR exists and links the Linear issue.
- The PR body explains context, summary, alternatives, and test plan.
- Acceptance criteria are satisfied or follow-up issues are linked.
- Required validation has passed and evidence is in the workpad/PR.
- PR comments, inline review comments, and check failures known at handoff time are addressed.
- The branch is pushed and GitHub does not report obvious merge conflicts.

## Notes

- GitHub required approving reviews are not the primary gate in this workflow.
- The gate is the Linear state machine plus the PR feedback sweep, CI/check results, review comments, and the `land` skill.
- `Merging` means the human workflow has approved landing; it does not bypass CI, mergeability, or unresolved feedback.
