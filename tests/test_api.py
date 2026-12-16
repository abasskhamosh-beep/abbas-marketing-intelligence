from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_list_project(tmp_path, monkeypatch):
    from app import main

    monkeypatch.setattr(main, "DB_PATH", tmp_path / "test.sqlite3")
    main.initialize_database()

    created = client.post(
        "/api/projects",
        json={"name": "Demo project", "website_url": "https://example.com"},
    )
    assert created.status_code == 201
    assert created.json()["website_url"] == "https://example.com"

    listed = client.get("/api/projects")
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_reject_invalid_website_url():
    response = client.post(
        "/api/projects",
        json={"name": "Demo project", "website_url": "not-a-url"},
    )
    assert response.status_code == 422
