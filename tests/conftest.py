import pytest
from fastapi.testclient import TestClient

from app import main
from app.db import models  # noqa: F401 - register all models
from app.db.base import Base
from app.db.session import create_database_engine, create_session_factory, get_session, session_scope


@pytest.fixture
def auth_env(tmp_path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'auth-test.sqlite3'}")
    Base.metadata.create_all(engine)
    factory = create_session_factory(engine)

    def override_get_session():
        with session_scope(factory) as session:
            yield session

    main.app.dependency_overrides[get_session] = override_get_session
    try:
        with TestClient(main.app) as client:
            yield client, factory
    finally:
        main.app.dependency_overrides.pop(get_session, None)
        engine.dispose()
