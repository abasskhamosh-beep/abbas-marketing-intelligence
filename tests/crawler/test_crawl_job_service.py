"""Tenant-safe crawl job enqueue and read lifecycle tests."""
from datetime import UTC, datetime

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import models  # noqa: F401 - register ORM metadata
from app.db.base import Base
from app.db.models import CrawlJob, Membership, Project, Tenant, User
from app.crawler.job_service import (
    cancel_pending_crawl_job,
    claim_crawl_job,
    enqueue_crawl_job,
    list_crawl_jobs,
)


@pytest.fixture
def job_env():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db, db.begin():
        user = User(email="owner@example.com", password_hash="test-hash")
        other_user = User(email="other@example.com", password_hash="test-hash")
        tenant = Tenant(name="Workspace")
        other_tenant = Tenant(name="Other workspace")
        db.add_all([user, other_user, tenant, other_tenant])
        db.flush()
        membership = Membership(tenant_id=tenant.id, user_id=user.id, role="owner")
        other_membership = Membership(
            tenant_id=other_tenant.id, user_id=other_user.id, role="owner"
        )
        project = Project(
            tenant_id=tenant.id,
            created_by=user.id,
            name="Primary",
            website_url="https://example.com",
        )
        other_project = Project(
            tenant_id=other_tenant.id,
            created_by=other_user.id,
            name="Private",
            website_url="https://private.example",
        )
        db.add_all([membership, other_membership, project, other_project])
        db.flush()
        values = {
            "user_id": user.id,
            "other_user_id": other_user.id,
            "membership_id": membership.id,
            "other_membership_id": other_membership.id,
            "project_id": project.id,
            "other_project_id": other_project.id,
        }
    try:
        yield engine, values
    finally:
        engine.dispose()


def test_enqueue_creates_pending_job_for_registered_project_origin(job_env):
    engine, ids = job_env
    with Session(engine) as db, db.begin():
        membership = db.get(Membership, ids["membership_id"])
        user = db.get(User, ids["user_id"])
        job = enqueue_crawl_job(
            db, membership, user, ids["project_id"], "https://example.com/blog/"
        )
        assert job.status == "pending"
        assert job.tenant_id == membership.tenant_id
        assert job.project_id == ids["project_id"]
        assert job.requested_by == user.id
        assert job.attempt_count == 0
        assert job.max_attempts == 3


def test_enqueue_is_idempotent_and_rejects_key_reuse_with_different_payload(job_env):
    engine, ids = job_env
    with Session(engine) as db, db.begin():
        membership = db.get(Membership, ids["membership_id"])
        user = db.get(User, ids["user_id"])
        first = enqueue_crawl_job(
            db, membership, user, ids["project_id"],
            "https://example.com/a", idempotency_key="request-123",
        )
        repeated = enqueue_crawl_job(
            db, membership, user, ids["project_id"],
            "https://example.com/a", idempotency_key="request-123",
        )
        assert repeated.id == first.id
        with pytest.raises(ValueError, match="idempotency key"):
            enqueue_crawl_job(
                db, membership, user, ids["project_id"],
                "https://example.com/b", idempotency_key="request-123",
            )


def test_enqueue_rejects_cross_origin_and_cross_tenant_project(job_env):
    engine, ids = job_env
    with Session(engine) as db, db.begin():
        membership = db.get(Membership, ids["membership_id"])
        user = db.get(User, ids["user_id"])
        with pytest.raises(ValueError, match="same origin"):
            enqueue_crawl_job(
                db, membership, user, ids["project_id"], "https://attacker.example/"
            )
        with pytest.raises(HTTPException) as error:
            enqueue_crawl_job(
                db, membership, user, ids["other_project_id"],
                "https://private.example/",
            )
        assert error.value.status_code == 404


def test_enqueue_rejects_requester_not_in_membership(job_env):
    engine, ids = job_env
    with Session(engine) as db, db.begin():
        membership = db.get(Membership, ids["membership_id"])
        other_user = db.get(User, ids["other_user_id"])
        with pytest.raises(ValueError, match="requester"):
            enqueue_crawl_job(
                db, membership, other_user, ids["project_id"], "https://example.com/"
            )


def test_list_and_cancel_are_scoped_to_tenant_project_and_pending_state(job_env):
    engine, ids = job_env
    with Session(engine) as db, db.begin():
        membership = db.get(Membership, ids["membership_id"])
        user = db.get(User, ids["user_id"])
        job = enqueue_crawl_job(
            db, membership, user, ids["project_id"], "https://example.com/"
        )
        listed = list_crawl_jobs(db, membership, ids["project_id"])
        assert [item.id for item in listed] == [job.id]
        assert cancel_pending_crawl_job(db, membership, ids["project_id"], job.id)
        assert job.status == "cancelled"
        assert job.completed_at is not None
        assert not cancel_pending_crawl_job(db, membership, ids["project_id"], job.id)

 

def test_cancel_does_not_overwrite_a_job_claimed_by_another_session(job_env):
    engine, ids = job_env
    with Session(engine) as creator, creator.begin():
        membership = creator.get(Membership, ids["membership_id"])
        user = creator.get(User, ids["user_id"])
        job = enqueue_crawl_job(
            creator, membership, user, ids["project_id"], "https://example.com/"
        )
        job_id = job.id

    with Session(engine) as cancel_session, Session(engine) as worker_session:
        with worker_session.begin():
            claimed = claim_crawl_job(
                worker_session, job_id, "worker-race", now=datetime.now(UTC)
            )
            assert claimed is not None
        with cancel_session.begin():
            membership = cancel_session.get(Membership, ids["membership_id"])
            assert cancel_pending_crawl_job(
                cancel_session, membership, ids["project_id"], job_id
            ) is False

    with Session(engine) as verify, verify.begin():
        job = verify.get(CrawlJob, job_id)
        assert job.status == "running"
        assert job.lease_owner == "worker-race"

 

def test_enqueue_rejects_non_string_url_and_boolean_attempt_limit(job_env):
    engine, ids = job_env
    with Session(engine) as db, db.begin():
        membership = db.get(Membership, ids["membership_id"])
        user = db.get(User, ids["user_id"])
        with pytest.raises(ValueError, match="valid HTTP"):
            enqueue_crawl_job(
                db, membership, user, ids["project_id"], None
            )
        with pytest.raises(ValueError, match="max_attempts"):
            enqueue_crawl_job(
                db, membership, user, ids["project_id"], "https://example.com/",
                max_attempts=True,
            )
