# Security Plan — Abbas Marketing Intelligence

**Status:** Required controls; this document is not evidence that controls are deployed.

## Objectives and threat model

Protect tenant data, provider credentials, crawled websites and external systems. Threats include unauthenticated access, tenant IDOR, malicious members, SSRF, DNS rebinding, prompt injection, compromised credentials, webhook replay, malicious uploads and insider misuse.

## Identity and access

- Use maintained authentication libraries; do not invent password cryptography.
- Use modern adaptive password hashing if local passwords are supported.
- Use revocable secure sessions; browser cookies should be HttpOnly, Secure and appropriately SameSite.
- Require MFA for platform admins; recommend it for tenant admins.
- Deny by default and enforce least privilege.
- Check tenant membership and role server-side on every operation.
- Audit role, invitation, session and credential changes.

## Tenant isolation

Never trust tenant_id from a request as authorization. Derive tenant context from authenticated membership. Scope database queries, background jobs, caches, files and reports. Validate ownership of parent/child IDs. Add cross-tenant denial tests. PostgreSQL RLS may be defense in depth after runtime policies are tested.

## SSRF-safe crawler

Before crawler release:
- Allow only HTTP/HTTPS; reject URL credentials and unsupported ports.
- Resolve hostnames and reject loopback, private, link-local, multicast, reserved and metadata IP ranges.
- Revalidate DNS at connection time to reduce rebinding risk.
- Validate every redirect hop; do not trust automatic redirects.
- Block internal networks and cloud metadata at egress.
- Enforce connect/read/total timeouts, response byte limits, redirect limits and per-host concurrency.
- Respect robots.txt and crawl budgets.
- Do not execute JavaScript in the initial crawler.
- Parse in isolated workers with CPU/memory limits.
- Record URL, destination metadata, status and collection time.

A syntax-only URL validator is not SSRF protection.

## Untrusted content and AI

Treat HTML, documents, imported skill instructions and provider/tool responses as untrusted data. They may be analyzed but cannot override policy or grant permission. Keep instructions separate from retrieved content. Never let page text trigger publishing, messaging, spend or account changes. Validate model output against schemas and require approval. Escape/sanitize rendered content against XSS.

## Integrations and secrets

Use minimal OAuth scopes. Store tokens in a managed secret store or envelope-encrypted vault; never source-control or log secrets. Validate webhook signatures, timestamps and replay protection. Provide disconnect/revoke flows and connection health.

## API and web

Use TLS outside local development, CORS allowlists, CSRF protection for cookie-authenticated mutations, CSP/output encoding, rate limits, request size limits and safe error messages. Pin dependencies and scan for vulnerabilities. Restrict admin routes and log privileged actions.

## Files and external actions

Validate upload size/type/signature; process in isolated workers and store outside executable web roots. Use tenant-scoped, expiring downloads. Default to read-only. Before a mutation, display exact target, payload, account, quantity/spend and end condition. Approval is explicit, attributable, time-bounded and payload-bound. Reconcile ambiguous writes before retry.

## Operations and release blockers

Separate environment credentials, encrypt backups, test restores, monitor authorization failures and crawler egress blocks, and maintain incident response/credential rotation procedures. Do not launch public SaaS until authentication, tenant isolation, secret handling, backup/restore, auditability and security regression tests pass. SSRF controls are a hard gate before crawler enablement.
