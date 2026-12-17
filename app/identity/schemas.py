"""Request schemas for account registration and login."""
from pydantic import BaseModel, EmailStr, Field, field_validator

class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    tenant_name: str = Field(min_length=2, max_length=120)
    @field_validator("tenant_name")
    @classmethod
    def clean_tenant_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Workspace name must contain at least 2 characters.")
        return cleaned

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)
