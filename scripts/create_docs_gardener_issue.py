from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from typing import Any, cast

API_URL = "https://api.linear.app/graphql"
LABEL_NAMES = (
    "type:maintenance",
    "risk:low",
    "scope:small",
    "area:docs",
    "area:workflow",
)


class LinearError(RuntimeError):
    pass


def main() -> int:
    min_repo_age_hours = int(os.getenv("DOCS_GARDENER_MIN_REPO_AGE_HOURS", "24"))
    if not repo_is_old_enough(min_repo_age_hours):
        return 0

    api_key = require_env("LINEAR_API_KEY")
    team_key = os.getenv("LINEAR_TEAM_KEY", "RES").strip()
    project_slug = os.getenv("LINEAR_PROJECT_SLUG", "5b8d8b9dd02f").strip()
    run_date = os.getenv("DOCS_GARDENER_DATE") or dt.datetime.now(dt.UTC).date().isoformat()

    client = LinearClient(api_key)
    team = client.find_team_by_key(team_key)
    project = client.find_project_by_slug(project_slug)
    todo_state_id = find_state_id(team, "Todo")
    label_ids = client.find_label_ids(team_id=team["id"], names=LABEL_NAMES)

    title = f"Daily docs gardener: {run_date}"
    existing = client.find_project_issue_by_title(project_id=project["id"], title=title)
    if existing is not None:
        print(f"Docs-gardener issue already exists: {existing['url']}")
        return 0

    issue = client.create_issue(
        team_id=team["id"],
        project_id=project["id"],
        state_id=todo_state_id,
        label_ids=label_ids,
        title=title,
        description=issue_description(run_date),
    )
    print(f"Created docs-gardener issue: {issue['url']}")
    return 0


def repo_is_old_enough(min_age_hours: int) -> bool:
    if min_age_hours <= 0:
        return True

    first_commit_at = first_commit_datetime()
    now = dt.datetime.now(dt.UTC)
    age = now - first_commit_at
    required_age = dt.timedelta(hours=min_age_hours)
    if age >= required_age:
        return True

    remaining = required_age - age
    print(f"Skipping docs-gardener issue creation; repo age is {age}, waiting another {remaining}.")
    return False


def first_commit_datetime() -> dt.datetime:
    result = subprocess.run(
        ["git", "log", "--reverse", "--format=%cI", "--max-count=1"],
        capture_output=True,
        check=False,
        text=True,
    )
    if result.returncode != 0:
        raise LinearError(f"could not read first commit timestamp: {result.stderr.strip()}")

    value = result.stdout.strip().splitlines()
    if not value:
        raise LinearError("could not read first commit timestamp: git log returned no commits")

    timestamp = value[0].replace("Z", "+00:00")
    parsed = dt.datetime.fromisoformat(timestamp)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=dt.UTC)
    return parsed.astimezone(dt.UTC)


