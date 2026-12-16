# Product Requirements — Abbas Marketing Intelligence

**Status:** Product baseline proposal; planned capabilities are not yet implemented.

## Vision

A shared marketing and SEO intelligence platform that organizes websites and marketing work, collects verifiable data, explains performance and competitors, and turns evidence into human-approved actions. The product must distinguish measured facts, estimates, AI suggestions and completed external actions.

## Users and roles

- Platform Super Admin: global service operations.
- Tenant owner/admin: organization, members, projects, integrations and billing.
- Marketer/SEO specialist: analysis, content and recommendations.
- Member/client: assigned projects and reports.
- Read-only reviewer: permitted report access without mutation rights.

Backend authorization is authoritative; hiding UI controls is not access control.

## Client surfaces

1. Web customer workspace.
2. SaaS platform administration.
3. Android application.
4. Windows desktop application.
5. WordPress plugin: Abbas Marketing Bridge.

All clients consume one versioned backend API. The API remains the source of truth.

## Functional requirements

### Identity and tenancy
- Secure authentication, revocable sessions and membership-based access.
- Users may belong to multiple tenants.
- Every tenant-owned record, job, cache entry, file and report is tenant-scoped.
- Cross-tenant denial is covered by automated tests.

### Projects and websites
- Create, view, update and archive authorized projects.
- Attach websites and show verification/connection status.
- Preserve ownership and audit history.

### SEO crawler and audit
- Read-only audits with evidence per finding: URL, observation time, severity, rule and remediation.
- Respect robots.txt and crawl budgets.
- Enforce timeout, response-size, redirect and per-host concurrency limits.
- Block SSRF, DNS rebinding, private/reserved IPs and unsafe redirects.
- Initial crawler does not execute page JavaScript.

### Keywords and competitors
- Every metric identifies provider, retrieval time, geography, language, unit and limitation.
- No fabricated volume, difficulty, rank or competitor metric.
- Without a provider, show unavailable rather than invented values.

### Content and marketing
- Briefs, drafts, revisions, editorial calendar and channel-specific plans.
- AI-generated material remains a draft until approval.
- Keep provenance and revision history.

### Integrations
- Modular provider adapters with least-privilege scopes, connection status and last successful sync.
- Candidate providers include Search Console, Analytics, WordPress, selected SEO data providers, social and advertising platforms where supported.
- A connector name does not prove a live connection.

### Approvals and automation
- Read-only analysis is default.
- Mutations require preview, exact target/payload, authorization and explicit approval.
- Automation requires bounded frequency, quantities/spend and end conditions.
- Record idempotency, audit and reconciliation; support rollback/compensation where the provider permits.

### Reporting and localization
- PDF, CSV, XLSX and JSON exports with filters, source and freshness.
- Persian/English, RTL/LTR, responsive layouts, light/dark themes and accessibility.

## Existing MVP versus future scope

**Existing:** health endpoint, basic project create/list API, read-only 53-skill metadata catalog, SQLite and initial pytest/CI.

**Next foundation:** PostgreSQL, SQLAlchemy, Alembic, identity, tenants, membership, authorization, tenant-scoped projects, API versioning, audit events and CI quality gates.

**Not implemented:** crawler, live keyword/competitor metrics, AI execution, social publishing, ad mutations, billing, customer dashboard, Android, Windows, WordPress plugin and production deployment.

## Non-goals and anti-goals

- No fake metrics or fabricated integration status.
- No silent publishing, messaging, account changes or advertising spend.
- No execution of imported instructions merely because they appear in the catalog.
- No production-readiness claim based only on passing unit tests.

## Acceptance

Each requirement needs an observable outcome, permission/failure behavior, evidence policy where applicable, automated tests and verified implementation status.
