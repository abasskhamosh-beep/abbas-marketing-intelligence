"""Tenant-safe crawl job request and history operations.

This module persists job intent only. It never fetches URLs, schedules work,
claims leases, or starts a worker in the API process.
"""
from datetime import UTC, datetime, timedelta
from urllib.parse import urlsplit
from uuid import UUID

from sqlalchemy import case, func, select, update
from sqlalchemy.orm import Session

from app.db.models import CrawlJob, Membership, User
from app.projects.service import get_project


def _origin(url: str) -> tuple[str, str, int]:
    """Return a normalized HTTP(S) origin, rejecting ambiguous URL forms."""
    if not isinstance(url, str):
        raise ValueError("Crawl URL must have a valid HTTP(S) origin.")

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
    if (
        isinstance(max_attempts, bool)
        or not isinstance(max_attempts, int)
        or not 1 <= max_attempts <= 10
    ):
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
    instant = datetime.now(UTC)
    result = db.execute(
        update(CrawlJob)
        .where(
            CrawlJob.id == job_id,
            CrawlJob.tenant_id == membership.tenant_id,
            CrawlJob.project_id == project_id,
            CrawlJob.status == "pending",
        )
        .values(
            status="cancelled",
            completed_at=instant,
            lease_owner=None,
            lease_expires_at=None,
            updated_at=instant,
        )
        .execution_options(synchronize_session=False)
    )
    db.expire_all()
    return result.rowcount == 1



def _lifecycle_now(now: datetime | None) -> datetime:
    value = now or datetime.now(UTC)
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Crawl lifecycle timestamps must be timezone-aware.")
    return value.astimezone(UTC)


def _validate_worker(worker_id: str, lease_seconds: int) -> str:
    if not isinstance(worker_id, str) or not worker_id.strip() or len(worker_id.strip()) > 128:
        raise ValueError("Crawl worker identity must contain 1 to 128 characters.")
    if isinstance(lease_seconds, bool) or not isinstance(lease_seconds, int) or not 1 <= lease_seconds <= 3600:
        raise ValueError("Crawl lease duration must be between 1 and 3600 seconds.")
    return worker_id.strip()


def _refresh_job(db: Session, job_id: UUID) -> CrawlJob | None:
    db.expire_all()
    return db.get(CrawlJob, job_id)


def _validate_attempt_count(attempt_count: int) -> int:
    if (
        isinstance(attempt_count, bool)
        or not isinstance(attempt_count, int)
        or attempt_count < 1
    ):
        raise ValueError("Crawl lease attempt_count must be a positive integer.")
    return attempt_count


def claim_crawl_job(
    db: Session,
    job_id: UUID,
    worker_id: str,
    lease_seconds: int = 60,
    now: datetime | None = None,
) -> CrawlJob | None:
    """Atomically claim one pending job by opaque ID; no queue or network work occurs."""
    owner = _validate_worker(worker_id, lease_seconds)
    instant = _lifecycle_now(now)
    result = db.execute(
        update(CrawlJob)
        .where(
            CrawlJob.id == job_id,
            CrawlJob.status == "pending",
            CrawlJob.attempt_count < CrawlJob.max_attempts,
        )
        .values(
            status="running",
            attempt_count=CrawlJob.attempt_count + 1,
            lease_owner=owner,
            lease_expires_at=instant + timedelta(seconds=lease_seconds),
            started_at=func.coalesce(CrawlJob.started_at, instant),
            completed_at=None,
            updated_at=instant,
        )
        .execution_options(synchronize_session=False)
    )
    if result.rowcount != 1:
        return None
    return _refresh_job(db, job_id)


def claim_next_crawl_job(
    db: Session,
    worker_id: str,
    lease_seconds: int = 60,
    now: datetime | None = None,
) -> CrawlJob | None:
    """Claim the oldest pending job with PostgreSQL row-lock skipping."""
    if db.get_bind().dialect.name != "postgresql":
        raise RuntimeError("Claim-next queue polling requires PostgreSQL row-lock semantics.")
    owner = _validate_worker(worker_id, lease_seconds)
    instant = _lifecycle_now(now)
    candidate_id = db.scalar(
        select(CrawlJob.id)
        .where(
            CrawlJob.status == "pending",
            CrawlJob.attempt_count < CrawlJob.max_attempts,
        )
        .order_by(CrawlJob.created_at.asc(), CrawlJob.id.asc())
        .with_for_update(skip_locked=True)
        .limit(1)
    )
    if candidate_id is None:
        return None
    # The selected row lock remains held by this transaction through the
    # conditional state update. Commit before doing any external work.
    return claim_crawl_job(db, candidate_id, owner, lease_seconds, instant)


