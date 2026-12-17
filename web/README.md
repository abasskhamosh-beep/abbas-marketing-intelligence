# Web dashboard preview

This directory contains the Phase 4 static UI shell for Abbas Marketing Intelligence.

## Run locally

From the repository root, serve the folder with any static HTTP server, for example:

```bash
python -m http.server 4173 --directory web
```

Then open `http://127.0.0.1:4173`.

## Included in this slice

- Responsive Persian RTL dashboard with an English LTR toggle.
- Accessible navigation, skip link, status announcements, and mobile navigation drawer.
- Project table search and demo navigation interactions.
- No third-party JavaScript dependencies.

## Explicit limitations

This is a front-end preview only. Metrics and project rows are sample data. Authentication, API requests, project creation, audit execution, and workflow execution are not connected. Workflow cards are marked planned. Do not use the sample metrics as business or SEO evidence.
