# Database Design

**Status:** Initial logical model — not a finalized physical schema.

## Proposed entities
- users
- organizations
- organization_memberships
- roles and permissions
- websites
- encrypted_credentials
- subscriptions, plans, payments, and usage_records
- audit_logs
- crawl_jobs, crawl_pages, and crawl_results
- seo_issues
- keywords and keyword_metrics
- competitors and competitor_observations
- reports
- integrations and integration_credentials
- automation_workflows and automation_runs
- approvals
- change_records and rollback_records
- notifications
- ai_providers and ai_usage_records

## Data principles
- Use stable primary keys and explicit foreign keys.
- Add created_at/updated_at timestamps where appropriate.
- Store timestamps in UTC.
- Encrypt secrets and sensitive tokens; never store plaintext credentials.
- Apply tenant ownership/scope to all tenant-owned records.
- Add indexes based on measured query patterns.
- Use migrations through Alembic; do not edit production schemas manually.

## Tenant isolation
Every tenant-owned read and write must be scoped to the authorized organization. Enforce this in service/repository layers and consider PostgreSQL row-level security as defense in depth. Test cross-tenant access explicitly.

## Retention and deletion
Define retention periods for crawl data, logs, reports, credentials, and account data. Deletion workflows must account for related records, backups, legal obligations, and audit requirements.

## Pending
Physical ERD, column definitions, constraints, indexes, partitioning, and migration plan require validated product scope and repository inspection.
