from pathlib import Path


WEB_ROOT = Path(__file__).resolve().parents[1] / "web"


def test_api_serves_dashboard_and_assets_from_same_origin(auth_env):
    client, _ = auth_env

    page = client.get("/")
    script = client.get("/app.js")
    stylesheet = client.get("/styles.css")

    assert page.status_code == 200
    assert 'id="login-form"' in page.text
    assert script.status_code == 200
    assert "/api/v1/auth/login" in script.text
    assert stylesheet.status_code == 200


def test_dashboard_uses_authenticated_workspace_and_live_projects():
    page = (WEB_ROOT / "index.html").read_text(encoding="utf-8")
    script = (WEB_ROOT / "app.js").read_text(encoding="utf-8")

    assert 'id="login-form"' in page
    assert 'id="app-shell" hidden' in page
    assert "/api/v1/auth/csrf" in script
    assert "/api/v1/auth/me" in script
    assert "/api/v1/tenants" in script
    assert "/api/v1/projects" in script
    assert "X-CSRF-Token" in script
    assert "credentials: \"same-origin\"" in script
    assert "Abbas WordPress" not in page
    assert "Language Academy" not in page


def test_dashboard_project_rows_are_rendered_as_text_not_html():
    script = (WEB_ROOT / "app.js").read_text(encoding="utf-8")

    assert "createElement(\"tr\")" in script
    assert "textContent" in script
    assert "innerHTML" not in script
