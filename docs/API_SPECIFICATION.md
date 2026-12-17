# API Specification — Abbas Marketing Intelligence

**Status:** Current endpoints and implemented foundation contract.

## Conventions

- Stable versioned base path: `/api/v1`.
- JSON UTF-8, UTC ISO-8601 timestamps.
- OpenAPI generated from FastAPI.
- Authentication required except explicitly public health, read-only skill catalog and static read-only workflow registry routes.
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
| GET | /api/v1/workflows | Public, static, read-only | Implemented |
| GET | /api/v1/workflows/{slug} | Public, static, read-only | Implemented |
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

## Workflow registry

The workflow registry exposes only static manifest metadata. It does not execute imported `SKILL.md` content, call external providers, crawl websites, create content, or mutate customer systems.

Each manifest includes:
- Stable slug, display name, category and description.
- References to one or more source skills in the 53-entry catalog.
- Status and execution mode.
- Explicit executable flag and permission scopes.
- Approval requirement and evidence requirements.
- Input and output JSON Schema contracts.

The initial seven candidates — `seo-audit`, `ai-seo`, `schema`, `competitor-profiling`, `content-strategy`, `analytics`, and `cro` — are all `planned`, use `execution_mode=none`, set `executable=false`, and declare no permission scopes. A planned manifest cannot be marked executable by registry validation.

No workflow-run, approval, provider-connection or mutation endpoint exists in this slice.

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
| /api/v1/workflows/runs | workflow execution jobs and evidence | Future; not implemented |
| /api/v1/integrations | providers, connections, sync status | Integrations |
| /api/v1/seo | audit requests, crawl jobs, findings | SEO |
| /api/v1/research | keywords, competitors, observations | Research |
| /api/v1/content | briefs, drafts, revisions, calendars | Content |
| /api/v1/approvals | pending approvals, decisions | Governance |
| /api/v1/automations | rules, schedules, history | Automation |
| /api/v1/reports | report jobs, exports | Reporting |
| /api/v1/billing | plans, subscriptions, usage | SaaS |
| /api/v1/admin | platform operations | Admin |

Long-running jobs, provider integrations, crawler, AI execution and billing are not implemented in this phase.
