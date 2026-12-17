# Deployment Guide — Abbas Marketing Intelligence

**Status:** Development/staging guidance only. No production deployment has been performed.

## Implemented application requirements

- Python 3.11 or newer.
- FastAPI application with lifespan-managed database engine.
- PostgreSQL for production; `AMI_DATABASE_URL` must use PostgreSQL.
- `AMI_SECRET_KEY` is required in production and must contain at least 32 characters.
- Alembic migrations are the only supported schema-change mechanism.
- CI currently provisions PostgreSQL 16 and runs Ruff plus pytest.

The local development configuration may fall back to SQLite when `AMI_DATABASE_URL` is not supplied. This fallback is not the production database configuration.

## Local development

1. Create and activate a Python virtual environment.
2. Install development dependencies with `pip install -e ".[dev]"`.
3. Start a local PostgreSQL database.
4. Set `AMI_DATABASE_URL` to a PostgreSQL connection URL.
5. Run `alembic upgrade head`.
6. Run `ruff check .` and `pytest`.
7. Start the API with `uvicorn app.main:app --reload`.

Do not use real production credentials in local development or CI.

## Environment configuration

| Variable | Required | Purpose |
|---|---|---|
| `AMI_APP_ENV` | Production only | Set to `production` to enable production validation and secure cookies |
| `AMI_DATABASE_URL` | Production | PostgreSQL connection URL |
| `AMI_SECRET_KEY` | Production | Random secret, at least 32 characters |
| `AMI_DB_PATH` | Optional local | SQLite fallback path for development |

Use a secret manager for production values. Never commit credentials or paste them into issue/PR descriptions.

## Current CI

The GitHub Actions workflow:
- Runs on push to `main` and `feature/**`, and on pull requests.
- Starts a PostgreSQL 16 service container.
- Installs the package and pinned development dependencies.
- Runs Ruff lint.
- Runs the full pytest suite.

A green CI run does not prove production readiness.

## Not provisioned

The following are future deployment components, not implemented or verified:
- Container image and Docker Compose stack.
- Managed PostgreSQL, Redis or Celery workers.
- Object storage.
- TLS reverse proxy/load balancer.
- Secret manager integration and automated secret rotation.
- Centralized logs, metrics, tracing and alerting.
- Automated backups and restore drills.
- Staging/production deployment workflow and rollback automation.

## Migration safety

- Always test migrations against a disposable PostgreSQL database before release.
- The tenant-project migration refuses to proceed when legacy project rows exist without explicit tenant/user mapping.
- Downgrade refuses to change the project schema while tenant-owned project rows exist.
- Never delete or reassign legacy data as an implicit migration side effect.
- Define backup, RPO and RTO requirements and verify restore before production migrations.

## Release checklist

- [ ] CI passes on the exact release commit.
- [ ] Independent security/code review is completed.
- [ ] Rate limiting, account recovery and MFA decisions are resolved.
- [ ] Migrations and rollback strategy are reviewed.
- [ ] Backup and restore are tested.
- [ ] Secrets are injected from a secret manager.
- [ ] TLS and network restrictions are verified.
- [ ] Monitoring and alerting are active.
- [ ] Rollback is tested.
- [ ] No critical/high security findings remain.
- [ ] Human release approval is recorded.

## Current limitation

This repository branch is not a production deployment. Do not point public customer traffic at it or treat this guide as evidence that hosting, monitoring, backups or deployment infrastructure exists.
