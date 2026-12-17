# Test Strategy — Abbas Marketing Intelligence

**Status:** Current foundation coverage and remaining verification work.

## Verified CI baseline

The GitHub Actions workflow provisions PostgreSQL 16, installs the package and runs Ruff plus the full pytest suite against the database service. On foundation head `fa97d5cec1a0637233ff7ac5371d9bd4f8e8b442`, push run #108 completed successfully. Ruff reported “All checks passed!” and pytest reported **44 passed, 0 failed, 1 warning**.

The workflow registry test-first commit `ca0d07ec174cb728940dce9cf4a01ca76d9e3898` produced the expected red result: **8 failed, 44 passed, 1 warning**. The failures were limited to the missing workflow module/routes and establish the RED baseline for this feature. The implementation commit must be re-run through the full CI suite before this feature is accepted.

## Test layers

### Unit
Domain services, validators, permissions, URL policy, workflow schemas and state transitions.

### Integration
PostgreSQL repositories/migrations, auth/session revocation, tenant-scoped queries and transaction rollback.

### Contract
OpenAPI route/method visibility, project response schemas, compatibility behavior for deprecated aliases, and workflow manifest schema and read-only API contracts.

### Workflow registry
- Seven first-wave manifests are present and all are explicitly planned/non-executable.
- Workflow slugs are unique.
- Every source-skill reference resolves to the 53-entry catalog.
- Invalid activation states and inactive permission declarations are rejected.
- List, category filter, search, detail and not-found behavior are covered.
- OpenAPI exposes GET only and no workflow-run endpoint.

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
- Workflow registry is GET-only and all candidates are non-executable with no permission scopes.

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

Current gates: pinned Ruff lint and the full pytest suite against PostgreSQL 16. Static type checking, dependency/security scanning, package-build checks and browser E2E are not yet CI gates. Add them when the application contracts and dependency policy are ready.

## Test data policy

Use synthetic fixtures only in tests and label them synthetic. Never present test metrics as live. Use provider sandbox accounts. Keep production customer data out of CI and redact secrets/personal data.

## Definition of done

Map acceptance criteria to tests, cover authorization and failure paths, inspect CI for the exact commit, update docs/contracts and report only verified capability. Passing this foundation suite does not establish production readiness.
