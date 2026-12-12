from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the terminology authority."""

    model_config = SettingsConfigDict(env_prefix="CTKG_", env_file=".env", extra="ignore")

    enable_ecl: bool = False
    enable_sparql: bool = False
    sparql_timeout_seconds: int = 2
    api_key: str | None = None
    host: str = "127.0.0.1"
    port: int = 8001


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def clear_settings_cache() -> None:
    get_settings.cache_clear()
