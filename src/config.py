from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Every setting is read from the environment or `.env`; `.env.example` lists each one (tests check it)."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: Literal["development", "staging", "production", "test"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    openrouter_api_key: SecretStr = SecretStr("")
    gemini_model: str = "google/gemini-helium"
    gemini_thinking_level: Literal["minimal", "low", "medium", "high", "xhigh"] = "low"
    gemini_timeout_s: float = 30


@lru_cache
def get_settings() -> Settings:
    return Settings()
