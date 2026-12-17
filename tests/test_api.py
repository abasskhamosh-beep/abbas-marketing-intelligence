from app.skills_catalog import load_catalog, list_skills


def test_health_endpoint(auth_env):
    client, _ = auth_env
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_catalog_contains_53_skills():
    catalog = load_catalog()
    assert catalog["source"]["skills_count"] == 53
    assert len(catalog["skills"]) == 53


def test_skills_api_filters_by_category(auth_env):
    client, _ = auth_env
    response = client.get("/api/skills", params={"category": "seo"})
    assert response.status_code == 200
    assert response.json()["total"] > 0
    assert all(item["category"] == "seo" for item in response.json()["skills"])


def test_skill_detail_and_not_found(auth_env):
    client, _ = auth_env
    assert client.get("/api/skills/seo-audit").status_code == 200
    assert client.get("/api/skills/not-a-real-skill").status_code == 404


def test_skill_search():
    matches = list_skills(query="analytics")
    assert any(item["slug"] == "analytics" for item in matches)


def test_openapi_documents_versioned_projects_and_read_only_catalog(auth_env):
    client, _ = auth_env
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = response.json()["paths"]

    assert set(paths["/api/v1/projects"]) == {"get", "post"}
    assert set(paths["/api/v1/projects/{project_id}"]) == {"get", "patch", "delete"}
    assert "/api/projects" not in paths
    assert set(paths["/api/skills"]) == {"get"}
    assert set(paths["/api/skills/categories"]) == {"get"}
    assert set(paths["/api/skills/{slug}"]) == {"get"}
