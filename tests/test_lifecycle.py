import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app import main
from app.core.config import Settings


def test_settings_have_safe_local_defaults(monkeypatch):
    for key in ("AMI_APP_ENV", "AMI_DB_PATH", "AMI_SECRET_KEY"):
        monkeypatch.delenv(key, raising=False)

    settings = Settings(_env_file=None)

    assert settings.app_env == "development"
    assert settings.db_path.name == "ami.sqlite3"
    assert settings.secret_key is None


def test_settings_load_typed_environment_values(monkeypatch, tmp_path):
    database_path = tmp_path / "custom.sqlite3"
    monkeypatch.setenv("AMI_APP_ENV", "testing")
    monkeypatch.setenv("AMI_DB_PATH", str(database_path))

    settings = Settings(_env_file=None)

    assert settings.app_env == "testing"
    assert settings.db_path == database_path


def test_production_requires_a_strong_secret_key():
    with pytest.raises(ValidationError):
        Settings(app_env="production", _env_file=None)


def test_production_rejects_short_secret_key():
    with pytest.raises(ValidationError):
        Settings(app_env="production", secret_key="too-short", _env_file=None)


def test_production_accepts_secret_key_of_at_least_32_characters():
    settings = Settings(
        app_env="production",
        secret_key="x" * 32,
        _env_file=None,
    )

    assert settings.secret_key is not None


def test_fastapi_uses_lifespan_and_initializes_database(tmp_path, monkeypatch):
    database_path = tmp_path / "lifecycle.sqlite3"
    monkeypatch.setattr(main, "DB_PATH", database_path)

    assert main.app.router.on_startup == []
    assert main.app.router.on_shutdown == []

    with TestClient(main.app) as client:
        response = client.get("/health")
        assert response.status_code == 200

    assert database_path.exists()
