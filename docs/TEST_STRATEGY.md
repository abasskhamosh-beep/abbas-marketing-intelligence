# Test Strategy — Abbas Marketing Intelligence

**Status:** Target strategy. Existing coverage is limited to the MVP API/catalog.

## Current baseline

- tests/test_api.py contains 8 pytest tests.
- Tests cover health, project create/list, duplicate conflict, basic URL validation, catalog count, category filtering, skill detail/not-found and search.
- GitHub Actions workflow installs the package and runs pytest.
- Run #19 for reviewed head ed50b85e00ad40e465b2f9c927f1865c7c6108ce completed successfully; its test job and pytest step succeeded.
- Current CI does not establish lint, typing, migration, security, browser, mobile or production readiness.

## Test layers

### Unit
Domain services, validators, permissions, URL policy, workflow schemas and state transitions.

### Integration
PostgreSQL repositories/migrations, Redis/Celery lifecycle, auth/session revocation, tenant-scoped queries, OAuth/webhooks and object storage.

### Contract
OpenAPI snapshots, provider adapter fixtures, WordPress/API compatibility and Android/Windows API compatibility.

### End-to-end
Login/tenant switching, project creation, website verification, SEO audit lifecycle, content approval, integration connect/disconnect and report export.

## Security tests

- Cross-tenant read/write/delete and IDOR.
- CSRF/session controls and role escalation.
- SSRF for localhost, private IPv4/IPv6, link-local, metadata, redirects and DNS rebinding.
- Oversized bodies, parser timeouts and malicious file content.
- XSS in user and crawled content.
- Prompt injection in pages, files and imported skill text.
- Webhook signature/timestamp/replay.
- Secret leakage in logs/errors/exports.
- Revoked credential and plan-limit enforcement.

## Reliability and performance

Test idempotent retries, duplicate webhooks, worker restarts/cancellation, DB rollback, pagination, crawl resource caps and provider timeout/quota/partial outages. Define latency and concurrency targets before load tests.

## CI quality gates

Recommended pipeline: formatting/lint, static typing, unit tests, PostgreSQL migration/integration tests, OpenAPI contract checks, dependency/security scans, package build and controlled E2E tests. Pin tool versions and retain reports.

## Test data policy

Use synthetic fixtures only in tests and label them synthetic. Never present test metrics as live. Use provider sandbox accounts. Keep production customer data out of CI and redact secrets/personal data.

## Definition of done

Map acceptance criteria to tests, cover authorization and failure paths, inspect CI for the exact commit, update docs/contracts and report only verified capability.
