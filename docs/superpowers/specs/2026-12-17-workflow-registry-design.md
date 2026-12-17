# Workflow Registry Design

**Date:** 2026-12-17  
**Status:** Implementation decision for the next roadmap slice.

## Intent

Establish a safe, inspectable registry for the first seven marketing workflows without implying that imported skills are executable. This advances Phase 2 of `docs/IMPLEMENTATION_ROADMAP.md` and creates a stable read-only contract for later UI and workflow execution work.

## Goals

- Preserve the existing 53-entry marketing skills catalog and its read-only behavior.
- Register the first seven workflow candidates: `seo-audit`, `ai-seo`, `schema`, `competitor-profiling`, `content-strategy`, `analytics`, and `cro`.
- Give every workflow a stable slug, category, source-skill references, input/output JSON Schema, evidence requirements, execution mode, status and permission declaration.
- Validate registry consistency at load time and expose read-only list/detail endpoints.
- Make non-availability explicit: all first-wave workflows remain `planned`, `execution_mode=none`, `executable=false`, and have no permission scopes.
- Ensure no run, publish, external integration or mutation endpoint is introduced.

## Non-goals

- Executing upstream `SKILL.md` content or arbitrary imported instructions.
- Crawling websites, calling SEO providers, querying live analytics, generating content, or performing external actions.
- Creating database tables, worker queues, credentials, billing or UI in this slice.
- Claiming live metrics or enabled workflow capabilities.

## Approaches considered

1. **Execute imported skills directly.** Rejected: imported instructions are untrusted data, lack typed contracts and permission boundaries, and must never become executable merely by being listed.
2. **Create a database-backed workflow engine now.** Rejected for this slice: there is no execution engine, queue, approval service or audit-event persistence yet; database state would imply operational capability that does not exist.
3. **Use a validated static manifest registry with read-only API.** Selected: it provides stable contracts, validation and discoverability while explicitly keeping every workflow inactive until its implementation and security gates exist.

## Design

- Store seven manifests in `data/workflow-registry.json`.
- Validate them with Pydantic models in `app/workflows/registry.py`.
- Validate unique workflow slugs and ensure each source skill exists in the 53-skill catalog.
- Reject impossible activation states: a planned workflow cannot be executable; `execution_mode=none` cannot be executable; inactive workflows cannot request permissions.
- Add `GET /api/v1/workflows` with optional category/search filters and `GET /api/v1/workflows/{slug}`.
- Keep these routes read-only and public because they expose only static product metadata. Do not add POST, run, approval, integration or mutation routes.
- Return explicit status, executable flag, permission scopes, source skills, input/output schemas and evidence requirements.
- Update API, integration, roadmap and test documentation.

## Acceptance criteria

- All seven manifests validate and have unique slugs.
- All source-skill references resolve against the existing catalog.
- All seven workflows are visibly planned and non-executable with empty permission scopes.
- List, filter, detail and not-found API behavior is tested.
- OpenAPI exposes only GET methods for the workflow registry and no run endpoint.
- Existing skill catalog and project/auth tests remain unchanged and pass.
- Ruff and full PostgreSQL-backed CI pass on the exact feature branch head.

## Implementation calls

- Keep the modular FastAPI monolith and existing Python/Pydantic conventions.
- Use no new runtime dependency.
- Do not change PR #4, `main`, `feature/mvp-foundation`, or perform deployment.
