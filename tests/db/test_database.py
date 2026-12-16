from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from app.core.config import Settings
from app.db.base import Base
from app.db.models.project import Project
from app.db.session import SessionLocal, engine


def test_database_url_can_be_configured():
    url = "postgresql+psycopg://ami:ami@localhost:5432/ami_test"
    settings = Settings(database_url=url, _env_file=None)

    assert settings.database_url == url


def test_engine_uses_configured_postgresql_database():
    assert engine.dialect.name == "postgresql"


def test_session_factory_creates_sessions_bound_to_engine():
    with SessionLocal() as session:
        assert session.get_bind() is engine


def test_project_model_declares_expected_columns():
    table = Base.metadata.tables["projects"]

    assert set(table.columns.keys()) == {"id", "name", "website_url", "created_at"}
    assert table.c.id.primary_key
    assert table.c.website_url.unique


def test_migrations_upgrade_and_downgrade():
    config = Config("alembic.ini")

    command.upgrade(config, "head")
    with engine.connect() as connection:
        assert "projects" in inspect(connection).get_table_names()

    command.downgrade(config, "base")
    with engine.connect() as connection:
        assert "projects" not in inspect(connection).get_table_names()


def test_project_model_is_registered_with_metadata():
    assert Project.__tablename__ == "projects"
