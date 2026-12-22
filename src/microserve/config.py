"""Application settings, read from MICROSERVE_* environment variables and an optional .env file."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration. Field `x` is read from `MICROSERVE_X`, else its default."""

    model_config = SettingsConfigDict(
        env_prefix="MICROSERVE_",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    log_level: str = "INFO"
    log_json: bool = True
    model_id: str = "Qwen/Qwen2.5-0.5B-Instruct"
