"""Authentication and CSRF dependencies for cookie-backed sessions."""
from dataclasses import dataclass
from datetime import timezone
from secrets import compare_digest
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.models import User, UserSession
from app.db.session import get_session
from app.identity.security import CSRF_COOKIE_NAME, SESSION_COOKIE_NAME, hash_token, utcnow

@dataclass(frozen=True)
class AuthContext:
    user: User
    session: UserSession

def get_current_auth(request: Request, db: Session = Depends(get_session)) -> AuthContext:
    raw_token = request.cookies.get(SESSION_COOKIE_NAME)
    if not raw_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required.")
    session = db.scalar(select(UserSession).where(UserSession.token_hash == hash_token(raw_token)))
    if session is None or session.revoked_at is not None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session is invalid or has been revoked.")
    expires_at = session.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= utcnow():
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session has expired.")
    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account is unavailable.")
    return AuthContext(user=user, session=session)

def require_pre_auth_csrf(request: Request) -> None:
    cookie_token = request.cookies.get(CSRF_COOKIE_NAME)
    header_token = request.headers.get("X-CSRF-Token")
    if not cookie_token or not header_token or not compare_digest(cookie_token, header_token):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="A valid CSRF token is required.")

def require_csrf(request: Request, auth: AuthContext = Depends(get_current_auth)) -> AuthContext:
    cookie_token = request.cookies.get(CSRF_COOKIE_NAME)
    header_token = request.headers.get("X-CSRF-Token")
    if (not cookie_token or not header_token or not compare_digest(cookie_token, header_token)
            or not compare_digest(hash_token(cookie_token), auth.session.csrf_hash)):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="A valid CSRF token is required.")
    return auth
