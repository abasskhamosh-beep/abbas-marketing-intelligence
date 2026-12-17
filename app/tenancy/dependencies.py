"""Tenant membership resolution and role authorization."""
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Membership
from app.db.session import get_session
from app.identity.dependencies import AuthContext, get_current_auth


def get_membership_for_tenant(
    tenant_id: UUID,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_session),
) -> Membership:
    membership = db.scalar(
        select(Membership).where(
            Membership.tenant_id == tenant_id, Membership.user_id == auth.user.id
        )
    )
    if membership is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found.")
    return membership


def get_current_membership(
    request: Request,
    auth: AuthContext = Depends(get_current_auth),
    db: Session = Depends(get_session),
) -> Membership:
    raw_tenant_id = request.headers.get("X-Tenant-ID")
    if raw_tenant_id:
        try:
            tenant_id = UUID(raw_tenant_id)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="X-Tenant-ID must be a valid UUID.",
            ) from exc
        membership = db.scalar(
            select(Membership).where(
                Membership.tenant_id == tenant_id, Membership.user_id == auth.user.id
            )
        )
        if membership is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found.")
        return membership

    memberships = list(
        db.scalars(select(Membership).where(Membership.user_id == auth.user.id)).all()
    )
    if not memberships:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="No tenant membership was found."
        )
    if len(memberships) > 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="X-Tenant-ID is required when the account belongs to multiple tenants.",
        )
    return memberships[0]


def require_roles(*allowed_roles: str):
    def dependency(
        membership: Membership = Depends(get_membership_for_tenant),
    ) -> Membership:
        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your tenant role does not allow this operation.",
            )
        return membership

    return dependency


def require_current_roles(*allowed_roles: str):
    def dependency(
        membership: Membership = Depends(get_current_membership),
    ) -> Membership:
        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Your tenant role does not allow this operation.",
            )
        return membership

    return dependency
