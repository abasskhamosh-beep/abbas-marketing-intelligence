"""Validated request and response schemas for tenant projects."""
from datetime import datetime
from uuid import UUID
from urllib.parse import urlparse
import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _clean_name(value: str) -> str:
    value = value.strip()
    if len(value) < 2:
        raise ValueError("Project name must contain at least 2 characters.")
    return value


def _clean_url(value: str) -> str:
    value = value.strip()
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or re.search(r"\s", value):
        raise ValueError("Enter a complete website URL starting with http:// or https://.")
    return value.rstrip("/")


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    website_url: str = Field(min_length=8, max_length=2048)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return _clean_name(value)

    @field_validator("website_url")
    @classmethod
    def validate_website_url(cls, value: str) -> str:
        return _clean_url(value)


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    website_url: str | None = Field(default=None, min_length=8, max_length=2048)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        return _clean_name(value) if value is not None else value

    @field_validator("website_url")
    @classmethod
    def validate_website_url(cls, value: str | None) -> str | None:
        return _clean_url(value) if value is not None else value


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    created_by: UUID
    name: str
    website_url: str
    created_at: datetime
    updated_at: datetime
