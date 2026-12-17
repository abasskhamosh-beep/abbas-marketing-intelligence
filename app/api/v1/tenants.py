"""Tenant listing, creation and membership authorization endpoints."""
from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.models import Membership, Tenant, User
from app.db.session import get_session
from app.identity.dependencies import AuthContext, get_current_auth, require_csrf
from app.tenancy.dependencies import get_current_membership, require_roles
from app.tenancy.schemas import TenantCreate

router = APIRouter(prefix="/api/v1/tenants", tags=["tenants"])

@router.get("")
def list_tenants(db: Session = Depends(get_session), auth: AuthContext = Depends(get_current_auth)) -> dict:
    rows = db.execute(select(Tenant, Membership.role).join(Membership, Membership.tenant_id == Tenant.id).where(Membership.user_id == auth.user.id).order_by(Tenant.name)).all()
    return {"tenants": [{"id": str(tenant.id), "name": tenant.name, "role": role} for tenant, role in rows]}

@router.post("", status_code=status.HTTP_201_CREATED)
def create_tenant(payload: TenantCreate, db: Session = Depends(get_session), auth: AuthContext = Depends(require_csrf)) -> dict:
    tenant = Tenant(name=payload.name)
    db.add(tenant)
    db.flush()
    db.add(Membership(tenant_id=tenant.id, user_id=auth.user.id, role="owner"))
    db.flush()
    return {"id": str(tenant.id), "name": tenant.name, "role": "owner"}

@router.get("/current")
def current_tenant(membership: Membership = Depends(get_current_membership), db: Session = Depends(get_session)) -> dict:
    tenant = db.get(Tenant, membership.tenant_id)
    return {"tenant_id": str(membership.tenant_id), "name": tenant.name if tenant else None, "role": membership.role}

@router.get("/{tenant_id}/members")
def list_tenant_members(tenant_id: UUID, db: Session = Depends(get_session), _: Membership = Depends(require_roles("owner", "admin"))) -> dict:
    rows = db.execute(select(User.email, Membership.role).join(User, User.id == Membership.user_id).where(Membership.tenant_id == tenant_id).order_by(User.email)).all()
    return {"members": [{"email": email, "role": role} for email, role in rows]}
