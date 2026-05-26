"""Application service behavior."""

from __future__ import annotations

from vn_creator.config import Settings


def health_payload(settings: Settings) -> dict[str, str]:
    return {
        "app": settings.app_name,
        "status": "ok",
    }
