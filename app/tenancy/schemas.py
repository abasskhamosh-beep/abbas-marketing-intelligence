"""Tenant request schemas."""
from pydantic import BaseModel, Field, field_validator

class TenantCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Tenant name must contain at least 2 characters.")
        return cleaned
