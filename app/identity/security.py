"""Opaque server-side sessions and cookie helpers."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from secrets import token_urlsafe

from fastapi import Response
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.models import User, UserSession

SESSION_COOKIE_NAME = "ami_session"
CSRF_COOKIE_NAME = "ami_csrf"
# Root path is required so the authenticated, deprecated /api/projects aliases
# receive the same session cookie as the versioned /api/v1 endpoints.
COOKIE_PATH = "/"
SESSION_TTL = timedelta(days=14)
PRE_AUTH_CSRF_TTL_SECONDS = 600


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def hash_token(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


def _secure_cookie() -> bool:
    return get_settings().app_env == "production"


def set_pre_auth_csrf(response: Response) -> str:
    token = token_urlsafe(32)
    response.set_cookie(
        key=CSRF_COOKIE_NAME,
        value=token,
        max_age=PRE_AUTH_CSRF_TTL_SECONDS,
        httponly=False,
        secure=_secure_cookie(),
        samesite="lax",
        path=COOKIE_PATH,
    )
    return token


def issue_session(db: Session, user: User, response: Response) -> str:
    raw_session_token = token_urlsafe(32)
    csrf_token = token_urlsafe(32)
    db.add(
        UserSession(
            user_id=user.id,
            token_hash=hash_token(raw_session_token),
            csrf_hash=hash_token(csrf_token),
            expires_at=utcnow() + SESSION_TTL,
        )
    )
    db.flush()
    cookie_options = {
        "max_age": int(SESSION_TTL.total_seconds()),
        "secure": _secure_cookie(),
        "samesite": "lax",
        "path": COOKIE_PATH,
    }
    response.set_cookie(
        key=SESSION_COOKIE_NAME, value=raw_session_token, httponly=True, **cookie_options
    )
    response.set_cookie(
        key=CSRF_COOKIE_NAME, value=csrf_token, httponly=False, **cookie_options
    )
    return csrf_token


def clear_session_cookies(response: Response) -> None:
    response.delete_cookie(
        SESSION_COOKIE_NAME,
        path=COOKIE_PATH,
        secure=_secure_cookie(),
        httponly=True,
        samesite="lax",
    )
    response.delete_cookie(
        CSRF_COOKIE_NAME,
        path=COOKIE_PATH,
        secure=_secure_cookie(),
        httponly=False,
        samesite="lax",
    )
