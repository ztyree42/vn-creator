"""Typed runtime configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

LogFormat = Literal["console", "json"]


@dataclass(frozen=True)
class Settings:
    app_name: str
    app_env: str
    log_level: str
    log_format: LogFormat


def load_settings() -> Settings:
    return Settings(
        app_name="vn-creator",
        app_env=os.getenv("APP_ENV", "local"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        log_format=parse_log_format(os.getenv("LOG_FORMAT", "console")),
    )


def parse_log_format(value: str) -> LogFormat:
    normalized = value.strip().lower()
    if normalized == "console":
        return "console"
    if normalized == "json":
        return "json"
    msg = "LOG_FORMAT must be either 'console' or 'json'"
    raise ValueError(msg)
