# Product Requirements

**Status:** Draft baseline — to be validated during product discovery.

## Product
Abbas Marketing Intelligence is a marketing and SEO intelligence platform for website owners, marketers, and service providers. It is intended to provide a shared foundation across a web application, Android application, Windows application, WordPress plugin, and multi-tenant SaaS service.

## Product principles
- Real evidence and traceable data sources; no fabricated metrics.
- Core workflows must remain useful when AI is disabled or unavailable.
- AI is optional and accessed through a provider-independent gateway.
- Sensitive actions require explicit approval or narrowly scoped prior authorization.
- Security, tenant isolation, accessibility, and auditability are release requirements.

## User roles
- Platform Super Admin
- Organization owner/admin
- Organization member with assigned permissions
- Expert/operator role, where explicitly authorized

## Functional areas
1. Website projects and integrations
2. Technical SEO crawling and auditing
3. On-page SEO analysis
4. Keyword research and competitor analysis using connected/verified data sources
5. Marketing content planning and workflows
6. Analytics and performance reporting
7. Automation with approvals, logs, stop/revoke, idempotency, and rollback where feasible
8. AI provider configuration and usage controls
9. SaaS plans, subscriptions, licensing, and usage limits
10. WordPress bridge/plugin

## Platforms
- Web: Next.js, React, TypeScript
- Backend: Python and FastAPI
- Android: native-quality application; not a thin WebView wrapper
- Windows: Tauri-based installer/portable distribution
- WordPress: independently installable plugin/bridge
- SaaS: multi-tenant service using the shared backend/API

## Non-functional requirements
- Responsive Persian/English UI with RTL/LTR and light/dark themes
- Centralized localization
- Secure authentication, authorization, secrets management, and audit logs
- Reliable background jobs and observable task progress
- Exportable reports: PDF, CSV, XLSX, JSON
- Documented backups, restore, retention, and deletion policies

## Open decisions
- MVP user segment and prioritized workflows
- First release platform(s)
- Initial integrations and their credentials/access requirements
- Billing provider and supported countries/currencies
- Data retention and operational targets

## Acceptance
Requirements become release-ready only after each has an owner, priority, testable acceptance criteria, and dependencies.
