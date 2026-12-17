# Secure Crawl Execution Plan

**Status:** Design and acceptance criteria only. This document does not enable crawling, create a worker, or authorize network access.

## Objective

Complete the missing execution path between a registered project, the existing bounded crawler transport, the deterministic HTML analyzer, and the existing tenant-scoped audit history. The API process must never fetch customer-controlled URLs. Public crawling remains disabled until every release gate in this document is met.

## Current verified foundation

- Project records are tenant-scoped and have a registered website URL.
- URL policy rejects non-public destinations and the HTTP transport pins approved DNS answers, disables automatic redirects, applies byte/time limits, and can enforce the exact project origin on each hop.
- The deterministic analyzer accepts bounded HTML and produces structured findings.
- SEO audit records can be persisted and listed through a tenant-scoped, read-only endpoint.

These foundations do not constitute an executable or production-safe crawler. In particular, there is no isolated worker, independently enforced egress policy, durable crawl queue, robots policy, crawl job lifecycle, or end-to-end crawl integration.

## Target execution flow

1. **Request/API layer**
   - Authenticate the user and resolve the active tenant from server-side membership.
   - Load the project through tenant-scoped access; never trust a tenant ID supplied by the caller.
   - Derive the seed URL and allowed origin from the stored project record, not from an arbitrary request URL.
   - Validate crawl options against server-owned limits.
   - Enforce per-tenant active-job and daily-page budgets before enqueueing.
   - Create an idempotent job record and enqueue only its opaque job ID.

2. **Queue and scheduler**
   - Use a durable queue with bounded retries, visibility timeout, dead-letter handling, and explicit cancellation.
   - Enforce global, per-tenant, and per-host concurrency centrally.
   - Apply per-host token buckets and a crawl deadline; do not rely on in-memory limits in a single worker process.
   - Make job transitions explicit: queued, running, completed, failed, cancelling, cancelled.
   - Store a stable failure code separately from sanitized diagnostic details.

3. **Isolated worker**
   - Run separately from the API in a dedicated container/network namespace or equivalent isolation boundary.
   - Have no route to the API control plane, database, Redis administration interface, cloud metadata, private networks, loopback services, or internal DNS zones.
   - Do not mount application secrets or provider credentials into the crawler.
   - Apply CPU, memory, file descriptor, process, wall-clock, and temporary-storage limits.
   - Use a dedicated egress proxy/firewall as an independent enforcement layer. Deny private, loopback, link-local, multicast, reserved, metadata, and internal destinations at the network layer as well as in application policy.
   - Fail closed if the egress policy cannot be reached or verified.

4. **Fetch policy**
   - Seed only from the registered project origin. Keep the allowed origin exact (normalized scheme, host, and port); do not silently expand to subdomains or alternate ports.
   - Revalidate DNS and every redirect hop; connect only to validated pinned addresses.
   - Permit only HTTP/HTTPS and the explicitly supported ports; use GET only.
   - Disable cookies, authentication forwarding, environment proxy inheritance, automatic redirects, and third-party subresource loading.
   - Bound URL length, redirect count, response headers, response bytes, HTML bytes, parsing time, discovered links, sitemap entries, and total pages.
   - Reject unsupported content types and compressed responses unless bounded decompression is separately designed and tested.
   - Detect redirect loops and mixed public/private DNS answers; reject a host if any returned address violates policy.
   - Do not fetch canonical targets, hrefs, sitemap entries, or robots redirects until each target passes the same policy.

5. **Robots and politeness**
   - Fetch robots.txt through the same isolated transport and destination checks.
   - Bound robots response size, redirects, parse time, and cache TTL.
   - Apply applicable disallow rules and a conservative configurable crawl delay.
   - Treat robots.txt as a politeness policy, never as an SSRF or authorization control.
   - Define behavior for unavailable, malformed, or disallowed robots responses before release; default to fail closed for ambiguous policy results.

6. **Analysis and persistence**
   - Pass only bounded HTML to the pure analyzer; never execute JavaScript or page scripts.
   - Persist page metadata and evidence with stable rule IDs and analyzer version.
   - Store only the minimum response data needed; avoid retaining full page bodies by default.
   - Persist audit runs and findings with tenant, project, job, and creator ownership.
   - Use transactions and idempotency keys so worker retries cannot duplicate reports.
   - Sanitize and cap all evidence excerpts and error messages before returning them to users.

7. **Read APIs and dashboard**
   - Expose tenant-scoped job status, progress, report, and cancellation operations only after the underlying lifecycle is implemented.
   - Return 404 for resources outside the active tenant to avoid existence disclosure.
   - Re-check membership and project ownership for every read and cancellation.
   - Render progress, timestamps, page counts, findings, severity, and evidence in the dashboard; never show raw internal errors.

## Proposed data model

Introduce only after reviewing existing naming and migration conventions:

