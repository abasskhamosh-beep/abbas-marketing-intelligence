"""Validated application settings loaded from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the API process."""

    model_config = SettingsConfigDict(env_prefix="AMI_", extra="ignore")

    environment: Literal["local", "test", "staging", "production"] = "local"
    db_path: Path = Path(__file__).resolve().parents[2] / "data" / "ami.sqlite3"
    app_secret_key: SecretStr | None = None

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        if self.environment == "production":
            secret = self.app_secret_key.get_secret_value() if self.app_secret_key else ""
            if len(secret) < 32:
                raise ValueError(
                    "production requires app_secret_key with at least 32 characters"
                )
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return one validated settings instance per process."""

    return Settings()
