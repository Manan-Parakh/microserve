import json

import pytest

from microserve.logging import configure_logging, get_logger


def test_json_log_line_has_event_and_level(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(level="INFO", json=True)

    get_logger("test").info("hello", answer=42)

    record = json.loads(capsys.readouterr().out.strip())
    assert record["event"] == "hello"
    assert record["level"] == "info"
    assert record["answer"] == 42
    assert record["logger"] == "test"
    assert "timestamp" in record


def test_messages_below_level_are_dropped(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(level="WARNING", json=True)

    get_logger().info("not shown")

    assert capsys.readouterr().out == ""