- `crawl_jobs`: tenant_id, project_id, requested_by, idempotency_key, seed_url, policy_version, status, progress counters, created_at, started_at, finished_at, deadline_at, sanitized_failure_code.
- `crawl_pages`: job_id, tenant_id, project_id, requested_url, final_url, HTTP status, content_type, bytes_read, content_hash, fetched_at, parsed metadata.
- `crawl_findings`: job_id, page_id, tenant_id, project_id, rule_id, rule_version, severity, evidence, remediation.
- `crawl_host_state`: normalized host, robots cache and expiry, next_allowed_at, concurrency lease metadata.

Use foreign keys and indexes that support tenant-scoped access. Decide retention, deletion, and cascade behavior explicitly before migration. Do not store raw credentials, cookies, or unrestricted HTML.

## API contract (future; not implemented)

- `POST /api/v1/projects/{project_id}/crawls`: enqueue a crawl from the project's registered URL; request body contains bounded options only, not a free-form target URL.
- `GET /api/v1/crawls/{job_id}`: retrieve status and progress.
- `GET /api/v1/crawls/{job_id}/report`: retrieve a tenant-scoped report.
- `POST /api/v1/crawls/{job_id}/cancel`: request cancellation of an owned job.

All routes require authentication, tenant membership, project authorization, rate limits, and audit events. No endpoint should accept arbitrary HTML or act as a general-purpose URL fetch proxy.

## Required test matrix

### Unit tests
- URL normalization, IDNs, userinfo, fragments, unusual ports, malformed authorities, backslashes, control characters, single-label hosts, scoped IPv6.
- IPv4/IPv6 special-use ranges and mixed public/private DNS answers.
- DNS changes, resolver failures, IPv4-mapped IPv6, NAT64, 6to4, Teredo.
- Redirect loops, excessive hops, origin changes, and redirect targets resolving to private/metadata ranges.
- Content type, content encoding, header limits, body limits, timeout and parser limits.
- Robots parsing, cache expiry, disallow rules, and crawl-delay handling.
- Job state transitions, idempotency, retries, cancellation and quota accounting.

### Integration and security tests
- Fake DNS and fake HTTP servers only; CI must not crawl arbitrary internet hosts.
- Prove the worker cannot reach private networks, metadata endpoints, database, queue administration, or API control-plane addresses.
- Prove network egress denies destinations even if application URL validation is bypassed.
- Prove tenant A cannot inspect, cancel, or retrieve tenant B jobs or reports.
- Prove worker retries do not duplicate pages, findings, or audit records.
- Prove cancellation and deadline enforcement terminate in-flight work.
- Prove oversized/slow/malformed responses cannot exhaust worker resources.

### Browser tests
- Authenticated project owner starts an allowed crawl and sees status/progress/report.
- Viewer and unauthorized roles cannot enqueue or cancel jobs.
- Cross-tenant IDs remain inaccessible.
- Loading, empty, failed, cancelled, and completed states are accessible in Persian/English and RTL/LTR.

## Release gates

Do not expose crawl creation to users until all are true:

1. Worker isolation is demonstrated in the deployed environment.
2. Independent egress firewall/proxy policy is tested and fail-closed.
3. URL/DNS/redirect adversarial integration tests pass.
4. Robots, quotas, concurrency, deadlines, retries, and cancellation are implemented.
5. Tenant isolation and idempotent persistence tests pass.
6. Dashboard browser tests pass.
7. Logging, metrics, alerts, retention, and incident response are documented.
8. Independent security review has no unresolved critical/high findings.
9. Product owner explicitly approves enabling the feature.

## Implementation sequence

- **A — Contract and schema:** review existing models/configuration; add job lifecycle schema and migration only after agreeing retention and state transitions.
- **B — Queue adapter:** implement a durable queue interface and deterministic fake adapter for tests.
- **C — Worker boundary:** build the worker image and deployment policy with deny-by-default egress; verify isolation before connecting a real target.
- **D — Policy engine:** add robots, quotas, host scheduling, cancellation, and deadlines.
- **E — Pipeline:** connect project seed -> worker fetch -> bounded analyzer -> idempotent persistence.
- **F — API/UI:** add tenant-scoped lifecycle endpoints and dashboard progress/report views.
- **G — Verification:** complete unit, integration, network isolation, tenant, and browser tests; obtain independent security review.

No cloud resources, paid services, external provider accounts, production deployment, or public crawl activation are part of this plan.


## Implementation update — schema foundation

The first schema increment is now implemented in the feature branch:

- `crawl_jobs` stores tenant, project, and requester ownership; requested URL; optional tenant-scoped idempotency key; status; retry counters; worker lease metadata; timestamps; and sanitized failure fields.
- Allowed states are constrained at the database boundary to `pending`, `running`, `succeeded`, `failed`, and `cancelled`.
- Database checks reject negative attempt counts and non-positive retry limits.
- Indexes support status/creation-time scheduling and tenant/project history queries.
- Foreign keys enforce tenant, project, and requester references. A downgrade refuses to drop non-empty crawl-job data.
- No enqueue endpoint, queue adapter, scheduler, worker, lease-claiming routine, network execution, or public crawl capability has been implemented.

