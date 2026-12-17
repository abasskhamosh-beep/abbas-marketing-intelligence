# SaaS Foundation Implementation Plan

> For implementation: execute task-by-task using the Superpowers executing-plans workflow. Track each step with checkboxes.

**Goal:** Convert the current unauthenticated SQLite MVP into the first secure tenant-aware backend foundation without breaking the existing skills catalog.

**Architecture:** Keep a modular FastAPI monolith. Introduce PostgreSQL, SQLAlchemy and Alembic, then add identity, tenant membership and server-side authorization. Preserve read-only skill discovery and migrate project APIs under a versioned contract.

**Tech Stack:** Python 3.11+, FastAPI, Pydantic, SQLAlchemy 2.x, Alembic, PostgreSQL, pytest and GitHub Actions. Redis/Celery are deferred until a background-job feature is ready.

**Spec:** docs/PRODUCT_REQUIREMENTS.md; docs/SYSTEM_ARCHITECTURE.md; docs/DATABASE_DESIGN.md; docs/API_SPECIFICATION.md; docs/SECURITY_PLAN.md.

## Global Constraints
- Do not modify main or merge PR #1 without explicit approval.
- Preserve the current skills catalog and its read-only behavior.
- No public customer data endpoint may remain unauthenticated after tenant foundation is enabled.
- Derive tenant scope from authenticated membership; never trust a client-provided tenant_id.
- Keep external integrations, crawler, AI execution and mutations out of this phase.
- Do not silently discard SQLite project data; document/import it only through an explicit migration path.
- Keep AI optional for core account/project operations.
- Every schema change must use an Alembic migration.
- Do not claim production readiness from unit tests alone.

## Review Focus
- Anonymous access to project endpoints must be denied after auth is introduced; add API tests.
- Cross-tenant IDs must not expose or modify another tenant's data; add negative authorization tests.
- Missing or revoked membership must deny access; add service/API tests.
- Migrations from empty and prior schemas must be deterministic; add migration tests.
- Existing catalog endpoints must remain read-only and functional; retain regression tests.

---

### Task 1: Application lifecycle and configuration

**Files:** Modify app/main.py and pyproject.toml. Create app/core/config.py and tests/test_lifecycle.py.

**Interfaces:** Typed settings loaded from environment; FastAPI lifespan context; current route behavior preserved.

- [x] Write lifecycle/config tests: clean startup/shutdown, invalid required config, local defaults without production secrets.
- [x] Run pytest tests/test_lifecycle.py -q and confirm expected failures.
- [x] Implement validated settings and replace deprecated on_event startup with lifespan.
- [x] Run pytest -q; existing and new tests must pass.
- Verification: GitHub Actions run #69 completed successfully: 14 passed, 1 Starlette/httpx deprecation warning.
- [x] Commit: refactor: use validated settings and FastAPI lifespan.

### Task 2: PostgreSQL persistence and migrations

**Files:** Create app/db/base.py, app/db/session.py, app/db/models/, alembic.ini, migrations/env.py, initial migration and tests/db/. Modify pyproject.toml and CI.

**Interfaces:** SQLAlchemy 2.x engine/session factory, declarative Base, Alembic upgrade/downgrade and transaction-scoped sessions.

- [x] Write database session and metadata tests.
- [x] Add PostgreSQL service to CI and verify tests fail before implementation.
- [x] Add SQLAlchemy 2.x, PostgreSQL driver and Alembic dependencies.
- [x] Implement database session/configuration and initial migration.
- [x] Verify alembic upgrade head, alembic downgrade base and pytest tests/db -q on a disposable PostgreSQL database.
- [x] Commit: feat: add PostgreSQL and Alembic foundation.
- Verification: GitHub Actions runs #78 and #79 completed successfully; 19 tests passed, including Alembic upgrade/downgrade against PostgreSQL 16.

Do not automatically delete or import any local SQLite file. A separate import command requires an agreed owner-to-tenant mapping.

