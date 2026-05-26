# Agent Map

This file is the compact map for agents. Keep detailed project knowledge in the linked docs.

This repo follows the Symphony reference workflow: agents implement and prepare
PRs, `Human Review` is the handoff state, and `Merging` is the state where agents
run the land loop after approval.

## Start Here

1. Read the issue and its acceptance criteria.
2. Read [ARCHITECTURE.md](ARCHITECTURE.md) before changing source layout or boundaries.
3. Read [WORKFLOW.md](WORKFLOW.md) for issue state, workpad, PR, review, and merge rules.
4. Use the repo-local skill that matches the current phase of work.
5. Run `make all` before moving a PR to `Human Review` unless the issue explicitly defines a different validation gate.

## Commands

- `make setup`
- `make format`
- `make lint`
- `make typecheck`
- `make test`
- `make coverage`
- `make integration`
- `make docs-check`
- `make docs-gardener-issue`
- `make all`

## Project Knowledge

- Product intent: [docs/PRODUCT.md](docs/PRODUCT.md)
- Reliability and logging: [docs/RELIABILITY.md](docs/RELIABILITY.md)
- Security and secrets: [docs/SECURITY.md](docs/SECURITY.md)
- Quality standards: [docs/QUALITY.md](docs/QUALITY.md)
- Engineering decisions: [docs/decisions/](docs/decisions/)
- Execution plans: [docs/execution-plans/](docs/execution-plans/)
- Generated references: [docs/generated/](docs/generated/)
- External references: [docs/references/](docs/references/)

## Repo-Local Skills

- `.pi/skills/linear/SKILL.md`
- `.pi/skills/pull/SKILL.md`
- `.pi/skills/commit/SKILL.md`
- `.pi/skills/push/SKILL.md`
- `.pi/skills/debug/SKILL.md`
- `.pi/skills/land/SKILL.md`
- `.pi/skills/docs-gardener/SKILL.md`

Do not duplicate those procedures here. Link to the skill or doc that owns the rule.
