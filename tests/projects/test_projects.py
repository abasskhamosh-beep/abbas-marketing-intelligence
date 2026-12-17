from uuid import UUID
from sqlalchemy import select
from app.db.models import Membership

def csrf(client):
    response = client.get("/api/v1/auth/csrf")
    assert response.status_code == 200
    return response.json()["csrf_token"]

def signup(client, email="owner@example.com", tenant_name="Workspace"):
    token = csrf(client)
    response = client.post("/api/v1/auth/signup", json={"email": email, "password": "CorrectHorseBatteryStaple!23", "tenant_name": tenant_name}, headers={"X-CSRF-Token": token})
    assert response.status_code == 201
    return response.json()

def test_anonymous_project_endpoints_are_denied(auth_env):
    client, _ = auth_env
    assert client.get("/api/v1/projects").status_code == 401
    assert client.get("/api/projects").status_code == 401
    assert client.post("/api/v1/projects", json={"name":"X","website_url":"https://x.example"}).status_code == 401

def test_project_crud_is_tenant_scoped(auth_env):
    client, _ = auth_env
    account = signup(client)
    token = account["csrf_token"]
    created = client.post("/api/v1/projects", json={"name":"Project A","website_url":"https://example.com"}, headers={"X-CSRF-Token":token})
    assert created.status_code == 201
    project = created.json()
    assert project["tenant_id"] == account["tenant"]["id"]
    assert client.get("/api/v1/projects").json()["projects"][0]["id"] == project["id"]
    assert client.get(f"/api/v1/projects/{project['id']}").status_code == 200
    updated = client.patch(f"/api/v1/projects/{project['id']}", json={"name":"Updated Project"}, headers={"X-CSRF-Token":token})
    assert updated.status_code == 200
    assert updated.json()["name"] == "Updated Project"
    deleted = client.delete(f"/api/v1/projects/{project['id']}", headers={"X-CSRF-Token":token})
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/projects/{project['id']}").status_code == 404

def test_same_url_can_exist_in_different_tenants_and_cross_tenant_reads_are_denied(auth_env):
    client, _ = auth_env
    account = signup(client)
    token = account["csrf_token"]
    first = client.post("/api/v1/projects", json={"name":"First","website_url":"https://same.example"}, headers={"X-CSRF-Token":token})
    assert first.status_code == 201
    first_id = first.json()["id"]
    second_tenant = client.post("/api/v1/tenants", json={"name":"Second workspace"}, headers={"X-CSRF-Token":token})
    assert second_tenant.status_code == 201
    second_id = second_tenant.json()["id"]

    assert client.get("/api/v1/projects").status_code == 400
    second_list = client.get("/api/v1/projects", headers={"X-Tenant-ID":second_id})
    assert second_list.status_code == 200 and second_list.json()["projects"] == []
    assert client.get(f"/api/v1/projects/{first_id}", headers={"X-Tenant-ID":second_id}).status_code == 404
    assert client.patch(f"/api/v1/projects/{first_id}", json={"name":"Intrusion"}, headers={"X-Tenant-ID":second_id,"X-CSRF-Token":token}).status_code == 404
    assert client.delete(f"/api/v1/projects/{first_id}", headers={"X-Tenant-ID":second_id,"X-CSRF-Token":token}).status_code == 404

    same_url = client.post("/api/v1/projects", json={"name":"Second","website_url":"https://same.example"}, headers={"X-Tenant-ID":second_id,"X-CSRF-Token":token})
    assert same_url.status_code == 201

def test_other_user_cannot_select_a_tenant_they_do_not_belong_to(auth_env):
    client, _ = auth_env
    owner = signup(client)
    client.cookies.clear()
    signup(client, email="other@example.com", tenant_name="Other")
    response = client.get("/api/v1/projects", headers={"X-Tenant-ID":owner["tenant"]["id"]})
    assert response.status_code == 404

def test_viewer_cannot_create_or_delete_projects(auth_env):
    client, factory = auth_env
    account = signup(client)
    token = account["csrf_token"]
    created = client.post("/api/v1/projects", json={"name":"Read only","website_url":"https://readonly.example"}, headers={"X-CSRF-Token":token})
    assert created.status_code == 201
    with factory.begin() as db:
        membership = db.scalar(select(Membership).where(Membership.tenant_id == UUID(account["tenant"]["id"]), Membership.user_id == UUID(account["user"]["id"])))
        membership.role = "viewer"
    assert client.post("/api/v1/projects", json={"name":"Blocked","website_url":"https://blocked.example"}, headers={"X-CSRF-Token":token}).status_code == 403
    assert client.delete(f"/api/v1/projects/{created.json()['id']}", headers={"X-CSRF-Token":token}).status_code == 403

def test_legacy_project_routes_remain_authenticated_and_deprecated(auth_env):
    client, _ = auth_env
    account = signup(client)
    response = client.get("/api/projects")
    assert response.status_code == 200
    assert response.headers["Deprecation"] == "true"
    created = client.post("/api/projects", json={"name":"Legacy alias","website_url":"https://legacy.example"}, headers={"X-CSRF-Token":account["csrf_token"]})
    assert created.status_code == 201
    assert created.headers["Deprecation"] == "true"


def test_duplicate_url_within_tenant_returns_conflict(auth_env):
    client, _ = auth_env
    account = signup(client)
    headers = {"X-CSRF-Token": account["csrf_token"]}
    first = client.post(
        "/api/v1/projects",
        json={"name": "First", "website_url": "https://duplicate.example"},
        headers=headers,
    )
    assert first.status_code == 201
    duplicate = client.post(
        "/api/v1/projects",
        json={"name": "Duplicate", "website_url": "https://duplicate.example"},
        headers=headers,
    )
    assert duplicate.status_code == 409