def renew_crawl_job_lease(
    db: Session,
    job_id: UUID,
    worker_id: str,
    attempt_count: int,
    lease_seconds: int = 60,
    now: datetime | None = None,
) -> bool:
    """Renew only the current worker's live lease and matching attempt generation."""
    owner = _validate_worker(worker_id, lease_seconds)
    generation = _validate_attempt_count(attempt_count)
    instant = _lifecycle_now(now)
    result = db.execute(
        update(CrawlJob)
        .where(
            CrawlJob.id == job_id,
            CrawlJob.status == "running",
            CrawlJob.lease_owner == owner,
            CrawlJob.attempt_count == generation,
            CrawlJob.lease_expires_at > instant,
        )
        .values(
            lease_expires_at=instant + timedelta(seconds=lease_seconds),
            updated_at=instant,
        )
        .execution_options(synchronize_session=False)
    )
    if result.rowcount == 1:
        db.expire_all()
        return True
    return False


def complete_crawl_job(
    db: Session,
    job_id: UUID,
    worker_id: str,
    attempt_count: int,
    now: datetime | None = None,
) -> bool:
    """Mark success only for the owner of this unexpired lease generation."""
    owner = _validate_worker(worker_id, 60)
    generation = _validate_attempt_count(attempt_count)
    instant = _lifecycle_now(now)
    result = db.execute(
        update(CrawlJob)
        .where(
            CrawlJob.id == job_id,
            CrawlJob.status == "running",
            CrawlJob.lease_owner == owner,
            CrawlJob.attempt_count == generation,
            CrawlJob.lease_expires_at > instant,
        )
        .values(
            status="succeeded",
            completed_at=instant,
            lease_owner=None,
            lease_expires_at=None,
            error_code=None,
            error_message=None,
            updated_at=instant,
        )
        .execution_options(synchronize_session=False)
    )
    if result.rowcount == 1:
        db.expire_all()
        return True
    return False


def fail_crawl_job(
    db: Session,
    job_id: UUID,
    worker_id: str,
    attempt_count: int,
    error_code: str,
    error_message: str | None = None,
    now: datetime | None = None,
) -> bool:
    """Record a bounded failure only for the matching live lease generation."""
    owner = _validate_worker(worker_id, 60)
    generation = _validate_attempt_count(attempt_count)
    instant = _lifecycle_now(now)
    if (
        not isinstance(error_code, str)
        or not error_code.strip()
        or len(error_code.strip()) > 64
        or any(not (char.isalnum() or char in "_-.") for char in error_code.strip())
    ):
        raise ValueError("Crawl error code must be 1 to 64 safe identifier characters.")
    if error_message is not None and (
        not isinstance(error_message, str) or len(error_message) > 2000
    ):
        raise ValueError("Crawl error message must not exceed 2000 characters.")
    safe_message = (
        "".join(char for char in error_message if char in "\n\t" or ord(char) >= 32)
        if error_message is not None
        else None
    )
    retry = CrawlJob.attempt_count < CrawlJob.max_attempts
    result = db.execute(
        update(CrawlJob)
        .where(
            CrawlJob.id == job_id,
            CrawlJob.status == "running",
            CrawlJob.lease_owner == owner,
            CrawlJob.attempt_count == generation,
            CrawlJob.lease_expires_at > instant,
        )
        .values(
            status=case((retry, "pending"), else_="failed"),
            completed_at=case((retry, None), else_=instant),
            lease_owner=None,
            lease_expires_at=None,
            error_code=error_code.strip(),
            error_message=safe_message,
            updated_at=instant,
        )
        .execution_options(synchronize_session=False)
    )
    if result.rowcount == 1:
        db.expire_all()
        return True
    return False


def recover_expired_crawl_job(
    db: Session,
    job_id: UUID,
    now: datetime | None = None,
) -> bool:
    """Requeue an expired lease, or fail it when its bounded attempts are exhausted."""
    instant = _lifecycle_now(now)
    retry = CrawlJob.attempt_count < CrawlJob.max_attempts
    result = db.execute(
        update(CrawlJob)
        .where(
            CrawlJob.id == job_id,
            CrawlJob.status == "running",
            CrawlJob.lease_expires_at <= instant,
        )
        .values(
            status=case((retry, "pending"), else_="failed"),
            completed_at=case((retry, None), else_=instant),
            lease_owner=None,
            lease_expires_at=None,
            error_code="lease_expired",
            error_message="Worker lease expired before completion.",
            updated_at=instant,
        )
        .execution_options(synchronize_session=False)
    )
    if result.rowcount == 1:
        db.expire_all()
        return True
    return False
