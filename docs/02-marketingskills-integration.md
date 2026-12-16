# Marketing Skills integration

## Source and license

This project includes a curated metadata registry derived from the 53 skills in [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills). The upstream project is MIT-licensed; the original copyright and license notice are preserved in `THIRD_PARTY_LICENSES/MARKETINGSKILLS-MIT.txt`.

## Integration boundary

- The MVP currently imports skill identifiers, category assignments, and source paths only.
- Full upstream skill instructions are not copied into the runtime or executed.
- Skills are exposed as a read-only catalog through the API.
- No skill may perform external actions, publish content, change ad budgets, send messages, or access customer accounts through this catalog.
- Future execution workflows must be explicitly approved, permission-scoped, auditable, and separated from read-only analysis.

## Initial API

- `GET /api/skills` — list all skills; optional `category` and `q` filters.
- `GET /api/skills/{slug}` — retrieve one skill metadata record.
- `GET /api/skills/categories` — list categories and their skill counts.

## Next integration stage

Add workflow definitions for a small first wave: `seo-audit`, `ai-seo`, `schema`, `competitor-profiling`, `content-strategy`, `analytics`, and `cro`. These are candidates, not yet executable agents. Each workflow needs input schemas, output contracts, evidence requirements, and tests before activation.
