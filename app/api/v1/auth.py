"""Account, login, logout and session-management endpoints."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.models import UserSession
from app.db.session import get_session
from app.identity.dependencies import AuthContext, get_current_auth, require_csrf, require_pre_auth_csrf
from app.identity.schemas import LoginRequest, SignupRequest
from app.identity.security import clear_session_cookies, issue_session, set_pre_auth_csrf, utcnow
from app.identity.service import authenticate_user, create_account

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

@router.get("/csrf")
def csrf_token(response: Response) -> dict[str, str]:
    return {"csrf_token": set_pre_auth_csrf(response)}

@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, response: Response, db: Session = Depends(get_session), _: None = Depends(require_pre_auth_csrf)) -> dict:
    user, tenant = create_account(db, payload)
    csrf = issue_session(db, user, response)
    return {"user": {"id": str(user.id), "email": user.email}, "tenant": {"id": str(tenant.id), "name": tenant.name}, "csrf_token": csrf}

@router.post("/login")
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_session), _: None = Depends(require_pre_auth_csrf)) -> dict:
    user = authenticate_user(db, payload)
    csrf = issue_session(db, user, response)
    return {"user": {"id": str(user.id), "email": user.email}, "csrf_token": csrf}

@router.get("/me")
def current_user(auth: AuthContext = Depends(get_current_auth)) -> dict:
    return {"user": {"id": str(auth.user.id), "email": auth.user.email}}

@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response, auth: AuthContext = Depends(require_csrf)) -> Response:
    auth.session.revoked_at = utcnow()
    clear_session_cookies(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response

@router.get("/sessions")
def list_sessions(db: Session = Depends(get_session), auth: AuthContext = Depends(get_current_auth)) -> dict:
    sessions = db.scalars(select(UserSession).where(UserSession.user_id == auth.user.id).order_by(UserSession.created_at.desc())).all()
    return {"sessions": [{"id": str(item.id), "created_at": item.created_at, "expires_at": item.expires_at, "revoked_at": item.revoked_at, "is_current": item.id == auth.session.id} for item in sessions]}

@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_session(session_id: UUID, response: Response, db: Session = Depends(get_session), auth: AuthContext = Depends(require_csrf)) -> Response:
    target = db.scalar(select(UserSession).where(UserSession.id == session_id, UserSession.user_id == auth.user.id))
    if target is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    target.revoked_at = utcnow()
    if target.id == auth.session.id:
        clear_session_cookies(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response
