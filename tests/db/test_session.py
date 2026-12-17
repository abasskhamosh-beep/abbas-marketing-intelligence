from sqlalchemy import select

import pytest

from app.core.config import Settings
from app.db.base import Base
from app.db.models import Project, Tenant, User
from app.db.session import (
    create_database_engine,
    create_session_factory,
    get_database_url,
    session_scope,
)


def test_project_model_is_registered_with_expected_columns():
    assert "projects" in Base.metadata.tables
    assert set(Base.metadata.tables["projects"].columns.keys()) == {
        "id",
        "tenant_id",
        "created_by",
        "name",
        "website_url",
        "created_at",
        "updated_at",
    }


def test_session_scope_commits_and_rolls_back(tmp_path):
    engine = create_database_engine(f"sqlite:///{tmp_path / 'session-test.sqlite3'}")
    Base.metadata.create_all(engine)
    factory = create_session_factory(engine)

    user = User(email="session-test@example.com", password_hash="test-hash")
    tenant = Tenant(name="Session test workspace")
    with session_scope(factory) as session:
        session.add_all([user, tenant])
        session.flush()
        session.add(
            Project(
                tenant_id=tenant.id,
                created_by=user.id,
                name="Committed",
                website_url="https://committed.example",
            )
        )

    with factory() as session:
        committed = session.scalar(
            select(Project).where(Project.website_url == "https://committed.example")
        )
        assert committed is not None

    with pytest.raises(RuntimeError, match="force rollback"):
        with session_scope(factory) as session:
            session.add(
                Project(
                    tenant_id=tenant.id,
                    created_by=user.id,
                    name="Rolled back",
                    website_url="https://rollback.example",
                )
            )
            raise RuntimeError("force rollback")

    with factory() as session:
        rolled_back = session.scalar(
            select(Project).where(Project.website_url == "https://rollback.example")
        )
        assert rolled_back is None

    engine.dispose()


def test_local_database_url_uses_configured_sqlite_path(tmp_path):
    settings = Settings(
        _env_file=None,
        app_env="testing",
        db_path=tmp_path / "local.sqlite3",
        database_url=None,
    )

    assert get_database_url(settings) == f"sqlite:///{(tmp_path / 'local.sqlite3').as_posix()}"
