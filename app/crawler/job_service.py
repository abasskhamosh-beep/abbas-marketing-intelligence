"""Tenant-safe crawl job request and history operations.

This module persists job intent only. It never fetches URLs, schedules work,
claims leases, or starts a worker in the API process.
"""
from datetime import UTC, datetime
from urllib.parse import urlsplit
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import CrawlJob, Membership, User
from app.projects.service import get_project


def _origin(url: str) -> tuple[str, str, int]:
    """Return a normalized HTTP(S) origin, rejecting ambiguous URL forms."""
    try:
        parsed = urlsplit(url)
        scheme = parsed.scheme.lower()
        host = (parsed.hostname or "").encode("idna").decode("ascii").lower()
        port = parsed.port or (443 if scheme == "https" else 80)
    except (AttributeError, UnicodeError, ValueError) as exc:
        raise ValueError("Crawl URL must have a valid HTTP(S) origin.") from exc

    if (
        not isinstance(url, str)
        or len(url) > 2048
        or scheme not in {"http", "https"}
        or not host
        or parsed.username is not None
        or parsed.password is not None
        or parsed.fragment
    ):
        raise ValueError("Crawl URL must have a valid HTTP(S) origin.")
    return scheme, host, port


def enqueue_crawl_job(
    db: Session,
    membership: Membership,
    user: User,
    project_id: UUID,
    requested_url: str,
    idempotency_key: str | None = None,
    max_attempts: int = 3,
) -> CrawlJob:
    """Persist one pending job for a member and a URL on their project's origin."""
    if membership.user_id != user.id:
        raise ValueError("Crawl requester must belong to the selected tenant membership.")
    if not 1 <= max_attempts <= 10:
        raise ValueError("Crawl max_attempts must be between 1 and 10.")

    project = get_project(db, membership, project_id)
    if _origin(requested_url) != _origin(project.website_url):
        raise ValueError("Crawl URL must have the same origin as the registered project.")

    normalized_key = idempotency_key.strip() if idempotency_key is not None else None
    if normalized_key is not None and (
        not normalized_key or len(normalized_key) > 128
    ):
        raise ValueError("Crawl idempotency key must contain 1 to 128 characters.")

    if normalized_key is not None:
        existing = db.scalar(
            select(CrawlJob).where(
                CrawlJob.tenant_id == membership.tenant_id,
                CrawlJob.idempotency_key == normalized_key,
            )
        )
        if existing is not None:
            if existing.project_id != project.id or existing.requested_url != requested_url:
                raise ValueError("Crawl idempotency key was already used with a different payload.")
            return existing

    job = CrawlJob(
        tenant_id=membership.tenant_id,
        project_id=project.id,
        requested_by=user.id,
        requested_url=requested_url,
        idempotency_key=normalized_key,
        max_attempts=max_attempts,
    )
    db.add(job)
    db.flush()
    return job


def list_crawl_jobs(
    db: Session, membership: Membership, project_id: UUID, limit: int = 20
) -> list[CrawlJob]:
    """List job metadata only for the selected tenant-owned project."""
    if not 1 <= limit <= 100:
        raise ValueError("Crawl job history limit must be between 1 and 100.")
    get_project(db, membership, project_id)
    return list(
        db.scalars(
            select(CrawlJob)
            .where(
                CrawlJob.tenant_id == membership.tenant_id,
                CrawlJob.project_id == project_id,
            )
            .order_by(CrawlJob.created_at.desc(), CrawlJob.id.desc())
            .limit(limit)
        ).all()
    )


def cancel_pending_crawl_job(
    db: Session, membership: Membership, project_id: UUID, job_id: UUID
) -> bool:
    """Cancel a pending job; running or terminal jobs are left unchanged."""
    get_project(db, membership, project_id)
    job = db.scalar(
        select(CrawlJob).where(
            CrawlJob.id == job_id,
            CrawlJob.tenant_id == membership.tenant_id,
            CrawlJob.project_id == project_id,
        )
    )
    if job is None or job.status != "pending":
        return False

    job.status = "cancelled"
    job.completed_at = datetime.now(UTC)
    job.lease_owner = None
    job.lease_expires_at = None
    db.flush()
    return True
