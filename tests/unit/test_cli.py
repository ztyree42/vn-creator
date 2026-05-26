from __future__ import annotations

import json

from vn_creator.cli import main


def test_health_command_outputs_json(capsys) -> None:
    exit_code = main(["health"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert json.loads(captured.out) == {
        "app": "vn-creator",
        "status": "ok",
    }
