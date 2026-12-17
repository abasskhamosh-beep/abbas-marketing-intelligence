"""Account creation and credential verification services."""
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db.models import Membership, Tenant, User
from app.identity.passwords import dummy_password_hash, hash_password, verify_password
from app.identity.schemas import LoginRequest, SignupRequest

def create_account(db: Session, payload: SignupRequest) -> tuple[User, Tenant]:
    email = str(payload.email).strip().casefold()
    if db.scalar(select(User).where(User.email == email)) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email address already exists.")
    user = User(email=email, password_hash=hash_password(payload.password))
    db.add(user)
    try:
        db.flush()
    except IntegrityError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email address already exists.") from exc
    tenant = Tenant(name=payload.tenant_name)
    db.add(tenant)
    db.flush()
    db.add(Membership(tenant_id=tenant.id, user_id=user.id, role="owner"))
    db.flush()
    return user, tenant

def authenticate_user(db: Session, payload: LoginRequest) -> User:
    email = str(payload.email).strip().casefold()
    user = db.scalar(select(User).where(User.email == email))
    password_valid = verify_password(payload.password, user.password_hash) if user is not None else verify_password(payload.password, dummy_password_hash())
    if user is None or not user.is_active or not password_valid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password.")
    return user
