from __future__ import annotations

import json
import logging

from vn_creator.config import Settings
from vn_creator.logging import setup_logging


def test_json_logging_includes_required_fields(capsys) -> None:
    settings = Settings(
        app_name="Example",
        app_env="test",
        log_level="INFO",
        log_format="json",
    )
    setup_logging(settings)

    logging.getLogger("example").info("hello", extra={"operation": "health_check"})

    captured = capsys.readouterr()
    payload = json.loads(captured.err)
    assert payload["app"] == "Example"
    assert payload["env"] == "test"
    assert payload["level"] == "INFO"
    assert payload["logger"] == "example"
    assert payload["message"] == "hello"
    assert payload["operation"] == "health_check"
    assert "timestamp" in payload


def test_console_logging_outputs_message(capsys) -> None:
    settings = Settings(
        app_name="Example",
        app_env="test",
        log_level="INFO",
        log_format="console",
    )
    setup_logging(settings)

    logging.getLogger("example").info("hello")

    captured = capsys.readouterr()
    assert "INFO example: hello" in captured.err
