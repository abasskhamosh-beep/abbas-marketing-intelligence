"""Validated application settings loaded from environment variables."""
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


_DEFAULT_DB_PATH = Path(__file__).resolve().parents[2] / "data" / "ami.sqlite3"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="AMI_",
        extra="ignore",
        validate_default=True,
    )

    app_env: Literal["development", "testing", "production"] = "development"
    db_path: Path = _DEFAULT_DB_PATH
    database_url: SecretStr | None = None
    secret_key: SecretStr | None = None

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        if self.app_env == "production":
            if self.secret_key is None:
                raise ValueError("AMI_SECRET_KEY is required in production.")
            if len(self.secret_key.get_secret_value()) < 32:
                raise ValueError("AMI_SECRET_KEY must contain at least 32 characters.")
            if self.database_url is None:
                raise ValueError("AMI_DATABASE_URL is required in production.")
            if not self.database_url.get_secret_value().startswith(
                ("postgresql://", "postgresql+psycopg://")
            ):
                raise ValueError("AMI_DATABASE_URL must use PostgreSQL in production.")
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide validated settings instance."""
    return Settings()
