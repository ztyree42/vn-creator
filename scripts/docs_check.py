from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_DOCS: dict[str, tuple[str, ...]] = {
    "README.md": ("# vn-creator", "## Quick Start", "## Commands"),
    "AGENTS.md": ("# Agent Map", "## Start Here", "## Commands"),
    "ARCHITECTURE.md": ("# Architecture", "## Source Layout", "## Boundaries"),
    "WORKFLOW.md": (
        "## Instructions",
        "## Status Map",
        "## Completion Bar Before Human Review",
    ),
    "docs/PRODUCT.md": ("# Product", "## Purpose", "## Non-Goals"),
    "docs/RELIABILITY.md": ("# Reliability", "## Logging", "## Errors"),
    "docs/SECURITY.md": ("# Security", "## Secret Handling", "## Protected Paths"),
    "docs/QUALITY.md": ("# Quality", "## Default Gate", "## Review Bar"),
    "docs/decisions/0001-project-harness.md": (
        "# 0001: Project Harness",
        "## Status",
        "## Decision",
    ),
    "docs/generated/README.md": ("# Generated References",),
    "docs/references/README.md": ("# References",),
}

MARKDOWN_LINK_RE = re.compile(r"(?<!!)\[" r"[^\]]+\]\(([^)]+)\)")


def main() -> int:
    errors: list[str] = []
    for relative_path, headings in REQUIRED_DOCS.items():
        path = ROOT / relative_path
        if not path.exists():
            errors.append(f"missing required doc: {relative_path}")
            continue
        content = path.read_text(encoding="utf-8")
        if not content.strip():
            errors.append(f"empty required doc: {relative_path}")
            continue
        for heading in headings:
            if heading not in content:
                errors.append(f"{relative_path}: missing heading {heading!r}")
        errors.extend(validate_links(relative_path, content))

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    return 0


def validate_links(relative_path: str, content: str) -> list[str]:
    errors: list[str] = []
    source = ROOT / relative_path
    for match in MARKDOWN_LINK_RE.finditer(content):
        raw_target = match.group(1).strip()
        target = raw_target.split("#", maxsplit=1)[0]
        if not target or is_external_link(target):
            continue
        decoded_target = unquote(target)
        target_path = (source.parent / decoded_target).resolve()
        try:
            target_path.relative_to(ROOT)
        except ValueError:
            errors.append(f"{relative_path}: link escapes repo: {raw_target}")
            continue
        if not target_path.exists():
            errors.append(f"{relative_path}: broken link: {raw_target}")
    return errors


def is_external_link(target: str) -> bool:
    return target.startswith(("http://", "https://", "mailto:"))


if __name__ == "__main__":
    raise SystemExit(main())
