from datetime import datetime, timedelta, timezone
from hashlib import sha256
from uuid import UUID

from pwdlib import PasswordHash
from sqlalchemy import select

from app.db.models import User, UserSession


def get_csrf(client):
    response = client.get("/api/v1/auth/csrf")
    assert response.status_code == 200
    return response.json()["csrf_token"]


def signup(client, email="owner@example.com", password="CorrectHorseBatteryStaple!23"):
    csrf = get_csrf(client)
    return client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": password, "tenant_name": "Owner workspace"},
        headers={"X-CSRF-Token": csrf},
    )


def test_anonymous_user_cannot_read_current_identity(auth_env):
    client, _ = auth_env
    assert client.get("/api/v1/auth/me").status_code == 401


def test_signup_requires_pre_auth_csrf(auth_env):
    client, _ = auth_env
    response = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "owner@example.com",
            "password": "CorrectHorseBatteryStaple!23",
            "tenant_name": "Owner workspace",
        },
    )
    assert response.status_code == 403


def test_signup_hashes_password_and_creates_owner_session(auth_env):
    client, factory = auth_env
    response = signup(client)

    assert response.status_code == 201
    body = response.json()
    assert body["user"]["email"] == "owner@example.com"
    assert body["tenant"]["name"] == "Owner workspace"
    assert body["csrf_token"]

    raw_token = client.cookies.get("ami_session")
    assert raw_token
    assert "httponly" in response.headers["set-cookie"].casefold()
    assert "samesite=lax" in response.headers["set-cookie"].casefold()

    with factory() as db:
        user = db.scalar(select(User).where(User.email == "owner@example.com"))
        assert user is not None
        assert user.password_hash != "CorrectHorseBatteryStaple!23"
        assert PasswordHash.recommended().verify(
            "CorrectHorseBatteryStaple!23", user.password_hash
        )
        session = db.scalar(
            select(UserSession).where(UserSession.user_id == user.id)
        )
        assert session is not None
        assert session.token_hash != raw_token
        assert session.token_hash == sha256(raw_token.encode()).hexdigest()


def test_signup_rejects_short_password(auth_env):
    client, _ = auth_env
    csrf = get_csrf(client)
    response = client.post(
        "/api/v1/auth/signup",
        json={"email": "short@example.com", "password": "short", "tenant_name": "Workspace"},
        headers={"X-CSRF-Token": csrf},
    )
    assert response.status_code == 422


def test_login_verifies_password_and_creates_a_new_session(auth_env):
    client, _ = auth_env
    assert signup(client).status_code == 201
    client.cookies.clear()

    csrf = get_csrf(client)
    payload = {"email": "owner@example.com", "password": "wrong-password"}
    wrong = client.post("/api/v1/auth/login", json=payload, headers={"X-CSRF-Token": csrf})
    assert wrong.status_code == 401

    payload["password"] = "CorrectHorseBatteryStaple!23"
    valid = client.post("/api/v1/auth/login", json=payload, headers={"X-CSRF-Token": csrf})
    assert valid.status_code == 200
    assert client.cookies.get("ami_session")
    assert valid.json()["csrf_token"]


def test_logout_revokes_current_session(auth_env):
    client, _ = auth_env
    created = signup(client)
    assert created.status_code == 201

    response = client.post(
        "/api/v1/auth/logout",
        headers={"X-CSRF-Token": created.json()["csrf_token"]},
    )
    assert response.status_code == 204
    assert client.get("/api/v1/auth/me").status_code == 401


def test_logout_rejects_invalid_csrf_token(auth_env):
    client, _ = auth_env
    assert signup(client).status_code == 201

    response = client.post(
        "/api/v1/auth/logout",
        headers={"X-CSRF-Token": "not-the-cookie-token"},
    )
    assert response.status_code == 403
    assert client.get("/api/v1/auth/me").status_code == 200


def test_revoked_session_is_rejected(auth_env):
    client, factory = auth_env
    assert signup(client).status_code == 201
    raw_token = client.cookies.get("ami_session")
    token_hash = sha256(raw_token.encode()).hexdigest()

    with factory.begin() as db:
        session = db.scalar(select(UserSession).where(UserSession.token_hash == token_hash))
        session.revoked_at = datetime.now(timezone.utc)

    assert client.get("/api/v1/auth/me").status_code == 401


def test_expired_session_is_rejected(auth_env):
    client, factory = auth_env
    assert signup(client).status_code == 201
    raw_token = client.cookies.get("ami_session")
    token_hash = sha256(raw_token.encode()).hexdigest()

    with factory.begin() as db:
        session = db.scalar(select(UserSession).where(UserSession.token_hash == token_hash))
        session.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)

    assert client.get("/api/v1/auth/me").status_code == 401


def test_session_listing_is_limited_to_current_user(auth_env):
    client, _ = auth_env
    assert signup(client).status_code == 201
    response = client.get("/api/v1/auth/sessions")
    assert response.status_code == 200
    assert len(response.json()["sessions"]) == 1
    assert response.json()["sessions"][0]["is_current"] is True
