"""Convert projects to UUID-keyed tenant-owned records.

Revision ID: 0003_tenant_scoped_projects
Revises: 0002_identity_tenancy
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003_tenant_scoped_projects"
down_revision: Union[str, None] = "0002_identity_tenancy"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    existing = bind.execute(sa.text("SELECT COUNT(*) FROM projects")).scalar_one()
    if existing:
        raise RuntimeError(
            "Cannot migrate legacy projects automatically: explicit tenant mapping "
            "and user ownership mapping are required before applying "
            "0003_tenant_scoped_projects. Existing rows have been preserved."
        )

    inspector = sa.inspect(bind)
    primary_key = inspector.get_pk_constraint("projects")
    primary_key_name = primary_key.get("name") or "projects_pkey"

    op.drop_constraint("uq_projects_website_url", "projects", type_="unique")
    op.drop_constraint(primary_key_name, "projects", type_="primary")
    op.drop_column("projects", "id")

    op.add_column(
        "projects",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
    )
    op.add_column(
        "projects",
        sa.Column("tenant_id", sa.Uuid(as_uuid=True), nullable=False),
    )
    op.add_column(
        "projects",
        sa.Column("created_by", sa.Uuid(as_uuid=True), nullable=False),
    )
    op.add_column(
        "projects",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_primary_key("pk_projects", "projects", ["id"])
    op.create_foreign_key(
        "fk_projects_tenant_id_tenants",
        "projects",
        "tenants",
        ["tenant_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_projects_created_by_users",
        "projects",
        "users",
        ["created_by"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_unique_constraint(
        "uq_projects_tenant_website_url", "projects", ["tenant_id", "website_url"]
    )
    op.create_index(
        "ix_projects_tenant_created_at", "projects", ["tenant_id", "created_at"]
    )


def downgrade() -> None:
    bind = op.get_bind()
    duplicate_url = bind.execute(
        sa.text(
            "SELECT website_url FROM projects GROUP BY website_url "
            "HAVING COUNT(*) > 1 LIMIT 1"
        )
    ).first()
    if duplicate_url is not None:
        raise RuntimeError(
            "Cannot downgrade projects: duplicate website URLs exist across tenants; "
            "global URL uniqueness cannot be restored without an explicit resolution."
        )

    op.drop_index("ix_projects_tenant_created_at", table_name="projects")
    op.drop_constraint("uq_projects_tenant_website_url", "projects", type_="unique")
    op.drop_constraint(
        "fk_projects_created_by_users", "projects", type_="foreignkey"
    )
    op.drop_constraint(
        "fk_projects_tenant_id_tenants", "projects", type_="foreignkey"
    )
    op.drop_constraint("pk_projects", "projects", type_="primary")
    op.drop_column("projects", "updated_at")
    op.drop_column("projects", "created_by")
    op.drop_column("projects", "tenant_id")
    op.drop_column("projects", "id")
    op.add_column(
        "projects",
        sa.Column("id", sa.Integer(), sa.Identity(), nullable=False),
    )
    op.create_primary_key("projects_pkey", "projects", ["id"])
    op.create_unique_constraint(
        "uq_projects_website_url", "projects", ["website_url"]
    )
