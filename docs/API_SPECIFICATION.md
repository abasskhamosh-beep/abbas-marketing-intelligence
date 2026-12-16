# API Specification — Abbas Marketing Intelligence

**Status:** Current endpoints and proposed contract. Proposed routes are not implemented.

## Conventions

- Future stable base path: /api/v1.
- JSON UTF-8, UTC ISO-8601 timestamps.
- OpenAPI generated from FastAPI and reviewed as a contract.
- Authentication required except explicitly public health/readiness routes.
- Tenant context derived from authenticated membership.
- Cursor pagination for large collections.
- Idempotency keys for mutations where duplicate execution is harmful.

## Current verified endpoints

| Method | Path | Status |
|---|---|---|
| GET | /health | Implemented |
| POST | /api/projects | Implemented; currently unauthenticated |
| GET | /api/projects | Implemented; currently unauthenticated |
| GET | /api/skills | Implemented; read-only metadata |
| GET | /api/skills/categories | Implemented |
| GET | /api/skills/{slug} | Implemented |

Current project routes must not be exposed as a public multi-tenant API until authentication and tenant isolation exist.

## Proposed namespaces

| Namespace | Resource examples | Phase |
|---|---|---|
| /api/v1/auth | login, logout, refresh, sessions | Foundation |
| /api/v1/tenants | tenants, members, invitations, roles | Foundation |
| /api/v1/projects | projects, websites, verification | Foundation |
| /api/v1/integrations | providers, connections, sync status | Integrations |
| /api/v1/seo | audit requests, crawl jobs, findings | SEO |
| /api/v1/research | keywords, competitors, observations | Research |
| /api/v1/content | briefs, drafts, revisions, calendars | Content |
| /api/v1/workflows | definitions, runs, evidence | Workflow |
| /api/v1/approvals | pending approvals, decisions | Governance |
| /api/v1/automations | rules, schedules, history | Automation |
| /api/v1/reports | report jobs, exports | Reporting |
| /api/v1/billing | plans, subscriptions, usage | SaaS |
| /api/v1/admin | platform operations | Admin |

## Error envelope

    {
      "error": {
        "code": "resource_not_found",
        "message": "The requested resource was not found.",
        "request_id": "opaque-correlation-id",
        "details": []
      }
    }

Do not expose stack traces, SQL details, secrets or raw internal provider responses.

## HTTP semantics

- 200 read/update success.
- 201 created.
- 202 asynchronous job accepted.
- 204 success without body.
- 400 malformed/semantically invalid request.
- 401 unauthenticated.
- 403 authenticated but unauthorized.
- 404 absent or intentionally concealed resource.
- 409 state/idempotency conflict.
- 422 schema validation failure.
- 429 rate limited.
- 5xx unexpected failure with request ID.

## Async jobs

Long-running crawls, syncs and exports return 202 with a job resource. States: queued, running, succeeded, failed, cancelled. Include timestamps and safe failure codes. Retries must not duplicate side effects.

## Security and compatibility

Authorize every tenant resource and nested ID. UUIDs are not authorization. External mutations require preview and approval bound to exact target/payload. Apply rate, size and input limits. Avoid breaking changes within /api/v1; contract tests protect OpenAPI compatibility. Mobile/desktop clients must tolerate additive fields and feature gating.
