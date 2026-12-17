"""Create durable tenant-scoped crawl job lifecycle records.

Revision ID: 0005_crawl_jobs
Revises: 0004_seo_audit_runs
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0005_crawl_jobs"
down_revision: Union[str, None] = "0004_seo_audit_runs"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "crawl_jobs",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("tenant_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("project_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("requested_by", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("requested_url", sa.String(length=2048), nullable=False),
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("attempt_count", sa.Integer(), nullable=False),
        sa.Column("max_attempts", sa.Integer(), nullable=False),
        sa.Column("lease_owner", sa.String(length=128), nullable=True),
        sa.Column("lease_expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_code", sa.String(length=64), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False,
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'running', 'succeeded', 'failed', 'cancelled')",
            name="ck_crawl_jobs_status",
        ),
        sa.CheckConstraint("attempt_count >= 0", name="ck_crawl_jobs_attempt_count_nonnegative"),
        sa.CheckConstraint("max_attempts >= 1", name="ck_crawl_jobs_max_attempts_positive"),
        sa.ForeignKeyConstraint(
            ["tenant_id"], ["tenants.id"], name="fk_crawl_jobs_tenant_id_tenants",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["project_id"], ["projects.id"], name="fk_crawl_jobs_project_id_projects",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["requested_by"], ["users.id"], name="fk_crawl_jobs_requested_by_users",
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_crawl_jobs"),
        sa.UniqueConstraint(
            "tenant_id", "idempotency_key", name="uq_crawl_jobs_tenant_idempotency"
        ),
    )
    op.create_index(
        "ix_crawl_jobs_status_created_at", "crawl_jobs", ["status", "created_at"]
    )
    op.create_index(
        "ix_crawl_jobs_tenant_project_created_at",
        "crawl_jobs",
        ["tenant_id", "project_id", "created_at"],
    )


def downgrade() -> None:
    bind = op.get_bind()
    existing = bind.execute(sa.text("SELECT COUNT(*) FROM crawl_jobs")).scalar_one()
    if existing:
        raise RuntimeError(
            "Cannot downgrade crawl jobs while crawl job rows exist; "
            "export or explicitly migrate those records before retrying. "
            "No crawl job data has been changed."
        )
    op.drop_index("ix_crawl_jobs_tenant_project_created_at", table_name="crawl_jobs")
    op.drop_index("ix_crawl_jobs_status_created_at", table_name="crawl_jobs")
    op.drop_table("crawl_jobs")
