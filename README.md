# vn-creator

vn-creator application service.

## Quick Start

```bash
uv sync
make all
uv run vn-creator health
```

## Commands

- `make setup`: install dependencies with `uv`.
- `make format`: format and auto-fix lint issues.
- `make lint`: check formatting and linting.
- `make typecheck`: run strict Pyright checks for `src/`.
- `make test`: run unit tests.
- `make coverage`: run unit tests with branch coverage.
- `make integration`: run integration tests.
- `make docs-check`: validate required docs and internal links.
- `make docs-gardener-issue`: create today's docs-gardener Linear issue.
- `make all`: run the deterministic local quality gate.
- `make symphony-up`: start Symphony against this repo's `WORKFLOW.md`.
- `make symphony-status`: print the local Symphony dashboard state.
- `make symphony-stop`: gracefully stop the local Symphony process started by `make symphony-up`.
- `make symphony-logs`: follow the local Symphony log file.

## Harness Docs

- [AGENTS.md](AGENTS.md): compact map for your coding agent.
- [ARCHITECTURE.md](ARCHITECTURE.md): source layout and dependency boundaries.
- [WORKFLOW.md](WORKFLOW.md): Symphony-ready issue execution contract.
- [docs/PRODUCT.md](docs/PRODUCT.md): product intent and non-goals.
- [docs/RELIABILITY.md](docs/RELIABILITY.md): logging, errors, retries, and observability.
- [docs/SECURITY.md](docs/SECURITY.md): secrets and data handling.
- [docs/QUALITY.md](docs/QUALITY.md): validation and review standards.

## Runtime

The starter CLI exposes a health check:

```bash
uv run vn-creator health
```

Expected JSON output:

```json
{"status": "ok", "app": "vn-creator"}
```

## Symphony

This repo is configured for the Symphony reference flow. Agents implement and
prepare PRs, `Human Review` is the human handoff state, and `Merging` is the
state where agents run the land loop after approval.

### Coding Agent

This project was bootstrapped with the `pi` agent engine.
The agent command is configured in `WORKFLOW.md` under the `pi` section.

Override the agent binary location with `SYMPHONY_AGENT_BIN_DIR` if needed.

The runner credentials are read from `LINEAR_API_KEY` and `GITHUB_TOKEN`, or from
`~/.keys/linear/symphony` and `~/.keys/github/symphony-agent` when the environment
variables are unset. Git commits default to
`resplendent-bot <resplendent-bot@users.noreply.github.com>`.

### Concurrency

The default concurrency is `4` concurrent workers.
Override with `agent.max_concurrent_agents` in `WORKFLOW.md` front matter.

### Sandbox

OS-level sandboxing is enabled via `pi-sandbox`.
The sandbox configuration lives in `.pi/sandbox.json`.

Requirements:
- `ripgrep` (`rg`) must be on PATH for sandbox initialization
- Install: `sudo dnf install ripgrep` (Fedora), `sudo apt install ripgrep` (Debian/Ubuntu), `brew install ripgrep` (macOS)

Sandbox rules:
- `read`/`write`/`edit` tools are checked against `.pi/sandbox.json` filesystem rules
- `bash` commands are wrapped with `bubblewrap` for OS-level isolation
- Blocked actions trigger interactive prompts (allow for this session / project / all projects)

To disable sandboxing for a session: `pi --no-sandbox ...`

## Scheduled Maintenance

`.github/workflows/docs-gardener.yml` creates one dated Linear docs-gardener issue
per day after the repository's first commit is at least 24 hours old. The
workflow requires a GitHub Actions secret named `LINEAR_API_KEY`;
`harness-bootstrap` configures that secret automatically. Agents do not create
future-dated successor issues manually.