class LinearClient:
    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def find_team_by_key(self, key: str) -> dict[str, Any]:
        query = """
        query DocsGardenerTeam($key: String!) {
          teams(filter: {key: {eq: $key}}, first: 1) {
            nodes {
              id
              key
              name
              states(first: 100) {
                nodes { id name type }
              }
            }
          }
        }
        """
        data = self.graphql(query, {"key": key})
        nodes = nodes_at(data, "teams")
        if not nodes:
            raise LinearError(f"Linear team not found: {key}")
        return nodes[0]

    def find_project_by_slug(self, slug: str) -> dict[str, Any]:
        query = """
        query DocsGardenerProjects {
          projects(first: 100) {
            nodes { id name slugId url }
          }
        }
        """
        data = self.graphql(query)
        for project in nodes_at(data, "projects"):
            if project.get("slugId") == slug:
                return project
        raise LinearError(f"Linear project not found by slug: {slug}")

    def find_label_ids(self, *, team_id: str, names: tuple[str, ...]) -> list[str]:
        query = """
        query DocsGardenerLabels($teamId: ID!) {
          issueLabels(first: 250, filter: { team: { id: { eq: $teamId } } }) {
            nodes { id name }
          }
        }
        """
        data = self.graphql(query, {"teamId": team_id})
        by_name = {label["name"]: label["id"] for label in nodes_at(data, "issueLabels")}
        return [by_name[name] for name in names if name in by_name]

    def find_project_issue_by_title(self, *, project_id: str, title: str) -> dict[str, Any] | None:
        query = """
        query DocsGardenerExistingIssue($projectId: ID!, $title: String!) {
          issues(first: 1, filter: { project: { id: { eq: $projectId } }, title: { eq: $title } }) {
            nodes { id identifier url }
          }
        }
        """
        data = self.graphql(query, {"projectId": project_id, "title": title})
        nodes = nodes_at(data, "issues")
        return nodes[0] if nodes else None

    def create_issue(
        self,
        *,
        team_id: str,
        project_id: str,
        state_id: str,
        label_ids: list[str],
        title: str,
        description: str,
    ) -> dict[str, Any]:
        query = """
        mutation DocsGardenerCreateIssue($input: IssueCreateInput!) {
          issueCreate(input: $input) {
            success
            issue { id identifier url }
          }
        }
        """
        data = self.graphql(
            query,
            {
                "input": {
                    "teamId": team_id,
                    "projectId": project_id,
                    "stateId": state_id,
                    "labelIds": label_ids,
                    "title": title,
                    "description": description,
                }
            },
        )
        payload = data.get("issueCreate")
        if not isinstance(payload, dict) or not isinstance(payload.get("issue"), dict):
            raise LinearError("Linear issueCreate response did not include an issue")
        return cast(dict[str, Any], payload["issue"])

    def graphql(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
        body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
        request = urllib.request.Request(
            API_URL,
            data=body,
            headers={
                "Authorization": self._api_key,
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as error:
            details = error.read().decode("utf-8", errors="replace")
            raise LinearError(f"Linear HTTP {error.code}: {details}") from error
        except urllib.error.URLError as error:
            raise LinearError(f"Linear request failed: {error}") from error

        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            raise LinearError("Linear response was not a JSON object")
        if parsed.get("errors"):
            raise LinearError(f"Linear GraphQL errors: {parsed['errors']}")
        data = parsed.get("data")
        if not isinstance(data, dict):
            raise LinearError("Linear response did not include data")
        return cast(dict[str, Any], data)


def find_state_id(team: dict[str, Any], state_name: str) -> str:
    states = team.get("states")
    if not isinstance(states, dict):
        raise LinearError("Linear team response did not include states")
    nodes = states.get("nodes")
    if not isinstance(nodes, list):
        raise LinearError("Linear team states response did not include nodes")

    for state in nodes:
        if isinstance(state, dict) and state.get("name") == state_name:
            state_id = state.get("id")
            if isinstance(state_id, str):
                return state_id
    raise LinearError(f"Linear workflow state not found: {state_name}")


def nodes_at(data: dict[str, Any], key: str) -> list[dict[str, Any]]:
    connection = data.get(key)
    if not isinstance(connection, dict):
        raise LinearError(f"Linear response missing connection: {key}")
    nodes = connection.get("nodes")
    if not isinstance(nodes, list):
        raise LinearError(f"Linear response missing nodes for: {key}")
    return [cast(dict[str, Any], node) for node in nodes if isinstance(node, dict)]


def issue_description(run_date: str) -> str:
    return f"""
## Context

Run the daily docs-gardener workflow for {run_date}.

## Acceptance Criteria

- [ ] Required docs are checked against current repo reality.
- [ ] `AGENTS.md` and repo-local skills are checked against current workflow reality.
- [ ] Stale or misleading docs are updated when the correct change is clear.
- [ ] Follow-up issues are opened for unclear or larger mismatches.
- [ ] Future-dated successor issues are not created manually.

## Validation

- [ ] `make docs-check`
- [ ] `make all`

## Constraints

Use `.pi/skills/docs-gardener/SKILL.md`.

## Links
""".strip()


def require_env(name: str) -> str:
    value = os.getenv(name)
    if value:
        return value.strip()
    raise LinearError(f"missing required environment variable: {name}")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except LinearError as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from error
