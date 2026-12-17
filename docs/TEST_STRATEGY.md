# Test Strategy — Abbas Marketing Intelligence

**Status:** Current foundation coverage and remaining verification work.

## Verified CI baseline

The GitHub Actions workflow provisions PostgreSQL 16, installs the package and runs the full pytest suite against the database service. On commit `df036ba39719cfb4632d160714cf97573c973c2d`, both push and pull-request runs completed successfully with **43 passed, 0 failed**. A final OpenAPI contract regression test was added after that run; the next CI execution must verify the updated exact-head result.

Current automated coverage is organized as follows:

- Lifecycle/configuration: safe development defaults, production secret/database validation and engine disposal.
- Database: session behavior, migration upgrade/downgrade, refusal to migrate unmapped legacy rows and refusal to downgrade while tenant-owned project rows exist.
- Identity: signup/login, password hashing, CSRF, session cookies, expiry, revocation and session listing.
- Tenancy: membership resolution, tenant selection, cross-tenant denial and role restrictions.
- Projects: CRUD, duplicate URL conflict, cross-tenant read/update/delete denial, viewer restrictions and authenticated legacy aliases.
- Catalog/API: health, 53-entry catalog integrity, category filtering, skill lookup/search and OpenAPI route visibility.

## Test layers

### Unit
Domain services, validators, permissions, URL policy, workflow schemas and state transitions.

### Integration
PostgreSQL repositories/migrations, auth/session revocation, tenant-scoped queries and transaction rollback.

### Contract
OpenAPI route/method visibility, project response schemas and compatibility behavior for deprecated aliases.

### End-to-end — not yet implemented
Browser login/tenant switching, project lifecycle, website verification, SEO audit lifecycle, integration connect/disconnect and report export.

## Security tests

Implemented now:
- Anonymous project access denial.
- Cross-tenant project read/write/delete denial.
- CSRF/session controls, expiry and revocation.
- Role-based project and tenant-member restrictions.
- Non-member tenant selection denial.
- Legacy project aliases protected by the same auth and tenant controls.

Still required before production:
- Rate limiting and abuse protection.
- Email verification, password reset and MFA.
- SSRF tests for localhost, private IPv4/IPv6, link-local, metadata, redirects and DNS rebinding.
- XSS and prompt-injection tests for untrusted crawled/imported content.
- Oversized body/parser limits, malicious file handling and secret-leak checks.
- Webhook signature/timestamp/replay and plan-limit enforcement.

## Reliability and performance

Add idempotent retries, duplicate webhook handling, worker restart/cancellation, pagination, crawl resource caps, provider timeout/quota/partial-outage behavior and load tests after those components exist. Define latency and concurrency targets before load testing.

## CI quality gates

Current gate: dependency installation plus the full pytest suite against PostgreSQL 16. Formatting/lint, static typing, dependency/security scanning, package-build checks and browser E2E are not yet CI gates. Add tools only after selecting and pinning versions.

## Test data policy

Use synthetic fixtures only in tests and label them synthetic. Never present test metrics as live. Use provider sandbox accounts. Keep production customer data out of CI and redact secrets/personal data.

## Definition of done

Map acceptance criteria to tests, cover authorization and failure paths, inspect CI for the exact commit, update docs/contracts and report only verified capability. Passing this foundation suite does not establish production readiness.
