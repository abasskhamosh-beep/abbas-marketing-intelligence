"""Validated metadata registry for planned marketing workflows.

This module only describes workflows. It does not execute imported instructions,
call providers, crawl websites, or perform external actions.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.skills_catalog import load_catalog

REGISTRY_PATH = Path(__file__).resolve().parents[2] / "data" / "workflow-registry.json"


class WorkflowManifest(BaseModel):
    """Public, typed description of one workflow candidate."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    name: str = Field(min_length=2, max_length=80)
    category: str = Field(min_length=2, max_length=40)
    description: str = Field(min_length=10, max_length=500)
    source_skills: list[str] = Field(min_length=1)
    status: Literal["planned", "available"]
    execution_mode: Literal["none", "native", "tool_backed"]
    executable: bool
    permission_scopes: list[str]
    approval_required: bool
    evidence_requirements: list[str] = Field(min_length=1)
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]

    @model_validator(mode="after")
    def validate_execution_policy(self) -> "WorkflowManifest":
        if self.status == "planned" and self.executable:
            raise ValueError("planned workflows cannot be executable")
        if self.execution_mode == "none" and self.executable:
            raise ValueError("execution_mode must be native or tool_backed when executable")
        if self.executable and self.status != "available":
            raise ValueError("executable workflows must be available")
        if not self.executable and self.permission_scopes:
            raise ValueError("inactive workflows cannot declare permission scopes")
        if len(self.source_skills) != len(set(self.source_skills)):
            raise ValueError("source_skills must be unique")
        return self


class WorkflowRegistry(BaseModel):
    """Versioned registry document with cross-record integrity checks."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: int = Field(ge=1)
    source: str = Field(min_length=10, max_length=300)
    workflows: list[WorkflowManifest] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_registry_integrity(self) -> "WorkflowRegistry":
        slugs = [item.slug for item in self.workflows]
        if len(slugs) != len(set(slugs)):
            raise ValueError("workflow slugs must be unique")

        known_skills = {item["slug"] for item in load_catalog()["skills"]}
        unknown = sorted(
            {slug for item in self.workflows for slug in item.source_skills}
            - known_skills
        )
        if unknown:
            raise ValueError(f"unknown source skill references: {', '.join(unknown)}")
        return self


@lru_cache(maxsize=1)
def _load_registry() -> WorkflowRegistry:
    with REGISTRY_PATH.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return WorkflowRegistry.model_validate(payload)


def load_registry() -> WorkflowRegistry:
    """Return an isolated copy so callers cannot mutate cached registry state."""
    return _load_registry().model_copy(deep=True)


def list_workflows(
    category: str | None = None,
    query: str | None = None,
) -> list[WorkflowManifest]:
    """Return isolated manifest copies, optionally filtered by category and text."""
    items = _load_registry().workflows
    if category:
        category_key = category.strip().casefold()
        items = [item for item in items if item.category.casefold() == category_key]
    if query:
        needle = query.strip().casefold()
        items = [
            item
            for item in items
            if needle in item.slug.casefold()
            or needle in item.name.casefold()
            or needle in item.category.casefold()
            or needle in item.description.casefold()
        ]
    return [item.model_copy(deep=True) for item in items]


def get_workflow(slug: str) -> WorkflowManifest | None:
    """Return one isolated manifest copy, or None when the slug is unknown."""
    item = next((item for item in _load_registry().workflows if item.slug == slug), None)
    return item.model_copy(deep=True) if item else None
