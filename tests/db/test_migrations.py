import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect

from app.db.session import get_database_url


@pytest.mark.skipif(not os.getenv("AMI_DATABASE_URL"), reason="PostgreSQL test service is not configured")
def test_initial_migration_upgrade_and_downgrade_round_trip():
    project_root = Path(__file__).resolve().parents[2]
    alembic_config = Config(str(project_root / "alembic.ini"))
    database_url = get_database_url()
    engine = create_engine(database_url, pool_pre_ping=True)

    try:
        command.downgrade(alembic_config, "base")
        command.upgrade(alembic_config, "head")

        inspector = inspect(engine)
        assert {"projects", "users", "tenants", "memberships", "user_sessions"} <= set(inspector.get_table_names())
        assert {"id", "name", "website_url", "created_at"} <= {
            column["name"] for column in inspector.get_columns("projects")
        }
        assert inspector.has_table("alembic_version")

        command.downgrade(alembic_config, "base")
        assert not inspect(engine).has_table("projects")
        assert not inspect(engine).has_table("users")

        command.upgrade(alembic_config, "head")
        assert inspect(engine).has_table("user_sessions")
    finally:
        engine.dispose()
