"""Read schemas for persisted SEO audit history."""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.crawler.seo_analyzer import SEOFinding


class SEOAuditRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    project_id: UUID
    created_by: UUID
    source_url: str
    title: str | None
    meta_description: str | None
    canonical_url: str | None
    h1_count: int
    word_count: int
    findings: list[SEOFinding]
    created_at: datetime
