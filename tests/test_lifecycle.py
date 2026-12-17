import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app import main
from app.core.config import Settings


def test_settings_have_safe_local_defaults(monkeypatch):
    for key in ("AMI_APP_ENV", "AMI_DB_PATH", "AMI_SECRET_KEY", "AMI_DATABASE_URL"):
        monkeypatch.delenv(key, raising=False)

    settings = Settings(_env_file=None)

    assert settings.app_env == "development"
    assert settings.db_path.name == "ami.sqlite3"
    assert settings.secret_key is None
    assert settings.database_url is None


def test_settings_load_typed_environment_values(monkeypatch, tmp_path):
    database_path = tmp_path / "custom.sqlite3"
    database_url = "postgresql+psycopg://ami:secret@localhost:5432/ami_test"
    monkeypatch.setenv("AMI_APP_ENV", "testing")
    monkeypatch.setenv("AMI_DB_PATH", str(database_path))
    monkeypatch.setenv("AMI_DATABASE_URL", database_url)

    settings = Settings(_env_file=None)

    assert settings.app_env == "testing"
    assert settings.db_path == database_path
    assert settings.database_url is not None
    assert settings.database_url.get_secret_value() == database_url


def test_production_requires_a_strong_secret_key():
    database_url = "postgresql+psycopg://ami:secret@localhost:5432/ami"
    with pytest.raises(ValidationError):
        Settings(app_env="production", database_url=database_url, _env_file=None)


def test_production_rejects_short_secret_key():
    database_url = "postgresql+psycopg://ami:secret@localhost:5432/ami"
    with pytest.raises(ValidationError):
        Settings(
            app_env="production",
            secret_key="too-short",
            database_url=database_url,
            _env_file=None,
        )


def test_production_requires_postgresql_database_url():
    with pytest.raises(ValidationError):
        Settings(
            app_env="production",
            secret_key="x" * 32,
            database_url=None,
            _env_file=None,
        )


def test_production_accepts_secret_key_and_postgresql_database_url():
    settings = Settings(
        app_env="production",
        secret_key="x" * 32,
        database_url="postgresql+psycopg://ami:secret@localhost:5432/ami",
        _env_file=None,
    )

    assert settings.secret_key is not None
    assert settings.database_url is not None


def test_fastapi_uses_lifespan_and_initializes_database(tmp_path, monkeypatch):
    database_path = tmp_path / "lifecycle.sqlite3"
    monkeypatch.setattr(main, "DB_PATH", database_path)

    assert main.app.router.on_startup == []
    assert main.app.router.on_shutdown == []

    with TestClient(main.app) as client:
        response = client.get("/health")
        assert response.status_code == 200

    assert database_path.exists()
