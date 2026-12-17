"""Atomic crawl job lease and worker lifecycle tests."""
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import models  # noqa: F401 - register ORM metadata
from app.db.base import Base
from app.db.models import CrawlJob, Membership, Project, Tenant, User
import app.crawler.job_service as job_service


def _lifecycle_call(name, *args, **kwargs):
    operation = getattr(job_service, name, None)
    assert callable(operation), f"job_service.{name} must be implemented"
    return operation(*args, **kwargs)


def claim_crawl_job(*args, **kwargs):
    return _lifecycle_call("claim_crawl_job", *args, **kwargs)


def complete_crawl_job(*args, **kwargs):
    return _lifecycle_call("complete_crawl_job", *args, **kwargs)


def fail_crawl_job(*args, **kwargs):
    return _lifecycle_call("fail_crawl_job", *args, **kwargs)


def recover_expired_crawl_job(*args, **kwargs):
    return _lifecycle_call("recover_expired_crawl_job", *args, **kwargs)


def renew_crawl_job_lease(*args, **kwargs):
    return _lifecycle_call("renew_crawl_job_lease", *args, **kwargs)


@pytest.fixture
def lifecycle_env():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db, db.begin():
        user = User(email="worker-owner@example.com", password_hash="test-hash")
        tenant = Tenant(name="Worker workspace")
        db.add_all([user, tenant])
        db.flush()
        membership = Membership(tenant_id=tenant.id, user_id=user.id, role="owner")
        project = Project(
            tenant_id=tenant.id,
            created_by=user.id,
            name="Worker project",
            website_url="https://worker.example",
        )
        db.add_all([membership, project])
        db.flush()
        job = CrawlJob(
            tenant_id=tenant.id,
            project_id=project.id,
            requested_by=user.id,
            requested_url="https://worker.example/",
            max_attempts=2,
        )
        db.add(job)
        db.flush()
        job_id = job.id
    try:
        yield engine, job_id
    finally:
        engine.dispose()


def test_only_pending_job_can_be_claimed_and_attempt_is_counted(lifecycle_env):
    engine, job_id = lifecycle_env
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)
    with Session(engine) as db, db.begin():
        job = claim_crawl_job(db, job_id, "worker-a", lease_seconds=30, now=now)
        assert job is not None
        assert job.status == "running"
        assert job.lease_owner == "worker-a"
        assert job.lease_expires_at.replace(tzinfo=UTC) == now + timedelta(seconds=30)
        assert job.attempt_count == 1
        assert claim_crawl_job(db, job_id, "worker-b", now=now) is None


def test_lease_owner_can_renew_but_expired_or_other_worker_cannot(lifecycle_env):
    engine, job_id = lifecycle_env
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)
    with Session(engine) as db, db.begin():
        claim_crawl_job(db, job_id, "worker-a", lease_seconds=30, now=now)
        assert renew_crawl_job_lease(
            db, job_id, "worker-b", attempt_count=1, lease_seconds=30, now=now + timedelta(seconds=5)
        ) is False
        assert renew_crawl_job_lease(
            db, job_id, "worker-a", attempt_count=1, lease_seconds=45, now=now + timedelta(seconds=5)
        ) is True
        assert renew_crawl_job_lease(
            db, job_id, "worker-a", attempt_count=1, lease_seconds=45, now=now + timedelta(seconds=60)
        ) is False


def test_only_current_lease_owner_can_complete_and_completion_clears_lease(lifecycle_env):
    engine, job_id = lifecycle_env
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)
    with Session(engine) as db, db.begin():
        claim_crawl_job(db, job_id, "worker-a", now=now)
        assert complete_crawl_job(
            db, job_id, "worker-b", attempt_count=1, now=now + timedelta(seconds=1)
        ) is False
        assert complete_crawl_job(
            db, job_id, "worker-a", attempt_count=1, now=now + timedelta(seconds=1)
        ) is True
        job = db.get(CrawlJob, job_id)
        assert job.status == "succeeded"
        assert job.completed_at is not None
        assert job.lease_owner is None
        assert job.lease_expires_at is None


