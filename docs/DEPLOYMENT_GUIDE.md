# Deployment Guide — Abbas Marketing Intelligence

**Status:** Planned deployment baseline. No production deployment or container stack was observed in the audited branch.

## Environments

- Local development: isolated database and non-production credentials.
- Staging: production-like settings with sandbox integrations/test data.
- Production: private infrastructure, managed secrets, backups, monitoring and controlled release.

Never reuse production credentials in local or CI environments.

## Target components

- FastAPI API process.
- Celery worker process(es); scheduler only when required.
- PostgreSQL.
- Redis.
- Object storage for report artifacts.
- TLS reverse proxy/load balancer.
- Secret manager and centralized logs/metrics.

This is a target topology, not provisioned infrastructure.

## Configuration categories

| Category | Example | Handling |
|---|---|---|
| Runtime | APP_ENV | Non-secret |
| API | API_BASE_URL | Non-secret |
| Database | DATABASE_URL | Secret |
| Redis | REDIS_URL | Secret |
| Auth | signing key reference | Secret |
| Encryption | credential key reference | Secret |
| Storage | bucket/endpoint | Credentials secret |
| AI | provider/model/key reference | Optional; key secret |
| Integrations | OAuth secrets | Secret |

Final variable names and validation belong in implemented application settings. Never put real credentials in docs or source control. Add .env.example with placeholders only when configuration code exists.

## Local development target

1. Install supported Python runtime and dependencies.
2. Start PostgreSQL and Redis (Docker Compose may be used).
3. Set local-only environment variables.
4. Run Alembic migrations.
5. Start FastAPI.
6. Start Celery workers separately.
7. Run pytest and lint/type checks.

Current MVP instead uses SQLite and does not require PostgreSQL or Redis.

## CI/CD

Run tests/static checks on PRs, build immutable artifacts, deploy to staging after checks, run smoke/migration tests and require human approval for production promotion. Use gradual rollout and a documented rollback. Never automatically deploy a Draft PR.

## Database and recovery

Use Alembic. Verify backups before production migrations. Prefer expand/migrate/contract. Define RPO/RTO. Test restores regularly in isolation. Record migration duration and lock impact.

## Security and observability

TLS for external traffic; do not expose DB/Redis publicly. Restrict crawler worker egress. Use least-privilege service identities and secret rotation. Monitor request latency/errors, queue depth/retries, database/Redis health, provider quotas/freshness and crawler limits. Logs use correlation IDs and omit secrets.

## Release checklist

- [ ] CI and security gates pass on exact release commit.
- [ ] Migrations tested and backup verified.
- [ ] Secrets injected from secret manager.
- [ ] TLS/network restrictions verified.
- [ ] Health/readiness checks pass.
- [ ] Workers and queues healthy.
- [ ] Monitoring/alerts active.
- [ ] Rollback tested.
- [ ] Support/incident ownership assigned.
- [ ] No critical/high unresolved security findings.

## Current limitation

No verified Docker Compose, production infrastructure, PostgreSQL, Redis, automated backups, deployment workflow or production monitoring exists in the audited branch. Do not treat this document as evidence those components are deployed.
