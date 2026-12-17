# Implementation Roadmap — Abbas Marketing Intelligence

**Status:** Proposed phases based on repository audit 2026-12-16. No schedule is committed. Each phase requires evidence and acceptance.

## Principles

Preserve main. Work on reviewed feature branches. Build shared backend and security before client expansion. Read-only analysis precedes external mutations. Do not infer functionality from a skill or connector name.

## Phase 0 — Audit and baseline

Deliver nine project documents, reconcile repository facts, identify open decisions and preserve the current MVP.  
**Gate:** review product assumptions, target users, scope and unresolved decisions.

## Phase 1 — SaaS/backend foundation

- Replace FastAPI on_event startup with lifespan.
- Add PostgreSQL, SQLAlchemy 2.x and Alembic.
- Implement users, tenants, memberships, roles and secure auth.
- Make projects tenant-scoped.
- Add /api/v1 contracts, error envelope, pagination and request IDs.
- Add audit events, local dev configuration and CI quality checks.

**Gate:** migration, auth, tenant isolation, API contract and backup/restore tests. Tasks 1–5 are implemented on PR #4; backup/restore and independent security review remain release gates.

## Phase 2 — Skill/workflow registry

- Enrich 53 catalog entries with upstream version/source metadata.
- Review license and packaging of full skill assets.
- Classify skills as knowledge-only, tool-backed or native execution.
- Define input/output schemas, permission manifests and evidence requirements.
- Pilot a read-only SEO audit workflow.

**Progress:** first-wave static manifests and GET-only registry API are implemented on PR #5. Seven workflows remain planned and non-executable. No imported instructions are executed.

**Remaining gate:** verify upstream source version/provenance, complete the 53-skill classification, and implement a safe read-only SEO audit workflow only after the crawler and SSRF controls exist. No arbitrary SKILL.md execution.

## Phase 3 — Secure SEO crawler

- Isolated async workers and restricted egress.
- SSRF-safe DNS/redirect validation, robots.txt, crawl budgets and limits.
- Persist pages, metadata and evidence-backed findings.
- Expose crawl job status and report APIs.

**Gate:** private IP, redirect, rebinding, timeout, size and concurrency security tests.

## Phase 4 — Web application

Next.js/React/TypeScript workspace for projects, websites, audits, findings and reports; Persian/English, RTL/LTR, responsive, accessible and themed.

**Gate:** E2E login, tenant boundaries, project and audit lifecycle.

## Phase 5 — Research and data integrations

Provider adapter contract; Search Console/Analytics after OAuth review; select licensed keyword/competitor data vendors; store freshness and provider limitations.

**Gate:** verified test accounts, source timestamps, quotas, revoke/disconnect and no fabricated metrics.

## Phase 6 — Content and optional AI Gateway

Briefs, drafts, revisions, editorial workflow and optional AI provider abstraction. AI output remains draft until approved.

**Gate:** prompt-injection/privacy tests, budget enforcement and approval audit.

## Phase 7 — Governance and external actions

Approval queue, bounded automation, audit and reconciliation. Add advertising and social integrations only where capabilities are verified; begin read-only.

**Gate:** idempotency, spend/quantity bounds, payload-bound approval and rollback/compensation tests.

## Phase 8 — Billing and reporting

Subscriptions, usage metering, webhook processing and PDF/CSV/XLSX/JSON exports with tenant-scoped artifact storage.

**Gate:** billing sandbox, webhook replay/signature, usage reconciliation and export authorization tests.

## Phase 9 — WordPress Bridge

Least-privilege plugin, secure site connection/revocation, diagnostics and approved sync.

**Gate:** capability, nonce/REST, compatibility and uninstall tests.

## Phase 10 — Android and Windows

Android client and Tauri Windows client against shared API; secure storage, update/release and offline/error behavior.

**Gate:** platform security, API compatibility, build/install and smoke tests.

## Phase 11 — Production readiness

Infrastructure, staged rollout, TLS, secrets, monitoring, backups, restore drills, load/security review and incident procedures.

**Gate:** no unresolved critical/high security findings; SLO and rollback approved.

## Critical dependencies

Identity/tenancy precedes customer data exposure. Migrations precede domain expansion. Crawler security precedes public crawling. Provider contracts precede live metrics. Approval/audit precede mutations. Shared API stability precedes mobile/desktop release.

## Open decisions

Hosting/data residency, identity provider, billing provider, AI provider, keyword data provider, object storage, Android framework and Windows distribution remain undecided.