def test_failure_retries_until_attempt_limit_then_becomes_terminal(lifecycle_env):
    engine, job_id = lifecycle_env
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)
    with Session(engine) as db, db.begin():
        claim_crawl_job(db, job_id, "worker-a", now=now)
        assert fail_crawl_job(
            db, job_id, "worker-a", 1, "fetch_timeout", "Request timed out",
            now=now + timedelta(seconds=1),
        ) is True
        job = db.get(CrawlJob, job_id)
        assert job.status == "pending"
        assert job.completed_at is None
        assert job.error_code == "fetch_timeout"
        claim_crawl_job(db, job_id, "worker-b", now=now + timedelta(seconds=2))
        assert fail_crawl_job(
            db, job_id, "worker-b", 2, "fetch_timeout", "Request timed out",
            now=now + timedelta(seconds=3),
        ) is True
        assert job.status == "failed"
        assert job.completed_at is not None
        assert job.lease_owner is None


def test_expired_lease_is_requeued_or_failed_at_attempt_limit(lifecycle_env):
    engine, job_id = lifecycle_env
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)
    with Session(engine) as db, db.begin():
        claim_crawl_job(db, job_id, "worker-a", lease_seconds=5, now=now)
        assert recover_expired_crawl_job(
            db, job_id, now=now + timedelta(seconds=6)
        ) is True
        job = db.get(CrawlJob, job_id)
        assert job.status == "pending"
        assert job.lease_owner is None
        claim_crawl_job(db, job_id, "worker-b", lease_seconds=5, now=now + timedelta(seconds=7))
        assert recover_expired_crawl_job(
            db, job_id, now=now + timedelta(seconds=13)
        ) is True
        assert job.status == "failed"
        assert job.completed_at is not None
        assert recover_expired_crawl_job(
            db, job_id, now=now + timedelta(seconds=20)
        ) is False


def test_lifecycle_rejects_invalid_worker_and_lease_inputs(lifecycle_env):
    engine, job_id = lifecycle_env
    with Session(engine) as db, db.begin():
        with pytest.raises(ValueError, match="worker"):
            claim_crawl_job(db, job_id, " ", now=datetime.now(UTC))
        with pytest.raises(ValueError, match="lease"):
            claim_crawl_job(db, job_id, "worker-a", lease_seconds=0, now=datetime.now(UTC))


def test_stale_attempt_cannot_complete_a_reclaimed_lease(lifecycle_env):
    engine, job_id = lifecycle_env
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)
    with Session(engine) as db, db.begin():
        first = claim_crawl_job(db, job_id, "same-worker-id", lease_seconds=5, now=now)
        assert first.attempt_count == 1
        assert recover_expired_crawl_job(
            db, job_id, now=now + timedelta(seconds=6)
        ) is True
        second = claim_crawl_job(
            db, job_id, "same-worker-id", lease_seconds=30,
            now=now + timedelta(seconds=7),
        )
        assert second.attempt_count == 2
        assert renew_crawl_job_lease(
            db, job_id, "same-worker-id", attempt_count=1,
            now=now + timedelta(seconds=8),
        ) is False
        assert renew_crawl_job_lease(
            db, job_id, "same-worker-id", attempt_count=2,
            now=now + timedelta(seconds=8),
        ) is True
        assert complete_crawl_job(
            db, job_id, "same-worker-id", attempt_count=1,
            now=now + timedelta(seconds=8),
        ) is False
        assert complete_crawl_job(
            db, job_id, "same-worker-id", attempt_count=2,
            now=now + timedelta(seconds=8),
        ) is True


def test_failure_from_stale_attempt_cannot_fail_new_lease(lifecycle_env):
    engine, job_id = lifecycle_env
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)
    with Session(engine) as db, db.begin():
        claim_crawl_job(db, job_id, "worker-a", lease_seconds=5, now=now)
        recover_expired_crawl_job(db, job_id, now=now + timedelta(seconds=6))
        claim_crawl_job(db, job_id, "worker-a", now=now + timedelta(seconds=7))
        assert fail_crawl_job(
            db, job_id, "worker-a", 1, "stale_failure", "old attempt",
            now=now + timedelta(seconds=8),
        ) is False
