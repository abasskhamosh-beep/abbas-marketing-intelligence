# Project Audit — Abbas Marketing Intelligence

**Audit date:** 2026-12-16  
**Branch:** feature/mvp-foundation  
**PR:** [#1](https://github.com/abasskhamosh-beep/abbas-marketing-intelligence/pull/1)  
**Reviewed head:** ed50b85e00ad40e465b2f9c927f1865c7c6108ce

## Executive summary

The repository is an early FastAPI/SQLite API foundation with a read-only metadata catalog of 53 marketing skills. It is not yet the multi-client, multi-tenant commercial platform described in the product direction. This audit replaces the earlier incorrect assumption that the repository contained only a README.

## GitHub state

- Default branch: main.
- Development branch: feature/mvp-foundation.
- PR #1 is open, Draft, targets main, and is not merged.
- At audit time: 18 commits, 12 changed files, 903 additions and 2 deletions.
- No audit-document change in this phase targets main.

## Verified implementation

| Area | Evidence |
|---|---|
| Runtime | Python 3.11+ in pyproject.toml |
| API | FastAPI in app/main.py |
| Persistence | SQLite via sqlite3; one projects table |
| Health | GET /health |
| Projects | POST /api/projects and GET /api/projects |
| Skills | GET /api/skills, category and q filters, categories, detail |
| Catalog | 53 skill metadata records in data/skills-catalog.json |
| Tests | 8 pytest tests in tests/test_api.py |
| CI | GitHub Actions workflow runs pytest |
| License | Upstream MIT notice retained |

The workflow run inspected for the reviewed head was run #19. Its single test job and pytest step completed successfully. This confirms that configured job passed for that commit; it does not prove security or production readiness.

## Material limitations

1. projects contains id, name, website_url and created_at only.
2. Project endpoints have no authentication, authorization or tenant isolation.
3. Persistence uses SQLite and raw sqlite3; SQLAlchemy/Alembic are absent.
4. FastAPI uses on_event("startup"); migrate to lifespan in a planned code change.
5. URL validation checks basic syntax only. No crawler exists; this is not SSRF protection.
6. No outbound fetch, crawler, JS execution, AI gateway, Redis, Celery or scheduler was observed.
7. Skills are metadata only; upstream SKILL.md instructions are not loaded or executed.
8. No Next.js UI, Android app, Windows app, WordPress plugin, billing or SaaS admin panel was observed.
9. No production deployment, container stack, backup automation or monitoring was observed.
10. CI currently runs pytest only; lint, type checks, migration tests, security scans and E2E tests are not configured in the inspected workflow.

## Marketingskills archive inventory

The supplied upstream ZIP was inspected separately. It contains 53 SKILL.md files, 305 reference files, 53 skill eval files, 5 scripts within skill folders, 233 files in root tools/, 11 root scripts, 15 root evals and VERSIONS.md listing 53 skills. There are 955 regular files across 1,156 archive entries.

Only metadata and source paths are in the application catalog. Full instructions, references, evals and scripts are not part of the runtime. A skill file does not imply an executable integration.

## Key risks

| Risk | Severity before relevant release | Required control |
|---|---|---|
| Unauthenticated project API | Critical before public SaaS | Authentication, authorization, tenant scope |
| No tenant boundary | Critical before customer data | Tenant ownership and isolation tests |
| Naive future URL fetch | Critical before crawler | SSRF-safe resolver, redirect checks, egress controls |
| Arbitrary skill execution | High | Typed workflow registry, sandbox, approvals |
| No migrations | High before schema evolution | Alembic and migration tests |
| No restore evidence | High before production | Backups and restore drills |
| Unverified data providers | High | Source, timestamp, scope and freshness metadata |

## Conclusion

The current branch is a small API/catalog MVP. The safe next engineering sequence is identity and tenant foundation, database migrations, API contracts and test gates before crawler or external integrations. Do not expose the current unauthenticated project endpoints as a public multi-tenant API.

## Audit limitations

This is a repository, API and CI review. It is not a penetration test, full dependency audit, live deployment review or legal review of every upstream file. Re-audit after significant branch changes.