The model and migration are a durable persistence contract only. The next increment should add a deterministic queue interface and lifecycle service with concurrency/idempotency tests before any worker is connected. The execution plan's target-state names above are conceptual; the implemented database states are the five values listed in this section.


## Implementation update — tenant-safe job application service

The next increment adds `app/crawler/job_service.py`:

- `enqueue_crawl_job` verifies the requester belongs to the supplied membership, resolves the project inside that tenant, and requires the requested URL to use the registered project's exact HTTP(S) origin.
- Optional idempotency keys are tenant-scoped. Repeating the same key and payload returns the existing job; reusing the key for a different project or URL is rejected.
- Retry limits are bounded to 1–10 attempts (default 3).
- `list_crawl_jobs` reads only the selected tenant/project history and limits requests to 1–100 records.
- `cancel_pending_crawl_job` cancels only pending jobs. Running and terminal jobs remain unchanged.
- Tests cover pending creation, tenant/requester isolation, origin checks, idempotency, listing and cancellation.

This is an application-level persistence service, not a queue adapter. It does not dispatch jobs, claim leases, perform network access, or expose an HTTP endpoint. A pending row will remain pending until a separately isolated worker/queue integration is designed, implemented and verified. The worker must still apply the existing SSRF-safe transport policy on every request and redirect hop; matching the project's origin here is an additional ownership boundary, not a replacement for network controls.

## Implementation update — atomic lease lifecycle

The feature branch now includes a queue-neutral lifecycle service in `app/crawler/job_service.py`:

- `claim_crawl_job` atomically changes one pending job to running, assigns a bounded worker identity and lease expiry, and increments the attempt counter. It claims by opaque job ID; it does not select or dispatch work from a queue.
- `renew_crawl_job_lease` accepts only the current owner of a still-unexpired running lease.
- `complete_crawl_job` accepts only the current lease owner before expiry, marks the job succeeded, records completion, and clears lease metadata.
- `fail_crawl_job` records a bounded error code/message, returns the job to pending while attempts remain, and marks it failed after the configured attempt limit.
- `recover_expired_crawl_job` atomically requeues an expired lease while attempts remain, otherwise marks it failed. It clears stale lease ownership in either case.
- Lifecycle writes use conditional SQL UPDATE statements so status, owner, and expiry checks happen at the database write boundary. Successful writes expire the ORM identity map to avoid returning stale in-session state.
- Worker IDs are limited to 128 characters; leases are limited to 1–3600 seconds; failure codes to 64 safe identifier characters; and failure messages to 2000 characters with control characters removed.
- Tests cover claim exclusivity, attempt counting, owner-only heartbeat/completion/failure, expired lease rejection and recovery, retry exhaustion, and invalid lease/worker input.

These transitions are database primitives only. At this point there is a PostgreSQL claim-next primitive, but there is still no queue adapter abstraction, heartbeat process, worker runtime, endpoint, network execution, independent egress isolation, robots policy, quotas, or production deployment. PostgreSQL concurrency behavior must receive dedicated integration testing before connecting a worker; the current CI suite is not a substitute for deployed network-isolation verification.

## Implementation update — concurrency and stale-worker hardening

The lifecycle service now includes the following additional safeguards:

- Pending-job cancellation is a single conditional SQL UPDATE scoped to tenant, project, job ID, and `status = 'pending'`. This prevents a stale ORM read from overwriting a concurrent worker claim.
- Every claim increments `attempt_count`. Lease renewal, completion, and failure must present that exact attempt number as a fencing generation in addition to the worker identity and unexpired lease. A delayed process from attempt 1 cannot mutate a job after attempt 2 has been claimed, even if the worker identity string is reused.
- The attempt generation is already persisted in the job row; no additional migration is required.
- `claim_next_crawl_job` now selects the oldest eligible pending job with PostgreSQL `FOR UPDATE SKIP LOCKED`, then performs the conditional claim while retaining the row lock in the caller's transaction. It deliberately rejects non-PostgreSQL dialects rather than implying SQLite provides equivalent queue concurrency semantics.
- A PostgreSQL CI integration test holds the first worker's transaction open while a second worker claims another row, verifying distinct claims under row-lock skipping.
- Enqueue validation now rejects non-string URLs and boolean retry limits instead of allowing Python's bool-as-int behavior.

The worker must commit the claim transaction immediately, then perform work outside the database transaction. The attempt count is a fencing token for database state transitions; it does not make external side effects exactly-once. Any future worker pipeline must remain idempotent and treat execution as at-least-once.
