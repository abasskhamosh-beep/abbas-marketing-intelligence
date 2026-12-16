# Deployment Guide

**Status:** Proposed operational baseline — no deployment has been performed.

## Target baseline
- Linux VPS
- Docker Compose for API, web, worker, PostgreSQL, and Redis as appropriate
- Nginx reverse proxy
- TLS certificates and automatic renewal
- Separate development, staging, and production configuration
- Persistent volumes and encrypted off-site backups

## Configuration
- Store secrets outside source control.
- Provide validated environment-variable templates without real credentials.
- Use separate credentials and databases per environment.
- Restrict database and Redis network exposure.
- Configure allowed hosts, CORS, trusted proxies, and secure cookies.

## Operations
- Health/readiness endpoints
- Structured logs with secret redaction
- Metrics and error monitoring
- Database backup and restore drills
- Worker retry/dead-letter policy
- Disk, queue, and database capacity monitoring
- Documented upgrade and rollback procedures

## Deployment sequence
1. Provision and harden the server.
2. Configure DNS and TLS.
3. Configure environment secrets.
4. Start dependencies and apply migrations.
5. Deploy API, workers, and web client.
6. Run health checks and smoke tests.
7. Verify backup and restore process.
8. Monitor and document release status.

## Pending
Exact server sizing, domain topology, storage, monitoring provider, backup retention, and deployment commands depend on the inspected application and selected hosting environment.
