import pytest

from microserve.config import Settings


def test_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MICROSERVE_LOG_LEVEL", raising=False)

    settings = Settings(_env_file=None)

    assert settings.log_level == "INFO"
    assert settings.log_json is True
    assert settings.model_id == "Qwen/Qwen2.5-0.5B-Instruct"


def test_env_var_overrides_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MICROSERVE_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("MICROSERVE_LOG_JSON", "false")

    settings = Settings(_env_file=None)

    assert settings.log_level == "DEBUG"
    assert settings.log_json is False
