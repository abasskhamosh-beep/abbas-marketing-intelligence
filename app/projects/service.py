"""Tenant-scoped project operations."""
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models import Membership, Project, User
from app.projects.schemas import ProjectCreate, ProjectUpdate


def _flush_or_conflict(db: Session) -> None:
    try:
        db.flush()
    except IntegrityError as exc:
        # Let the request-scoped transaction dependency roll back the failed flush.
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A project with this website URL already exists in this workspace.",
        ) from exc


def create_project(db: Session, membership: Membership, user: User, payload: ProjectCreate) -> Project:
    project = Project(
        tenant_id=membership.tenant_id,
        created_by=user.id,
        name=payload.name,
        website_url=payload.website_url,
    )
    db.add(project)
    _flush_or_conflict(db)
    return project


def list_projects(db: Session, membership: Membership) -> list[Project]:
    return list(
        db.scalars(
            select(Project)
            .where(Project.tenant_id == membership.tenant_id)
            .order_by(Project.created_at.desc(), Project.id)
        ).all()
    )


def get_project(db: Session, membership: Membership, project_id: UUID) -> Project:
    project = db.scalar(
        select(Project).where(
            Project.id == project_id,
            Project.tenant_id == membership.tenant_id,
        )
    )
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return project


def update_project(
    db: Session, membership: Membership, project_id: UUID, payload: ProjectUpdate
) -> Project:
    project = get_project(db, membership, project_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(project, field, value)
    _flush_or_conflict(db)
    return project


def delete_project(db: Session, membership: Membership, project_id: UUID) -> None:
    project = get_project(db, membership, project_id)
    db.delete(project)
    db.flush()
