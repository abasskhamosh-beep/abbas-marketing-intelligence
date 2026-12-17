"""Tenant-safe persistence and retrieval for completed SEO analyses."""
from urllib.parse import urlsplit
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crawler.seo_analyzer import SEOAuditResult
from app.db.models import Membership, Project, SEOAuditRun, User
from app.projects.service import get_project


def _origin(url: str) -> tuple[str, str, int]:
    try:
        parsed = urlsplit(url)
        scheme = parsed.scheme.lower()
        host = (parsed.hostname or "").encode("idna").decode("ascii").lower()
        port = parsed.port or (443 if scheme == "https" else 80)
    except (UnicodeError, ValueError) as exc:
        raise ValueError("Audit source URL must have a valid HTTP(S) origin.") from exc
    if (
        scheme not in {"http", "https"}
        or not host
        or parsed.username is not None
        or parsed.password is not None
        or parsed.fragment
    ):
        raise ValueError("Audit source URL must have a valid HTTP(S) origin.")
    return scheme, host, port


def create_audit_run(
    db: Session,
    membership: Membership,
    user: User,
    project_id: UUID,
    result: SEOAuditResult,
) -> SEOAuditRun:
    """Persist a completed analysis only for the registered project's origin."""
    if membership.user_id != user.id:
        raise ValueError("Audit creator must belong to the selected tenant membership.")
    project = get_project(db, membership, project_id)
    if _origin(result.source_url) != _origin(project.website_url):
        raise ValueError("Audit result source must have the same origin as the registered project.")

    audit = SEOAuditRun(
        tenant_id=membership.tenant_id,
        project_id=project.id,
        created_by=user.id,
        source_url=result.source_url,
        title=result.title,
        meta_description=result.meta_description,
        canonical_url=result.canonical_url,
        h1_count=result.h1_count,
        word_count=result.word_count,
        findings=[finding.model_dump(mode="json") for finding in result.findings],
    )
    db.add(audit)
    db.flush()
    return audit


def list_audit_runs(
    db: Session, membership: Membership, project_id: UUID, limit: int = 20
) -> list[SEOAuditRun]:
    """Return only audit history belonging to the caller's tenant and project."""
    get_project(db, membership, project_id)
    return list(
        db.scalars(
            select(SEOAuditRun)
            .where(
                SEOAuditRun.tenant_id == membership.tenant_id,
                SEOAuditRun.project_id == project_id,
            )
            .order_by(SEOAuditRun.created_at.desc(), SEOAuditRun.id.desc())
            .limit(limit)
        ).all()
    )
