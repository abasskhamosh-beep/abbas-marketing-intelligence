from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parents[2] / "web"


def test_project_dialog_has_native_accessible_create_and_edit_form() -> None:
    page = (WEB_ROOT / "index.html").read_text(encoding="utf-8")
    script = (WEB_ROOT / "app.js").read_text(encoding="utf-8")

    assert '<dialog id="project-dialog"' in page
    assert 'id="project-form"' in page
    assert 'id="project-name"' in page
    assert 'id="project-website"' in page
    assert 'for="project-name"' in page
    assert 'for="project-website"' in page
    assert 'type="url"' in page
    assert 'id="project-cancel"' in page
    assert "showModal()" in script
    assert "close()" in script


def test_dashboard_supports_project_create_update_and_delete_api_calls() -> None:
    script = (WEB_ROOT / "app.js").read_text(encoding="utf-8")

    assert 'projectId ? "PATCH" : "POST"' in script
    assert 'method: "DELETE"' in script
    assert '"/api/v1/projects"' in script
    assert "project.id" in script
    assert "textContent" in script
    assert "innerHTML" not in script


def test_project_form_exposes_validation_and_live_error_feedback() -> None:
    page = (WEB_ROOT / "index.html").read_text(encoding="utf-8")
    script = (WEB_ROOT / "app.js").read_text(encoding="utf-8")

    assert 'name="name"' in page
    assert 'name="website_url"' in page
    assert "required" in page
    assert "maxlength=" in page
    assert 'role="alert"' in page
    assert "project-form-error" in page
    assert "reportValidity()" in script



def test_project_actions_follow_workspace_membership_roles() -> None:
    script = (WEB_ROOT / "app.js").read_text(encoding="utf-8")

    assert '["owner", "admin", "member"].includes(currentTenantRole)' in script
    assert '["owner", "admin"].includes(currentTenantRole)' in script
    assert 'currentTenantRole = event.target.selectedOptions[0]?.dataset.role' in script
    assert 'newProject.hidden = !canEdit' in script
