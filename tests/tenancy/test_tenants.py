from uuid import UUID

from sqlalchemy import select

from app.db.models import Membership, Tenant, User


def get_csrf(client):
    response = client.get("/api/v1/auth/csrf")
    assert response.status_code == 200
    return response.json()["csrf_token"]


def signup(client, email, tenant_name):
    csrf = get_csrf(client)
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": email,
            "password": "CorrectHorseBatteryStaple!23",
            "tenant_name": tenant_name,
        },
        headers={"X-CSRF-Token": csrf},
    )
    assert response.status_code == 201
    return response.json()


def switch_to_second_user(client, email="member@example.com"):
    client.cookies.clear()
    return signup(client, email, "Member workspace")


def test_signup_creates_owner_membership(auth_env):
    client, factory = auth_env
    body = signup(client, "owner@example.com", "Owner workspace")

    with factory() as db:
        membership = db.scalar(
            select(Membership).where(
                Membership.user_id == UUID(body["user"]["id"]),
                Membership.tenant_id == UUID(body["tenant"]["id"]),
            )
        )
        assert membership is not None
        assert membership.role == "owner"


def test_user_can_create_another_tenant_as_owner(auth_env):
    client, _ = auth_env
    signup(client, "owner@example.com", "First workspace")
    csrf = client.get("/api/v1/auth/me").json()["csrf_token"]

    response = client.post(
        "/api/v1/tenants",
        json={"name": "Second workspace"},
        headers={"X-CSRF-Token": csrf},
    )
    assert response.status_code == 201
    assert response.json()["name"] == "Second workspace"
    assert response.json()["role"] == "owner"


def test_tenant_list_is_scoped_to_authenticated_user(auth_env):
    client, _ = auth_env
    signup(client, "owner@example.com", "Owner workspace")
    csrf = client.get("/api/v1/auth/me").json()["csrf_token"]
    assert client.post(
        "/api/v1/tenants",
        json={"name": "Second workspace"},
        headers={"X-CSRF-Token": csrf},
    ).status_code == 201

    client.cookies.clear()
    signup(client, "member@example.com", "Member workspace")
    response = client.get("/api/v1/tenants")

    assert response.status_code == 200
    assert len(response.json()["tenants"]) == 1
    assert response.json()["tenants"][0]["name"] == "Member workspace"


def test_non_member_cannot_access_another_tenant(auth_env):
    client, _ = auth_env
    owner = signup(client, "owner@example.com", "Owner workspace")
    client.cookies.clear()
    signup(client, "member@example.com", "Member workspace")

    response = client.get(f"/api/v1/tenants/{owner['tenant']['id']}/members")
    assert response.status_code == 404


def test_member_role_cannot_list_tenant_members(auth_env):
    client, factory = auth_env
    owner = signup(client, "owner@example.com", "Owner workspace")
    client.cookies.clear()
    member = signup(client, "member@example.com", "Member workspace")

    with factory.begin() as db:
        db.add(
            Membership(
                tenant_id=UUID(owner["tenant"]["id"]),
                user_id=UUID(member["user"]["id"]),
                role="member",
            )
        )

    response = client.get(f"/api/v1/tenants/{owner['tenant']['id']}/members")
    assert response.status_code == 403


def test_current_tenant_requires_selection_when_user_has_multiple(auth_env):
    client, _ = auth_env
    signup(client, "owner@example.com", "First workspace")
    csrf = client.get("/api/v1/auth/me").json()["csrf_token"]
    created = client.post(
        "/api/v1/tenants",
        json={"name": "Second workspace"},
        headers={"X-CSRF-Token": csrf},
    )
    second_id = created.json()["id"]

    assert client.get("/api/v1/tenants/current").status_code == 400
    selected = client.get(
        "/api/v1/tenants/current",
        headers={"X-Tenant-ID": second_id},
    )
    assert selected.status_code == 200
    assert selected.json()["tenant_id"] == second_id


def test_current_tenant_does_not_accept_another_users_tenant_id(auth_env):
    client, _ = auth_env
    owner = signup(client, "owner@example.com", "Owner workspace")
    client.cookies.clear()
    signup(client, "member@example.com", "Member workspace")

    response = client.get(
        "/api/v1/tenants/current",
        headers={"X-Tenant-ID": owner["tenant"]["id"]},
    )
    assert response.status_code == 404
