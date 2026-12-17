"""Tenant-scoped SEO audit history API and persistence behavior."""
from uuid import UUID

import pytest
from sqlalchemy import select

from app.crawler.seo_analyzer import analyze_html
from app.crawler.audit_service import create_audit_run
from app.db.models import Membership, Project, User


def csrf(client):
    response = client.get("/api/v1/auth/csrf")
    assert response.status_code == 200
    return response.json()["csrf_token"]


def signup(client, email="owner@example.com", tenant_name="Workspace"):
    token = csrf(client)
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": email,
            "password": "CorrectHorseBatteryStaple!23",
            "tenant_name": tenant_name,
        },
        headers={"X-CSRF-Token": token},
    )
    assert response.status_code == 201
    return response.json()


def test_audit_history_requires_authentication(auth_env):
    client, _ = auth_env
    assert client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000/audits").status_code == 401


def test_audit_history_is_persisted_and_scoped_to_project_and_tenant(auth_env):
    client, factory = auth_env
    account = signup(client)
    token = account["csrf_token"]
    project_response = client.post(
        "/api/v1/projects",
        json={"name": "Main site", "website_url": "https://example.com"},
        headers={"X-CSRF-Token": token},
    )
    assert project_response.status_code == 201
    project_id = UUID(project_response.json()["id"])

    html = """<html><head><title>Example company services and solutions</title>
    <meta name="description" content="Explore the services, expertise and solutions offered by this example company.">
    <link rel="canonical" href="https://example.com/"></head>
    <body><h1>Example company</h1><p>Useful visible content for a simple audit.</p></body></html>"""
    result = analyze_html("https://example.com/", html)
    with factory.begin() as db:
        membership = db.scalar(
            select(Membership).where(
                Membership.tenant_id == UUID(account["tenant"]["id"]),
                Membership.user_id == UUID(account["user"]["id"]),
            )
        )
        project = db.get(Project, project_id)
        assert project is not None
        user = db.get(User, UUID(account["user"]["id"]))
        saved = create_audit_run(db, membership, user, project_id, result)
        audit_id = saved.id

    history = client.get(f"/api/v1/projects/{project_id}/audits")
    assert history.status_code == 200
    payload = history.json()
    assert len(payload) == 1
    assert payload[0]["id"] == str(audit_id)
    assert payload[0]["project_id"] == str(project_id)
    assert payload[0]["source_url"] == "https://example.com/"
    assert payload[0]["title"] == "Example company services and solutions"
    assert isinstance(payload[0]["findings"], list)

    second_tenant = client.post(
        "/api/v1/tenants",
        json={"name": "Another workspace"},
        headers={"X-CSRF-Token": token},
    )
    assert second_tenant.status_code == 201
    foreign = client.get(
        f"/api/v1/projects/{project_id}/audits",
        headers={"X-Tenant-ID": second_tenant.json()["id"]},
    )
    assert foreign.status_code == 404


def test_audit_history_does_not_accept_an_unregistered_project(auth_env):
    client, _ = auth_env
    signup(client)
    response = client.get("/api/v1/projects/00000000-0000-0000-0000-000000000000/audits")
    assert response.status_code == 404


def test_audit_persistence_rejects_results_from_a_different_origin(auth_env):
    client, factory = auth_env
    account = signup(client)
    project_response = client.post(
        "/api/v1/projects",
        json={"name": "Main site", "website_url": "https://example.com"},
        headers={"X-CSRF-Token": account["csrf_token"]},
    )
    project_id = UUID(project_response.json()["id"])
    result = analyze_html(
        "https://attacker.example/",
        "<html><body><h1>Untrusted source</h1></body></html>",
    )
    with factory.begin() as db:
        membership = db.scalar(
            select(Membership).where(
                Membership.tenant_id == UUID(account["tenant"]["id"]),
                Membership.user_id == UUID(account["user"]["id"]),
            )
        )
        project = db.get(Project, project_id)
        assert project is not None
        user = db.get(User, UUID(account["user"]["id"]))
        with pytest.raises(ValueError, match="same origin"):
            create_audit_run(db, membership, user, project_id, result)
