# API Specification — Abbas Marketing Intelligence

**Status:** Current endpoints and implemented foundation contract.

## Conventions

- Stable versioned base path: `/api/v1`.
- JSON UTF-8, UTC ISO-8601 timestamps.
- OpenAPI generated from FastAPI.
- Authentication required except explicitly public health and read-only skill-catalog routes.
- Tenant context is derived from authenticated membership. `X-Tenant-ID` selects only a tenant the authenticated user belongs to.
- When a user belongs to multiple tenants, `X-Tenant-ID` is required; otherwise the sole membership is selected.
- UUIDs are identifiers, not authorization credentials.

## Current verified endpoints

| Method | Path | Access | Status |
|---|---|---|---|
| GET | /health | Public | Implemented |
| GET | /api/skills | Public, read-only | Implemented |
| GET | /api/skills/categories | Public, read-only | Implemented |
| GET | /api/skills/{slug} | Public, read-only | Implemented |
| GET | /api/v1/auth/csrf | Public CSRF bootstrap | Implemented |
| POST | /api/v1/auth/signup | Pre-auth CSRF | Implemented |
| POST | /api/v1/auth/login | Pre-auth CSRF | Implemented |
| GET | /api/v1/auth/me | Authenticated | Implemented |
| POST | /api/v1/auth/logout | Authenticated + CSRF | Implemented |
| GET | /api/v1/tenants | Authenticated | Implemented |
| POST | /api/v1/tenants | Authenticated + CSRF | Implemented |
| GET | /api/v1/projects | Tenant member | Implemented |
| POST | /api/v1/projects | Owner/admin/member + CSRF | Implemented |
| GET | /api/v1/projects/{id} | Tenant member | Implemented |
| PATCH | /api/v1/projects/{id} | Owner/admin/member + CSRF | Implemented |
| DELETE | /api/v1/projects/{id} | Owner/admin + CSRF | Implemented |

## Project API

Project records contain UUID `id`, `tenant_id`, `created_by`, `name`, `website_url`, `created_at` and `updated_at`. Website URL uniqueness is scoped to a tenant, so separate tenants may register the same URL.

- List response: `{"projects": [...]}`.
- Create response: one project, HTTP 201.
- Read/update response: one project, HTTP 200.
- Delete response: HTTP 204.
- Duplicate URL within one tenant: HTTP 409.
- A project ID outside the selected tenant returns HTTP 404 for read, update and delete.
- Viewer can read but cannot create, update or delete.
- Owner/admin/member can create and update; only owner/admin can delete.
- Mutating requests require the session-bound `X-CSRF-Token`.

### Deprecated compatibility aliases

`GET /api/projects` and `POST /api/projects` remain temporarily available for compatibility. They require authentication, tenant membership and the same role/CSRF controls as the versioned API. Both return `Deprecation: true` and a `Link` header pointing to `/api/v1/projects`. They are not public endpoints.

## Error semantics

- 400 malformed or semantically invalid tenant selection.
- 401 unauthenticated, missing, expired or revoked session.
- 403 authenticated but role/CSRF denied.
- 404 absent or cross-tenant resource (intentionally concealed).
- 409 duplicate website URL within the selected tenant.
- 422 schema validation failure.

The broader standard error envelope, pagination, idempotency and request IDs remain future work.

## Future namespaces

| Namespace | Resource examples | Phase |
|---|---|---|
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

Long-running jobs, provider integrations, crawler, AI execution and billing are not implemented in this phase.
