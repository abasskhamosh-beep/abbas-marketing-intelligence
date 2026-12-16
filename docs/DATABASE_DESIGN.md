# Database Design — Abbas Marketing Intelligence

**Status:** Target logical model. The current SQLite schema contains only projects and is not tenant-aware.

## Principles

- PostgreSQL for production.
- SQLAlchemy 2.x models and Alembic migrations.
- Non-null tenant_id on every tenant-owned record.
- UTC timezone-aware timestamps.
- Stable UUID identifiers for externally addressable resources unless a measured need dictates otherwise.
- Provenance and observation time for external metrics.
- No plaintext provider secrets in ordinary tables.

## Logical entities

| Domain | Entity | Purpose |
|---|---|---|
| Identity | users, user_sessions | Identity and revocable sessions |
| Tenancy | tenants, memberships, invitations | Workspace and access |
| Projects | projects, websites | Customer projects and verified hosts |
| Integrations | integration_connections, credential_refs | Provider status and secret references |
| SEO | crawl_jobs, crawled_pages, audit_findings | Crawl evidence and issues |
| Research | keyword_observations, competitor_snapshots | Source-attributed metrics |
| Content | content_items, content_revisions | Drafts and immutable revisions |
| Workflow | workflow_definitions, workflow_runs | Versioned workflows and execution |
| Approval | approval_requests, approval_decisions | Payload-bound authorization |
| Automation | automation_rules | Bounded schedules and triggers |
| Audit | audit_events | Append-only event history |
| Reporting | report_jobs | Export lifecycle and artifact reference |
| Billing | subscriptions, usage_records | Plans, periods and metering |

This is a logical proposal, not an existing migration.

## Relationships

- Tenant owns memberships, projects, integration connections, workflow runs, reports and audit events.
- Project belongs to one tenant and may own multiple websites.
- Website belongs to one tenant/project.
- Crawl jobs belong to a tenant/website; pages and findings belong to a crawl job.
- Workflow run references an immutable workflow definition version.
- Approval decisions reference one request and identify the acting user.
- Content edits create revisions rather than destroying history.
- Subscription and usage records are tenant-scoped.

## Tenant isolation

- tenant_id is NOT NULL on tenant-owned tables.
- Derive tenant context from authenticated membership; never trust a client-supplied tenant_id.
- Use tenant-prefixed indexes for common access paths.
- Use composite foreign keys where needed to ensure parent and child tenant match.
- Test cross-tenant read, write, delete and inference denial.
- Consider PostgreSQL RLS as defense in depth only after application checks and runtime-role policies are tested.

## Index candidates

- memberships (tenant_id, user_id) unique.
- projects (tenant_id, created_at).
- websites (tenant_id, normalized_host) with product-defined uniqueness.
- crawl_jobs (tenant_id, status, created_at).
- crawled_pages (crawl_job_id, normalized_url) unique.
- audit_findings (tenant_id, severity, created_at).
- keyword_observations (tenant_id, keyword, provider, geography, observed_at).
- workflow_runs (tenant_id, status, created_at).
- audit_events (tenant_id, occurred_at).
- usage_records (tenant_id, meter, period_start).

Add indexes based on measured query patterns, not speculation.

## Retention and migrations

Define retention for sessions, security events, crawl artifacts, provider observations, AI metadata, exports and billing records. Tenant deletion must include object storage and integration revocation.

Every schema change uses Alembic. CI tests fresh install and upgrade from supported prior schema. Use expand/migrate/contract for destructive changes. Never edit an applied migration.

## Existing SQLite data

Back up and deliberately migrate any existing SQLite project records. Do not assume production data exists or silently discard local records. Design a one-time import after the tenant ownership model is approved.