### Task 3: Identity, tenants and membership authorization

**Files:** Create app/identity/, app/tenancy/, app/api/v1/auth.py, app/api/v1/tenants.py, tests/identity/ and tests/tenancy/.

**Interfaces:** User identity model, authentication service, tenant/membership models, role policy, authenticated request dependency and tenant context dependency.

- [x] Write signup/login/logout/session-revocation and membership tests.
- [x] Write negative tests for anonymous, revoked and wrong-role requests.
- [x] Implement identity/tenant models and Alembic migrations.
- [x] Implement authentication/session services and cookie/CSRF handling.
- [x] Implement tenant membership resolution and role checks.
- [x] Run pytest tests/identity tests/tenancy -q against PostgreSQL.
- [x] Commit: feat: add tenant identity and membership authorization.
- Verification: GitHub Actions run #84 succeeded; 37 tests passed, including authentication, CSRF, session revocation/expiry, tenant membership and role-denial tests.

### Task 4: Tenant-scoped projects and API versioning

**Files:** Create app/api/v1/projects.py, app/projects/ and tests/projects/. Modify app/main.py and docs/API_SPECIFICATION.md.

**Interfaces:** Project service accepts authenticated tenant context; all project operations are tenant-scoped; skills catalog remains read-only.

- [x] Write same-tenant project CRUD tests.
- [x] Write cross-tenant and anonymous access denial tests.
- [x] Implement tenant-scoped project repository/service.
- [x] Implement /api/v1/projects and authenticated compatibility behavior for /api/projects.
- [x] Verify skills catalog endpoints remain public, read-only and functional.
- [x] Verify OpenAPI exposes versioned project routes and does not publish legacy aliases.
- [x] Run the complete pytest suite and migration checks on the exact branch head.
- [x] Commit: feat: scope project API to authenticated tenants.
- Verification: GitHub Actions runs #100 (push) and #101 (pull_request), on exact head `db18346bf640baeea60a99058227237d563b8087`, both succeeded. PostgreSQL 16-backed pytest suite: **44 passed, 0 failed**, with 1 Starlette/httpx deprecation warning.
- Migration policy: refuse non-empty legacy project tables until an explicit tenant and user mapping is provided; never auto-assign or discard legacy rows. Downgrade refuses to change the schema while tenant-scoped project rows exist.

### Task 5: CI quality gates and documentation

**Files:** Modify .github/workflows/tests.yml, pyproject.toml, README.md, docs/PROJECT_AUDIT.md, docs/TEST_STRATEGY.md and docs/DEPLOYMENT_GUIDE.md.

- [x] Select and pin Ruff 0.17.7 for linting; defer a separate static type checker until the API contracts stabilize.
- [x] Provision PostgreSQL 16 in CI for migration and integration tests (introduced during Task 2).
- [x] Run the complete CI-equivalent command set: `ruff check .` and `pytest`.
- [x] Update README, test strategy, project audit and deployment guidance with current commands and verified results.
- [x] Review the changed-file list and source diff for scope and accidental secret exposure; no secrets were added.
- [x] Commit: ci: add pinned Ruff lint and refresh deployment audit docs.
- Verification: GitHub Actions runs #106 (push) and #107 (pull_request), on exact head `2d8b1eef5c2afee0808b925e43c0309a514d7998`, both succeeded. Ruff reported “All checks passed!” and pytest reported **44 passed, 0 failed, 1 warning**.

## Execution order and release gate

Tasks 1 and 2 establish lifecycle and persistence. Task 3 depends on Task 2. Task 4 depends on Tasks 2 and 3. Task 5 validates the integrated foundation. Redis/Celery, crawler, AI Gateway, provider integrations, billing, WordPress, Android and Windows are outside this plan.

Accept the backend foundation only when tests run on the exact branch head, tenant-isolation negative tests pass, migrations are reproducible and the PR diff has been reviewed. A separate independent security/code review is still required before merge; this plan does not authorize merge or production deployment.
