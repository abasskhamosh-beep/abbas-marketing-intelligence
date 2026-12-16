# System Architecture — Abbas Marketing Intelligence

**Status:** Target architecture proposal. The existing implementation is only the FastAPI/SQLite MVP described in PROJECT_AUDIT.md.

## Decision

Adopt a modular monolith for the shared backend. It minimizes operational complexity while enforcing domain boundaries. Do not start with microservices.

## Target topology

    Web (Next.js) ─────┐
    Android ───────────┤
    Windows (Tauri) ───┤
    WordPress Bridge ──┼── HTTPS / versioned REST API ── FastAPI modular monolith
    SaaS Admin ────────┘                                  │
                                                         ├── PostgreSQL
                                                         ├── Redis
                                                         ├── Celery workers
                                                         ├── Object storage
                                                         └── Optional AI Gateway
                                                               │
                                                   External providers

This is a target design, not an existing deployment.

## Technology

- Python 3.11+ and FastAPI.
- PostgreSQL, SQLAlchemy 2.x and Alembic.
- Redis for cache/coordination and Celery broker/backend as appropriate.
- Celery workers for crawl, sync and report jobs.
- Pydantic schemas and generated OpenAPI.
- Next.js, React and TypeScript for web.
- Native Android client.
- Tauri Windows desktop shell.
- WordPress Abbas Marketing Bridge plugin.

## Backend bounded contexts

1. Identity and sessions.
2. Tenancy, memberships and roles.
3. Projects and websites.
4. Integrations and credentials.
5. SEO crawling and findings.
6. Keyword and competitor research.
7. Content and revisions.
8. Workflow/skill registry and runs.
9. Approvals and audit.
10. Automation and schedules.
11. Reporting and exports.
12. Billing and usage.
13. Platform administration.

Modules own their services and persistence access. Avoid circular dependencies and direct cross-module table writes.

## AI Gateway

AI is optional for core account, project, audit and reporting operations. Provider adapters expose typed interfaces. Record provider/model, purpose, usage and failure class where available. Apply tenant budgets, rate limits and data minimization. Retrieved pages, documents, skills and connector responses are untrusted data. Model output is a proposal, not permission to act.

## Skill registry

Classify each imported skill as:
- Knowledge/instruction only.
- Tool-backed (requires an approved integration).
- Native execution (implemented and tested internally).

Executable workflows require versioned input/output schemas, permission manifest, evidence policy, timeout/retry rules, tests and audit events. Never execute arbitrary SKILL.md text.

## Crawler boundary

Run crawler workers separately from API request processes with restricted egress and resource limits. Resolve and validate destinations at connection time; re-check every redirect; reject private, reserved, loopback, link-local and metadata addresses; cap response bytes, redirects, time and per-host concurrency. Respect robots.txt. Do not execute JavaScript in the first crawler release.

## Cross-cutting controls

- Server-side tenant authorization on every operation.
- Idempotency for mutations and job submission.
- Audit events for permission, integration, approval and external-action changes.
- Secret manager/encrypted credential store; never source-control secrets.
- /api/v1 versioning, request IDs and job correlation IDs.
- Object storage with tenant authorization and expiring signed downloads.

## Deployment target

Separate local, staging and production environments. Run API and workers as separate processes. Use managed PostgreSQL/Redis where practical, TLS, private network boundaries, secret management, backups, monitoring and alerts. Docker Compose is suitable for local development, not sufficient as a production architecture by itself.

## Open decisions

Hosting/data residency, identity provider, object storage, billing provider, SEO data vendors, AI provider policy, Android implementation and Windows distribution remain undecided.
