# Security Plan

**Status:** Baseline security requirements — controls not yet verified.

## Identity and access
- Secure password hashing with a modern password-hashing algorithm
- Short-lived access tokens and securely managed refresh sessions
- RBAC and least privilege
- Optional MFA
- Session revocation and account recovery safeguards

## Application security
- Input validation and output encoding
- CSRF protection where cookie-based authentication is used
- Parameterized database queries
- Secure headers and restrictive CORS
- Rate limiting and abuse controls
- Dependency and secret scanning

## Tenant security
- Tenant scope enforced server-side on every query and mutation
- Cross-tenant authorization tests
- Tenant-scoped file storage, jobs, caches, and reports
- No reliance on frontend filtering for access control

## Crawler/SSRF security
- Allow only supported HTTP/HTTPS schemes
- Resolve and validate all A/AAAA records
- Block private, loopback, link-local, reserved, and metadata IP ranges
- Revalidate each redirect and actual connection destination
- Defend against DNS rebinding and IP encoding tricks
- Limit redirects, response size, time, concurrency, and content types
- Never execute crawled JavaScript or downloaded code

## Secrets and integrations
- Encrypt credentials at rest using managed keys
- Redact tokens and secrets from logs
- Apply least-privilege scopes and provide disconnect/revoke flows
- Rotate keys and provider credentials

## WordPress plugin
- Capability checks, nonces, sanitization, escaping, prepared queries
- Least-privilege permissions
- Read-only default; explicit approval before writes
- Audit trail and rollback where technically safe

## Operations and incident readiness
- TLS, secure environment configuration, backups, restore drills
- Monitoring, security event logs, incident response process
- Data retention and deletion procedures

## Release gate
Critical/high security findings must be resolved or explicitly risk-accepted by an authorized owner before production.
