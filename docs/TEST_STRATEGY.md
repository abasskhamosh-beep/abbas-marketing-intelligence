# Test Strategy

**Status:** Test plan — no application tests have been run in this repository.

## Test layers
- Unit tests for domain logic, validation, permissions, and calculations
- API integration tests with isolated database and queue dependencies
- Database migration and rollback tests
- Tenant isolation and authorization tests
- Crawler security tests, including SSRF and redirect/DNS edge cases
- Integration contract tests with mocked provider boundaries
- End-to-end tests for critical user journeys
- Performance and load tests for crawl/job workloads
- WordPress plugin compatibility and security tests
- Android and Windows build/smoke tests

## Required scenarios
- A user cannot access another tenant's websites, reports, files, jobs, or credentials.
- AI-disabled workflows remain usable.
- Missing or rate-limited external data is clearly represented, never fabricated.
- Automation cannot perform unapproved side effects.
- Repeated idempotent requests do not duplicate side effects.
- Crawler blocks unsafe network destinations and redirects.
- Revoked credentials cannot be reused.
- Plan limits are enforced server-side.

## Reporting
Every test report must state command, environment, date, total/passed/failed/skipped counts, coverage when measured, and known limitations. Never report unrun tests as passing.

## Release criteria
No unresolved release-blocking defects; required security tests pass; migrations and recovery are verified; critical journeys pass on supported platforms.
