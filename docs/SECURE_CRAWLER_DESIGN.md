# Phase 3 — Secure SEO Crawler Design

**Status:** URL policy and a bounded, IP-pinned HTTP transport primitive are implemented; no crawl endpoint or isolated worker is enabled.

## Security boundary

The crawler is an outbound network client exposed indirectly to tenant-supplied URLs. Treat every submitted URL, DNS answer, redirect, robots.txt URL, canonical URL, and discovered link as untrusted input. The API process must never fetch customer URLs itself.

## Required execution architecture

1. API validates request shape, tenant/project ownership, crawl policy and quotas, then enqueues a durable crawl job.
2. A separate worker pool performs fetches in a restricted network namespace/container. The worker has no route to cloud metadata, private networks, databases, control-plane services, or internal DNS zones.
3. A dedicated outbound proxy/firewall enforces public-destination egress as a second independent control. Application validation is not a substitute for network isolation.
4. The worker persists bounded response metadata and evidence. The API exposes tenant-scoped job status and report resources only.
5. Jobs are idempotent and resumable; per-tenant and per-host budgets are enforced centrally, not only in process memory.

## URL and SSRF policy

- Allow only HTTP and HTTPS; allow only matching ports 80 and 443.
- Reject credentials, fragments, malformed authorities, control characters, backslashes, single-label/intranet hostnames and scoped IP literals.
- Normalize IDNs before DNS resolution.
- Resolve all A/AAAA answers and reject the target if any answer is non-global (private, loopback, link-local, multicast, reserved, unspecified, documentation, or otherwise non-public). Explicitly reject IPv4-mapped IPv6, NAT64, 6to4 and Teredo transition addresses so embedded IPv4 destinations cannot bypass the address policy.
- Connect only to one of the exact validated IP addresses. Preserve the original Host header and TLS SNI. Do not allow the HTTP library to resolve the hostname again.
- Revalidate every redirect destination from scratch; cap redirects (recommended default: 5) and detect loops.
- Disable automatic redirects, environment proxy inheritance, cookies, authentication forwarding, and HTTP/2 connection coalescing unless separately proven safe.
- Reject DNS rebinding by pinning the validated address at connection time; re-resolve and revalidate on each new connection. A preflight DNS check followed by an ordinary hostname connection is not sufficient.
- Revalidate each discovered link before enqueueing it. Never fetch arbitrary href, canonical, sitemap, or robots targets without policy checks.
- Never expose raw internal resolver errors, credentials, or response bodies in logs.

The app/crawler/url_policy.py module validates URL shape, resolves DNS, screens all public-IP answers, and returns the approved address set. app/crawler/transport.py adds a custom aiohttp resolver that pins each hostname to those approved addresses, disables automatic redirects and environment proxy inheritance, revalidates each redirect with a fresh connector, optionally enforces the registered project's exact origin before DNS resolution on every hop, rejects compressed/non-HTML responses, and enforces byte and timeout ceilings. It now also accepts an optional registered-project origin and rejects an initial URL or any redirect outside that exact normalized scheme/host/port origin before resolving DNS for that hop. This is still only a transport primitive: no isolated worker, independent egress firewall, crawl queue, persistence, robots policy, authorization, or public crawl API exists. Do not treat it as a production-ready crawler or expose it directly to untrusted users.

## Persisted audit history (implemented foundation)

Completed analyzer results can now be stored in `seo_audit_runs`, linked to the tenant, project, and user that produced the run. The migration is `0004_seo_audit_runs`. The read-only endpoint `GET /api/v1/projects/{project_id}/audits?limit=20` returns the latest records for a project after checking the caller's tenant membership. The persistence service rejects results whose source URL origin differs from the registered project's origin.

This is a persistence and history slice, not a crawl execution system. No public endpoint currently starts a crawl or accepts arbitrary HTML. A trusted isolated worker must call the analysis and persistence services only after the SSRF-safe transport, outbound egress restrictions, robots policy, and queue/tenant quotas are in place.

## Deterministic SEO analysis (implemented foundation)

The pure `app/crawler/seo_analyzer.py` module analyzes a caller-supplied HTML document up to 1 MiB and returns structured metadata plus findings with rule IDs, severity, evidence and remediation. The first rules cover missing/short/long title and meta description, missing/multiple H1, missing/invalid canonical, and an observed `noindex` directive. It does not fetch URLs, execute JavaScript, persist reports, or claim a full technical SEO audit. It must only receive bounded HTML obtained through the isolated crawler path described above.

## Crawl controls

- Defaults (to be tuned with load tests): max depth 3, max pages 500 per site, max response 2 MiB, max HTML document 1 MiB, connect timeout 3 s, total timeout 10 s, max redirects 5, per-host concurrency 2, global concurrency bounded by worker capacity.
- Compressed responses are currently rejected; the transport streams identity-encoded bodies with a strict byte cap.
- Bound header count/size, URL length, DOM parsing time, extracted links, sitemap entries, and robots.txt size.
- Respect robots.txt and a configurable crawl delay. Cache robots policy with a bounded TTL; robots.txt is a politeness protocol, not an authorization or security boundary.
- Restrict content types to supported HTML/XML; do not execute JavaScript, download binaries, follow forms, submit requests, or load third-party subresources.
- Use GET/HEAD only, with GET as the crawler default. No POST, PUT, PATCH, DELETE, WebSocket, or arbitrary methods.
- Enforce per-tenant quotas, per-host token buckets, job deadlines, cancellation, and queue backpressure.

## Data model and API (future work)

Persist:
- crawl_jobs: tenant/project, normalized seed, policy snapshot, status, progress counters, timestamps, cancellation and failure code.
- crawl_pages: job, requested/final URL, status, content type, bounded byte count, canonical URL, title, description, robots directives, fetched timestamp, content hash.
- crawl_findings: page, stable rule ID, severity, evidence excerpt/selector, source URL and rule version.
- crawl_host_state: robots cache, next permitted request time, and host concurrency lease.

All customer-facing reads must be tenant-scoped and use existing identity/membership dependencies. Planned API surface:
- POST /api/v1/projects/{project_id}/crawls — create a job (requires authenticated tenant member and quota).
- GET /api/v1/crawls/{job_id} — status and progress.
- GET /api/v1/crawls/{job_id}/report — findings and evidence.
- POST /api/v1/crawls/{job_id}/cancel — cancel an owned job.
These routes are not implemented in this slice. A crawl job is not executable until worker isolation, pinned transport, persistence, authorization, quotas and security tests all exist.

## Test and release gates

Unit tests must cover URL parsing, IPv4/IPv6 special-use ranges, mixed public/private DNS answers, IDNs, userinfo, unusual ports, malformed URLs, empty DNS answers, and redirect revalidation. Integration tests must use a fake resolver and fake transport; CI must not make arbitrary internet requests.

Before enabling any public crawling, add adversarial tests for:
- redirects from public to private/link-local/metadata IPs;
- DNS answer changes between validation and connection;
- IPv4-mapped IPv6 and alternate IP representations;
- redirect loops and excessive redirect chains;
- slow headers/bodies, timeouts, oversized and compressed responses;
- robots.txt redirects and hostile sitemap/link targets;
- per-host concurrency, global queue pressure, cancellation and tenant quota isolation;
- tenant A attempting to read/cancel tenant B jobs;
- worker egress denial to private ranges and cloud metadata.

Release gate: no public crawl endpoint until worker isolation and independent egress controls are deployed, transport and adversarial integration tests pass, persistence/authorization/quotas are implemented, and an independent security review is complete.
