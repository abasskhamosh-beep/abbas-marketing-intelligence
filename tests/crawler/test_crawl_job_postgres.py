"""PostgreSQL-specific queue claim concurrency tests."""
import os
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db import models  # noqa: F401 - register ORM metadata
from app.db.base import Base
from app.db.models import CrawlJob, Membership, Project, Tenant, User
from app.crawler.job_service import claim_next_crawl_job


DATABASE_URL = os.environ.get("AMI_DATABASE_URL")


@pytest.mark.skipif(not DATABASE_URL, reason="requires the PostgreSQL CI test database")
def test_skip_locked_claims_distinct_jobs_while_first_worker_holds_transaction():
    schema = f"ami_queue_test_{uuid4().hex}"
    raw_engine = create_engine(DATABASE_URL)
    try:
        with raw_engine.begin() as connection:
            connection.exec_driver_sql(f'CREATE SCHEMA "{schema}"')
        engine = raw_engine.execution_options(schema_translate_map={None: schema})
        Base.metadata.create_all(engine)

        with Session(engine) as setup, setup.begin():
            user = User(email=f"{uuid4().hex}@example.test", password_hash="test-hash")
            tenant = Tenant(name="Concurrent queue test")
            setup.add_all([user, tenant])
            setup.flush()
            setup.add(Membership(tenant_id=tenant.id, user_id=user.id, role="owner"))
            project = Project(
                tenant_id=tenant.id,
                created_by=user.id,
                name="Concurrent queue project",
                website_url="https://queue.example",
            )
            setup.add(project)
            setup.flush()
            jobs = [
                CrawlJob(
                    tenant_id=tenant.id,
                    project_id=project.id,
                    requested_by=user.id,
                    requested_url="https://queue.example/",
                    max_attempts=3,
                )
                for _ in range(2)
            ]
            setup.add_all(jobs)
            setup.flush()
            job_ids = {job.id for job in jobs}

        now = datetime.now(UTC)
        with Session(engine) as first_worker, first_worker.begin():
            first = claim_next_crawl_job(
                first_worker, "worker-one", lease_seconds=60, now=now
            )
            assert first is not None
            assert first.id in job_ids

            with Session(engine) as second_worker, second_worker.begin():
                second = claim_next_crawl_job(
                    second_worker, "worker-two", lease_seconds=60, now=now
                )
                assert second is not None
                assert second.id in job_ids
                assert second.id != first.id

        with Session(engine) as verify, verify.begin():
            states = list(verify.query(CrawlJob).order_by(CrawlJob.id))
            assert len(states) == 2
            assert {job.status for job in states} == {"running"}
            assert {job.lease_owner for job in states} == {"worker-one", "worker-two"}
    finally:
        with raw_engine.begin() as connection:
            connection.exec_driver_sql(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')
        raw_engine.dispose()
