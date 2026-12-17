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
    assert {
        "projects", "users", "tenants", "memberships", "user_sessions",
        "seo_audit_runs", "crawl_jobs", "alembic_version",
    } <= set(inspector.get_table_names())
    assert {
        "id", "tenant_id", "created_by", "name", "website_url", "created_at", "updated_at"
    } <= {column["name"] for column in inspector.get_columns("projects")}
    assert {
        "id", "tenant_id", "project_id", "requested_by", "requested_url", "status",
        "attempt_count", "max_attempts", "lease_owner", "lease_expires_at",
    } <= {column["name"] for column in inspector.get_columns("crawl_jobs")}
    command.downgrade(config, "base")
    assert not inspect(engine).has_table("projects")
    command.upgrade(config, "head")
    assert inspect(engine).has_table("crawl_jobs")


@pytest.mark.skipif(not os.getenv("AMI_DATABASE_URL"), reason="PostgreSQL test service is not configured")
def test_tenant_migration_refuses_unmapped_legacy_projects(migration_context):
    config, engine = migration_context
    command.downgrade(config, "base")
    command.upgrade(config, "0002_identity_tenancy")
    with engine.begin() as connection:
        connection.execute(
            sa.text("INSERT INTO projects (name, website_url) VALUES (:name, :url)"),
            {"name": "Legacy", "url": "https://legacy.example"},
        )
    with pytest.raises(RuntimeError, match="explicit tenant mapping"):
        command.upgrade(config, "head")
    with engine.connect() as connection:
        assert connection.execute(sa.text("SELECT COUNT(*) FROM projects")).scalar_one() == 1
    with engine.begin() as connection:
        connection.execute(sa.text("DELETE FROM projects"))
    command.upgrade(config, "head")
    assert inspect(engine).has_table("crawl_jobs")


@pytest.mark.skipif(not os.getenv("AMI_DATABASE_URL"), reason="PostgreSQL test service is not configured")
def test_project_migration_refuses_downgrade_when_project_rows_exist(migration_context):
    from uuid import uuid4

    config, engine = migration_context
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    user_id, tenant_id, project_id = uuid4(), uuid4(), uuid4()
    with engine.begin() as connection:
        connection.execute(
            sa.text("INSERT INTO users (id, email, password_hash) VALUES (:id, :email, :password_hash)"),
            {"id": user_id, "email": "migration@example.com", "password_hash": "test-hash"},
        )
        connection.execute(
            sa.text("INSERT INTO tenants (id, name) VALUES (:id, :name)"),
            {"id": tenant_id, "name": "Migration tenant"},
        )
        connection.execute(
            sa.text(
                "INSERT INTO projects (id, tenant_id, created_by, name, website_url) "
                "VALUES (:id, :tenant_id, :created_by, :name, :url)"
            ),
            {
                "id": project_id, "tenant_id": tenant_id, "created_by": user_id,
                "name": "Keep me", "url": "https://keep.example",
            },
        )

    with pytest.raises(RuntimeError, match="(?i)cannot downgrade.*project rows"):
        command.downgrade(config, "0002_identity_tenancy")

    with engine.connect() as connection:
        row = connection.execute(
            sa.text("SELECT id, name, website_url FROM projects WHERE id = :id"),
            {"id": project_id},
        ).one()
        assert str(row.id) == str(project_id)
        assert row.name == "Keep me"
        assert row.website_url == "https://keep.example"
