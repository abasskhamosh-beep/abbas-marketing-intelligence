# System Architecture

**Status:** Proposed architecture — implementation not yet inspected or established.

## Architectural approach
Start with a modular monolith and clearly bounded modules. Avoid premature microservices. Expose versioned REST APIs with an OpenAPI contract.

## Proposed components
- Web client: Next.js, React, TypeScript
- API: Python/FastAPI
- Persistence: PostgreSQL, SQLAlchemy, Alembic
- Cache/queue: Redis and Celery or an equivalent supported worker system
- AI Gateway: provider adapters, policy enforcement, usage metering
- Crawler/SEO engine: isolated jobs with strict network and resource controls
- Integrations layer: OAuth/API credentials and provider adapters
- WordPress Bridge: least-privilege authenticated integration
- Desktop: Tauri shell around approved web/frontend capabilities
- Android: native-quality client consuming the same secured API
- Operations: Docker Compose initially, Nginx, TLS, backups, monitoring

## Key boundaries
1. Identity and access
2. Organizations and tenancy
3. Websites and integrations
4. Crawl orchestration and SEO analysis
5. Keyword/competitor data
6. Content and marketing workflows
7. AI gateway and metering
8. Automation, approvals, and execution
9. Billing, plans, licensing, and usage
10. Reporting and notifications

## Data flow
Clients authenticate to the API. The API authorizes every request against user, organization, role, and tenant scope. Long-running crawls and automation execute as background jobs. Results are persisted with provenance, timestamps, and limitations. External side effects pass through approval and audit controls.

## AI gateway
Support multiple providers, OpenAI-compatible endpoints, custom base URLs/models, and local Ollama where practical. Encrypt provider secrets at rest, never expose them to clients, and enforce quotas/cost limits. Non-AI fallback paths are required.

## Security architecture
Crawler egress must block localhost, private, link-local, reserved, and cloud metadata destinations; validate DNS resolution and every redirect; defend against DNS rebinding and unsafe schemes. Do not execute crawled scripts. Enforce SSRF protections at connection time, not only URL parsing.

## Architecture decisions
All choices remain proposals until repository and deployment constraints are inspected and an Architecture Decision Record is written.
