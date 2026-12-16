from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import Settings


def test_local_settings_do_not_require_production_secret():
    settings = Settings(_env_file=None)

    assert settings.environment == "local"
    assert settings.app_secret_key is None


def test_production_settings_require_a_secret():
    with pytest.raises(ValidationError, match="app_secret_key"):
        Settings(environment="production", _env_file=None)


def test_settings_load_typed_values_from_environment(monkeypatch, tmp_path):
    database_path = tmp_path / "ami.sqlite3"
    monkeypatch.setenv("AMI_ENVIRONMENT", "test")
    monkeypatch.setenv("AMI_DB_PATH", str(database_path))

    settings = Settings(_env_file=None)

    assert settings.environment == "test"
    assert settings.db_path == database_path


def test_fastapi_lifespan_initializes_database(monkeypatch, tmp_path):
    from app import main

    calls = []
    monkeypatch.setattr(main, "DB_PATH", tmp_path / "lifecycle.sqlite3")
    monkeypatch.setattr(main, "initialize_database", lambda: calls.append("initialized"))

    with TestClient(main.app):
        assert calls == ["initialized"]

    assert calls == ["initialized"]
