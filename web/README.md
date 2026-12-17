# Web dashboard

This directory contains the Persian-first, bilingual dashboard served by the FastAPI application.

## Run locally

From the repository root:

```bash
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`. The API and dashboard share one origin, so session cookies and CSRF protection work without a permissive CORS policy.

## Implemented in this slice

- Sign-in through `POST /api/v1/auth/login` after retrieving a pre-authentication CSRF token.
- Session restoration through `GET /api/v1/auth/me` using the HttpOnly session cookie.
- Workspace listing through `GET /api/v1/tenants` and workspace selection with `X-Tenant-ID`.
- Tenant-scoped project listing through `GET /api/v1/projects`.
- Create projects with `POST /api/v1/projects`, update them with `PATCH /api/v1/projects/{id}`, and delete them with `DELETE /api/v1/projects/{id}`.
- Project controls follow workspace roles: owners/admins can delete; owners/admins/members can create and edit; viewers are read-only.
- Project names and URLs are rendered with DOM text nodes; API values are never inserted as HTML.
- Persian RTL and English LTR labels, responsive navigation, and a sign-out action.

## Explicit limitations

- Project creation, editing, and deletion are connected to the existing tenant-scoped API.
- SEO audit execution, findings, activity history, and reports are not implemented.
- The non-project KPI cards are placeholders and do not represent measured results.
- Workflow cards remain planned and non-executable.
- Production hosting, HTTPS termination, and a production deployment are not configured.
