"""Versioned, tenant-scoped project API."""
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.crawler.audit_schemas import SEOAuditRunRead
from app.crawler.audit_service import list_audit_runs
from app.db.models import Membership
from app.db.session import get_session
from app.identity.dependencies import AuthContext, require_csrf
from app.projects import service
from app.projects.schemas import ProjectCreate, ProjectRead, ProjectUpdate
from app.tenancy.dependencies import get_current_membership, require_current_roles

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])
legacy_router = APIRouter(tags=["legacy-projects"])
DEPRECATION_HEADERS = {
    "Deprecation": "true",
    "Link": '</api/v1/projects>; rel="successor-version"',
}


@router.get("")
def list_tenant_projects(
    db: Session = Depends(get_session),
    membership: Membership = Depends(get_current_membership),
) -> dict:
    return {"projects": [ProjectRead.model_validate(p).model_dump(mode="json") for p in service.list_projects(db, membership)]}


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ProjectRead)
def create_tenant_project(
    payload: ProjectCreate,
    db: Session = Depends(get_session),
    auth: AuthContext = Depends(require_csrf),
    membership: Membership = Depends(require_current_roles("owner", "admin", "member")),
) -> ProjectRead:
    return service.create_project(db, membership, auth.user, payload)


@router.get("/{project_id}", response_model=ProjectRead)
def read_tenant_project(
    project_id: UUID,
    db: Session = Depends(get_session),
    membership: Membership = Depends(get_current_membership),
) -> ProjectRead:
    return service.get_project(db, membership, project_id)


@router.get("/{project_id}/audits", response_model=list[SEOAuditRunRead])
def read_project_audit_history(
    project_id: UUID,
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_session),
    membership: Membership = Depends(get_current_membership),
) -> list[SEOAuditRunRead]:
    return [
        SEOAuditRunRead.model_validate(item)
        for item in list_audit_runs(db, membership, project_id, limit)
    ]


@router.patch("/{project_id}", response_model=ProjectRead)
def patch_tenant_project(
    project_id: UUID,
    payload: ProjectUpdate,
    db: Session = Depends(get_session),
    membership: Membership = Depends(require_current_roles("owner", "admin", "member")),
    _: AuthContext = Depends(require_csrf),
) -> ProjectRead:
    return service.update_project(db, membership, project_id, payload)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_tenant_project(
    project_id: UUID,
    db: Session = Depends(get_session),
    membership: Membership = Depends(require_current_roles("owner", "admin")),
    _: AuthContext = Depends(require_csrf),
) -> Response:
    service.delete_project(db, membership, project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@legacy_router.get("/api/projects", include_in_schema=False)
def legacy_list_projects(
    response: Response,
    db: Session = Depends(get_session),
    membership: Membership = Depends(get_current_membership),
) -> list[dict]:
    response.headers.update(DEPRECATION_HEADERS)
    return [
        {"id": str(p.id), "name": p.name, "website_url": p.website_url, "created_at": p.created_at}
        for p in service.list_projects(db, membership)
    ]


@legacy_router.post("/api/projects", status_code=status.HTTP_201_CREATED, include_in_schema=False)
def legacy_create_project(
    payload: ProjectCreate,
    response: Response,
    db: Session = Depends(get_session),
    auth: AuthContext = Depends(require_csrf),
    membership: Membership = Depends(require_current_roles("owner", "admin", "member")),
) -> dict:
    project = service.create_project(db, membership, auth.user, payload)
    response.headers.update(DEPRECATION_HEADERS)
    return {
        "id": str(project.id),
        "name": project.name,
        "website_url": project.website_url,
        "created_at": project.created_at,
    }
