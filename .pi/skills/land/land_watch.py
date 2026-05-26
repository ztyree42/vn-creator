#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import dataclass
from typing import Any

POLL_SECONDS = 10
CHECKS_APPEAR_TIMEOUT_SECONDS = 120
BOT_LOGINS = {
    "github-actions[bot]",
    "chatgpt-codex-connector[bot]",
    "codex-gc-app[bot]",
    "earendil-works[bot]",
}


@dataclass(frozen=True)
class PullRequest:
    number: int
    head_sha: str
    mergeable: str | None
    merge_state: str | None


def main() -> int:
    pr = get_pr()
    if is_conflicted(pr):
        print("PR has merge conflicts; sync with main before landing.")
        return 5

    checks_seen_at = time.monotonic()
    while True:
        current = get_pr()
        if is_conflicted(current):
            print("PR has merge conflicts; sync with main before landing.")
            return 5
        if current.head_sha != pr.head_sha:
            print("PR head changed; pull the latest branch state and restart landing.")
            return 4

        feedback = outstanding_feedback(current.number)
        if feedback:
            print("Review feedback detected. Address or acknowledge before merge.")
            for item in feedback[:10]:
                print(f"- {item}")
            return 2

        checks = check_runs(current.head_sha)
        if not checks:
            if time.monotonic() - checks_seen_at >= CHECKS_APPEAR_TIMEOUT_SECONDS:
                print("No checks detected after 120s; verify CI configuration before merge.")
                return 3
            time.sleep(POLL_SECONDS)
            continue

        failed = failed_checks(checks)
        if failed:
            print("Checks failed:")
            for item in failed:
                print(f"- {item}")
            return 3

        if all_checks_complete(checks):
            print("Checks passed and no outstanding feedback was detected.")
            return 0

        time.sleep(POLL_SECONDS)


def get_pr() -> PullRequest:
    data = gh_json(
        "pr",
        "view",
        "--json",
        "number,headRefOid,mergeable,mergeStateStatus",
    )
    return PullRequest(
        number=int(data["number"]),
        head_sha=str(data["headRefOid"]),
        mergeable=optional_str(data.get("mergeable")),
        merge_state=optional_str(data.get("mergeStateStatus")),
    )


def is_conflicted(pr: PullRequest) -> bool:
    return pr.mergeable == "CONFLICTING" or pr.merge_state == "DIRTY"


def outstanding_feedback(pr_number: int) -> list[str]:
    comments = gh_json("api", f"repos/{{owner}}/{{repo}}/issues/{pr_number}/comments")
    review_comments = gh_json("api", f"repos/{{owner}}/{{repo}}/pulls/{pr_number}/comments")
    reviews = gh_json("api", f"repos/{{owner}}/{{repo}}/pulls/{pr_number}/reviews")

    latest_ack = latest_agent_ack(comments + review_comments)
    feedback: list[str] = []
    for comment in comments + review_comments:
        body = str(comment.get("body") or "").strip()
        if (
            not body
            or body.startswith("[agent]")
            or body.startswith("[codex]")
            or body.startswith("[pi]")
        ):
            continue
        user = comment.get("user")
        login = str(user.get("login") if isinstance(user, dict) else "")
        if is_ignored_bot(login) and not body.startswith("## Agent Review"):
            continue
        updated_at = str(comment.get("updated_at") or comment.get("created_at") or "")
        if latest_ack and updated_at <= latest_ack:
            continue
        feedback.append(f"{login or 'unknown'} comment: {body.splitlines()[0][:160]}")

    for review in reviews:
        state = str(review.get("state") or "")
        body = str(review.get("body") or "").strip()
        user = review.get("user")
        login = str(user.get("login") if isinstance(user, dict) else "")
        if state in {"APPROVED", "DISMISSED"}:
            continue
        if body.startswith("[agent]") or body.startswith("[codex]"):
            continue
        if state == "COMMENTED" and not body:
            continue
        if is_ignored_bot(login) and state != "CHANGES_REQUESTED":
            continue
        feedback.append(
            f"{login or 'unknown'} review {state}: {body.splitlines()[0][:160] if body else state}"
        )
    return feedback


def latest_agent_ack(comments: list[dict[str, Any]]) -> str | None:
    latest: str | None = None
    for comment in comments:
        body = str(comment.get("body") or "").strip()
        if not body.startswith("[agent]"):
            continue
        updated_at = str(comment.get("updated_at") or comment.get("created_at") or "")
        if latest is None or updated_at > latest:
            latest = updated_at
    return latest


def is_ignored_bot(login: str) -> bool:
    return login in BOT_LOGINS or login.endswith("[bot]")


def check_runs(head_sha: str) -> list[dict[str, Any]]:
    data = gh_json("api", f"repos/{{owner}}/{{repo}}/commits/{head_sha}/check-runs")
    runs = data.get("check_runs")
    if not isinstance(runs, list):
        return []
    return [run for run in runs if isinstance(run, dict)]


def failed_checks(checks: list[dict[str, Any]]) -> list[str]:
    failures: list[str] = []
    for check in latest_checks(checks):
        status = check.get("status")
        conclusion = check.get("conclusion")
        if status == "completed" and conclusion not in {
            "success",
            "skipped",
            "neutral",
        }:
            failures.append(f"{check.get('name', 'unknown')}: {conclusion}")
    return failures


def all_checks_complete(checks: list[dict[str, Any]]) -> bool:
    return all(check.get("status") == "completed" for check in latest_checks(checks))


def latest_checks(checks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_name: dict[str, dict[str, Any]] = {}
    for check in checks:
        name = str(check.get("name") or "unknown")
        previous = by_name.get(name)
        if previous is None or check_time(check) > check_time(previous):
            by_name[name] = check
    return list(by_name.values())


def check_time(check: dict[str, Any]) -> str:
    for key in ("completed_at", "started_at", "run_started_at", "created_at"):
        value = check.get(key)
        if isinstance(value, str):
            return value
    return ""


def gh_json(*args: str) -> Any:
    result = subprocess.run(
        ["gh", *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(result.stderr.strip(), file=sys.stderr)
        raise SystemExit(result.returncode)
    if not result.stdout.strip():
        return {}
    return json.loads(result.stdout)


def optional_str(value: object) -> str | None:
    return value if isinstance(value, str) else None


if __name__ == "__main__":
    raise SystemExit(main())
