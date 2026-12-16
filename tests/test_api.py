import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.skills_catalog import load_catalog, list_skills


@pytest.fixture
def client(tmp_path, monkeypatch):
    from app import main

    monkeypatch.setattr(main, "DB_PATH", tmp_path / "test.sqlite3")
    main.initialize_database()
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_list_project(client):
    created = client.post(
        "/api/projects",
        json={"name": "Demo project", "website_url": "https://example.com"},
    )
    assert created.status_code == 201
    assert created.json()["website_url"] == "https://example.com"

    listed = client.get("/api/projects")
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_duplicate_project_returns_conflict(client):
    payload = {"name": "Demo project", "website_url": "https://example.com"}
    assert client.post("/api/projects", json=payload).status_code == 201
    assert client.post("/api/projects", json=payload).status_code == 409


def test_reject_invalid_website_url(client):
    response = client.post(
        "/api/projects",
        json={"name": "Demo project", "website_url": "not-a-url"},
    )
    assert response.status_code == 422


def test_catalog_contains_53_skills():
    catalog = load_catalog()
    assert catalog["source"]["skills_count"] == 53
    assert len(catalog["skills"]) == 53


def test_skills_api_filters_by_category(client):
    response = client.get("/api/skills", params={"category": "seo"})
    assert response.status_code == 200
    assert response.json()["total"] > 0
    assert all(item["category"] == "seo" for item in response.json()["skills"])


def test_skill_detail_and_not_found(client):
    assert client.get("/api/skills/seo-audit").status_code == 200
    assert client.get("/api/skills/not-a-real-skill").status_code == 404


def test_skill_search():
    matches = list_skills(query="analytics")
    assert any(item["slug"] == "analytics" for item in matches)
