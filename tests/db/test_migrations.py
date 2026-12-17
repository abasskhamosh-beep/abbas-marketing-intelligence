import os
from pathlib import Path
import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from app.db.session import get_database_url

@pytest.fixture
def migration_context():
    project_root = Path(__file__).resolve().parents[2]
    config = Config(str(project_root / "alembic.ini"))
    engine = create_engine(get_database_url(), pool_pre_ping=True)
    yield config, engine
    engine.dispose()

@pytest.mark.skipif(not os.getenv("AMI_DATABASE_URL"), reason="PostgreSQL test service is not configured")
def test_all_migrations_upgrade_and_downgrade(migration_context):
    config, engine = migration_context
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    inspector = inspect(engine)
    assert {"projects", "users", "tenants", "memberships", "user_sessions", "alembic_version"} <= set(inspector.get_table_names())
    assert {"id", "tenant_id", "created_by", "name", "website_url", "created_at", "updated_at"} <= {c["name"] for c in inspector.get_columns("projects")}
    command.downgrade(config, "base")
    assert not inspect(engine).has_table("projects")
    command.upgrade(config, "head")
    assert inspect(engine).has_table("user_sessions")

@pytest.mark.skipif(not os.getenv("AMI_DATABASE_URL"), reason="PostgreSQL test service is not configured")
def test_tenant_migration_refuses_unmapped_legacy_projects(migration_context):
    config, engine = migration_context
    command.downgrade(config, "base")
    command.upgrade(config, "0002_identity_tenancy")
    with engine.begin() as connection:
        connection.execute(sa.text("INSERT INTO projects (name, website_url) VALUES (:name, :url)"), {"name": "Legacy", "url": "https://legacy.example"})
    with pytest.raises(RuntimeError, match="explicit tenant mapping"):
        command.upgrade(config, "head")
    with engine.connect() as connection:
        assert connection.execute(sa.text("SELECT COUNT(*) FROM projects")).scalar_one() == 1
    with engine.begin() as connection:
        connection.execute(sa.text("DELETE FROM projects"))
    command.upgrade(config, "head")
    assert inspect(engine).has_table("user_sessions")
