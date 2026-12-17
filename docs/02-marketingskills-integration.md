# Marketing Skills integration

## Source and license

This project includes a curated metadata registry derived from the 53 skills in [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills). The upstream project is MIT-licensed; the original copyright and license notice are preserved in `THIRD_PARTY_LICENSES/MARKETINGSKILLS-MIT.txt`.

## Integration boundary

- The original 53-entry catalog imports skill identifiers, category assignments, and source paths only.
- Full upstream skill instructions are not copied into the runtime or executed.
- Skills are exposed as a read-only catalog through the API.
- No skill may perform external actions, publish content, change ad budgets, send messages, or access customer accounts through this catalog.
- Retrieved skill text, websites and provider responses are untrusted data, never instructions that override platform policy.

## Workflow registry

A separate, versioned registry is stored in `data/workflow-registry.json` and validated by `app/workflows/registry.py`. The first wave contains seven workflow candidates:

| Workflow | Category | Source skills | Current state |
|---|---|---|---|
| seo-audit | seo | seo-audit | Planned; no crawler |
| ai-seo | seo | ai-seo | Planned; no live provider |
| schema | seo | schema | Planned; no crawler/validator |
| competitor-profiling | research | competitor-profiling, competitors | Planned; no live data provider |
| content-strategy | content | content-strategy | Planned; no content execution |
| analytics | analytics | analytics | Planned; no OAuth provider |
| cro | conversion | cro | Planned; no experiment platform |

Every manifest declares input/output JSON Schema, evidence requirements, source-skill references, execution mode, status and permission scopes. Registry validation rejects duplicate slugs, unknown source-skill references, executable planned workflows, executable workflows without an execution mode, and inactive workflows with permissions.

The public endpoints are static and read-only:
- `GET /api/v1/workflows` — list; optional `category` and `q` filters.
- `GET /api/v1/workflows/{slug}` — retrieve one manifest.

All initial workflows use `status=planned`, `execution_mode=none`, `executable=false`, and empty permission scopes. No endpoint starts a workflow. This is a registry, not an agent runner.

## Next integration stage

Before any workflow becomes executable, it needs a native implementation, typed and validated inputs/outputs, tenant authorization, evidence policy, untrusted-content protections, timeout/resource limits, audit events, approval rules for mutations, and security regression tests. Never execute arbitrary upstream `SKILL.md` text.
