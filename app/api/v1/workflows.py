"""Read-only discovery endpoints for the planned workflow registry."""
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, ConfigDict

from app.workflows.registry import WorkflowManifest, get_workflow, list_workflows

router = APIRouter(prefix="/api/v1/workflows", tags=["workflows"])


class WorkflowListResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total: int
    executable_total: int
    workflows: list[WorkflowManifest]


@router.get("", response_model=WorkflowListResponse)
def list_workflow_manifests(
    category: str | None = Query(default=None, min_length=2, max_length=40),
    q: str | None = Query(default=None, min_length=1, max_length=80),
) -> WorkflowListResponse:
    workflows = list_workflows(category=category, query=q)
    return WorkflowListResponse(
        total=len(workflows),
        executable_total=sum(item.executable for item in workflows),
        workflows=workflows,
    )


@router.get("/{slug}", response_model=WorkflowManifest)
def read_workflow_manifest(slug: str) -> WorkflowManifest:
    workflow = get_workflow(slug)
    if workflow is None:
        raise HTTPException(status_code=404, detail="Workflow not found.")
    return workflow
