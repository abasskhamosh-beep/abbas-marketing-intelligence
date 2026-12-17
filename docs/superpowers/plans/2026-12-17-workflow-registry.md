# Skill Workflow Registry Implementation Plan

> **For agentic workers:** Execute task-by-task using the Superpowers executing-plans workflow. Steps use checkbox syntax.

**Goal:** Add a validated, read-only registry for seven planned marketing workflows without executing imported skill instructions.

**Architecture:** Store versioned workflow manifests in JSON, validate them with Pydantic, and expose read-only FastAPI list/detail routes. All initial workflows remain planned, non-executable, and permission-free.

**Tech Stack:** Python 3.11+, FastAPI, Pydantic, pytest, Ruff and GitHub Actions.

**Spec:** `docs/superpowers/specs/2026-12-17-workflow-registry-design.md`, plus `docs/IMPLEMENTATION_ROADMAP.md` Phase 2 and `docs/02-marketingskills-integration.md`.

## Global Constraints

- Do not modify `main` or merge PR #1 or PR #4.
- Work only on `feature/skill-workflow-registry`, based on the verified PR #4 head.
- Preserve the 53-entry skill catalog and all existing auth/tenant behavior.
- Never execute arbitrary upstream `SKILL.md` text.
- All seven initial workflow manifests must use `status=planned`, `execution_mode=none`, `executable=false`, and empty permission scopes.
- Registry API is read-only: GET only; no run, approval, integration or mutation endpoints.
- No new runtime dependency, database migration, deployment or secret.

## Review Focus

- Duplicate workflow slugs must fail registry validation.
- A planned workflow marked executable must fail validation.
- A workflow with execution mode none but executable true must fail validation.
- Unknown source-skill references must fail registry validation.
- Query/category filtering must not mutate cached registry objects or expose non-GET operations.

---

### Task 1: Validated workflow manifest registry

**Files:**
- Create: `app/workflows/__init__.py`
- Create: `app/workflows/registry.py`
- Create: `data/workflow-registry.json`
- Create: `tests/workflows/__init__.py`
- Create: `tests/workflows/test_registry.py`
- Modify: `pyproject.toml`

**Interfaces:**
- `WorkflowManifest`: typed manifest model.
- `load_registry() -> WorkflowRegistry`: load and validate the manifest file.
- `list_workflows(category: str | None = None, query: str | None = None) -> list[WorkflowManifest]`.
- `get_workflow(slug: str) -> WorkflowManifest | None`.

- [ ] Write tests for seven planned workflows, unique slugs, valid source-skill references and explicit non-executable state.
- [ ] Write negative tests for duplicate slugs, invalid activation state and unknown source-skill references.
- [ ] Run `pytest tests/workflows/test_registry.py -q` and confirm expected failures.
- [ ] Implement Pydantic models and registry validation with no new dependency.
- [ ] Run `pytest tests/workflows/test_registry.py -q` and confirm pass.
- [ ] Run `ruff check .`.
- [ ] Commit the registry and tests.

### Task 2: Read-only workflow API

**Files:**
- Create: `app/api/v1/workflows.py`
- Modify: `app/main.py`
- Modify: `tests/test_api.py`

**Interfaces:**
- `GET /api/v1/workflows`: optional `category` and `q`; returns total, executable_total and workflow manifests.
- `GET /api/v1/workflows/{slug}`: returns one manifest or 404.
- No write or execution routes.

- [ ] Write API tests for list, category filter, search, detail, 404 and GET-only OpenAPI visibility.
- [ ] Run targeted API tests and confirm expected failures.
- [ ] Implement the router and include it in the FastAPI application.
- [ ] Run targeted API tests and confirm pass.
- [ ] Run the complete `pytest` suite and `ruff check .`.
- [ ] Commit API implementation and tests.

### Task 3: Documentation and exact-head verification

**Files:**
- Modify: `docs/02-marketingskills-integration.md`
- Modify: `docs/API_SPECIFICATION.md`
- Modify: `docs/IMPLEMENTATION_ROADMAP.md`
- Modify: `docs/TEST_STRATEGY.md`
- Modify: `README.md`

- [ ] Document manifest fields, seven planned workflows, read-only endpoints and explicit non-execution boundary.
- [ ] Update roadmap status without marking future crawler/UI phases complete.
- [ ] Run `ruff check .` and `pytest` on the exact branch head via CI.
- [ ] Inspect workflow run conclusion and changed-file scope.
- [ ] Commit documentation and verify final branch/PR state.

## Completion gate

Accept this slice only when all targeted and full tests pass, Ruff passes, workflow manifests validate, and the exact branch head has a green GitHub Actions run. This slice does not authorize merge or production deployment.
