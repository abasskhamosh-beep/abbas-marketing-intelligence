# API Specification

**Status:** Contract outline — endpoints are not implemented or verified.

## Standards
- REST API with version prefix, initially `/api/v1`
- OpenAPI documentation generated from FastAPI
- JSON request/response bodies
- Consistent validation and error envelope
- Pagination, filtering, sorting, and rate limits
- UTC timestamps and stable resource identifiers

## Proposed resource groups
- `/auth`: login, logout, refresh, MFA
- `/users`, `/organizations`, `/memberships`
- `/websites`, `/integrations`
- `/crawls`, `/seo/audits`, `/seo/issues`
- `/keywords`, `/competitors`
- `/content`, `/marketing`
- `/reports`
- `/automation/workflows`, `/automation/runs`, `/approvals`
- `/ai/providers`, `/ai/usage`
- `/plans`, `/subscriptions`, `/payments`, `/usage`
- `/wordpress/connections`

## API requirements
- Authenticate and authorize every protected operation.
- Derive tenant scope from trusted identity/membership context, never from an unchecked client-supplied tenant ID.
- Validate all input and constrain resource sizes.
- Use idempotency keys for retryable side-effecting operations.
- Return job identifiers and status for long-running tasks.
- Do not expose secrets in responses or logs.
- Document provider errors, rate limits, and partial data.

## Example error shape
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "request_id": "opaque-request-id"
  }
}
```

## Pending
Exact schemas, endpoint methods, status codes, auth mechanism, and compatibility policy will be defined after implementation and MVP scope are confirmed.
