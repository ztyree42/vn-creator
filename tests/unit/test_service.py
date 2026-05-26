from __future__ import annotations

from vn_creator.config import Settings, parse_log_format
from vn_creator.service import health_payload


def test_health_payload_uses_app_name() -> None:
    settings = Settings(
        app_name="Example",
        app_env="test",
        log_level="INFO",
        log_format="console",
    )

    assert health_payload(settings) == {
        "app": "Example",
        "status": "ok",
    }


def test_parse_log_format_rejects_unknown_value() -> None:
    try:
        parse_log_format("xml")
    except ValueError as error:
        assert "LOG_FORMAT" in str(error)
    else:
        raise AssertionError("expected ValueError")
