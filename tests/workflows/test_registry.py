import pytest
from pydantic import ValidationError


def test_registry_contains_seven_planned_non_executable_workflows():
    from app.workflows.registry import load_registry

    registry = load_registry()
    expected = {
        "seo-audit",
        "ai-seo",
        "schema",
        "competitor-profiling",
        "content-strategy",
        "analytics",
        "cro",
    }
    assert {item.slug for item in registry.workflows} == expected
    assert len(registry.workflows) == 7
    for item in registry.workflows:
        assert item.status == "planned"
        assert item.execution_mode == "none"
        assert item.executable is False
        assert item.permission_scopes == []
        assert item.input_schema["type"] == "object"
        assert item.output_schema["type"] == "object"


def test_registry_source_skills_resolve_to_catalog():
    from app.skills_catalog import load_catalog
    from app.workflows.registry import load_registry

    known = {item["slug"] for item in load_catalog()["skills"]}
    registry = load_registry()
    assert all(set(item.source_skills) <= known for item in registry.workflows)


def test_registry_rejects_duplicate_workflow_slugs():
    from app.workflows.registry import WorkflowRegistry

    with pytest.raises(ValidationError, match="unique"):
        WorkflowRegistry.model_validate(
            {
                "schema_version": 1,
                "source": "https://example.test/registry",
                "workflows": [
                    {
                        "slug": "seo-audit",
                        "name": "SEO audit",
                        "category": "seo",
                        "description": "Read-only audit candidate.",
                        "source_skills": ["seo-audit"],
                        "status": "planned",
                        "execution_mode": "none",
                        "executable": False,
                        "permission_scopes": [],
                        "approval_required": True,
                        "evidence_requirements": ["source URL", "observation timestamp"],
                        "input_schema": {"type": "object"},
                        "output_schema": {"type": "object"},
                    },
                    {
                        "slug": "seo-audit",
                        "name": "SEO audit duplicate",
                        "category": "seo",
                        "description": "Duplicate.",
                        "source_skills": ["seo-audit"],
                        "status": "planned",
                        "execution_mode": "none",
                        "executable": False,
                        "permission_scopes": [],
                        "approval_required": True,
                        "evidence_requirements": ["source URL", "observation timestamp"],
                        "input_schema": {"type": "object"},
                        "output_schema": {"type": "object"},
                    },
                ],
            }
        )


def test_manifest_rejects_executable_planned_workflow():
    from app.workflows.registry import WorkflowManifest

    with pytest.raises(ValidationError, match="planned"):
        WorkflowManifest.model_validate(
            {
                "slug": "seo-audit",
                "name": "SEO audit",
                "category": "seo",
                "description": "Read-only audit candidate.",
                "source_skills": ["seo-audit"],
                "status": "planned",
                "execution_mode": "native",
                "executable": True,
                "permission_scopes": ["website.read"],
                "approval_required": True,
                "evidence_requirements": ["source URL"],
                "input_schema": {"type": "object"},
                "output_schema": {"type": "object"},
            }
        )


def test_manifest_rejects_executable_without_execution_mode():
    from app.workflows.registry import WorkflowManifest

    with pytest.raises(ValidationError, match="execution_mode"):
        WorkflowManifest.model_validate(
            {
                "slug": "seo-audit",
                "name": "SEO audit",
                "category": "seo",
                "description": "Read-only audit candidate.",
                "source_skills": ["seo-audit"],
                "status": "available",
                "execution_mode": "none",
                "executable": True,
                "permission_scopes": [],
                "approval_required": True,
                "evidence_requirements": ["source URL"],
                "input_schema": {"type": "object"},
                "output_schema": {"type": "object"},
            }
        )


def test_manifest_rejects_permissions_for_inactive_workflow():
    from app.workflows.registry import WorkflowManifest

    with pytest.raises(ValidationError, match="inactive"):
        WorkflowManifest.model_validate(
            {
                "slug": "seo-audit",
                "name": "SEO audit",
                "category": "seo",
                "description": "Read-only audit candidate.",
                "source_skills": ["seo-audit"],
                "status": "planned",
                "execution_mode": "none",
                "executable": False,
                "permission_scopes": ["website.read"],
                "approval_required": True,
                "evidence_requirements": ["source URL"],
                "input_schema": {"type": "object"},
                "output_schema": {"type": "object"},
            }
        )
