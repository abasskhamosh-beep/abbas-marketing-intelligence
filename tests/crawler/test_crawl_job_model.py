"""Schema contract tests for durable crawl job records."""
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import IntegrityError
from uuid import uuid4

from app.db import models  # noqa: F401 - register ORM metadata
from app.db.base import Base


def test_crawl_job_schema_has_tenant_scope_leases_and_retry_metadata() -> None:
    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)
        inspector = inspect(engine)

        columns = {column["name"] for column in inspector.get_columns("crawl_jobs")}
        assert {
            "id", "tenant_id", "project_id", "requested_by", "requested_url",
            "idempotency_key", "status", "attempt_count", "max_attempts",
            "lease_owner", "lease_expires_at", "started_at", "completed_at",
            "error_code", "error_message", "created_at", "updated_at",
        } <= columns

        indexes = {index["name"] for index in inspector.get_indexes("crawl_jobs")}
        assert "ix_crawl_jobs_status_created_at" in indexes
        assert "ix_crawl_jobs_tenant_project_created_at" in indexes

        unique_constraints = {
            constraint["name"] for constraint in inspector.get_unique_constraints("crawl_jobs")
        }
        assert "uq_crawl_jobs_tenant_idempotency" in unique_constraints
    finally:
        engine.dispose()


def test_crawl_job_rejects_unknown_status_at_database_boundary() -> None:
    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)
        with engine.begin() as connection:
            try:
                connection.exec_driver_sql(
                    """
                    INSERT INTO crawl_jobs (
                        id, tenant_id, project_id, requested_by, requested_url,
                        status, attempt_count, max_attempts
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        str(uuid4()), str(uuid4()), str(uuid4()), str(uuid4()),
                        "https://example.com/", "queued", 0, 3,
                    ),
                )
            except IntegrityError:
                pass
            else:
                raise AssertionError("Database accepted an unsupported crawl job status.")
    finally:
        engine.dispose()
