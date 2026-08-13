from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.rbac import has_permission
from app.core.security import decode_access_token
from app.db.models import User
from app.db.session import get_db

Db = Annotated[Session, Depends(get_db)]


def current_user(
    db: Db,
    request: Request,
    authorization: str | None = Header(default=None),
) -> User:
    session_cookie = request.cookies.get(get_settings().session_cookie_name)
    if session_cookie and request.method not in {"GET", "HEAD", "OPTIONS"}:
        origin = request.headers.get("origin")
        allowed = {item.strip() for item in get_settings().cors_origins.split(",")}
        if origin and origin not in allowed:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Origin not allowed")
    header_token = None
    if authorization:
        scheme, separator, value = authorization.partition(" ")
        if not separator or scheme.lower() != "bearer" or not value.strip():
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authorization header")
        header_token = value.strip()
    if header_token and session_cookie and header_token != session_cookie:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Ambiguous credentials")
    token = header_token or session_cookie
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer token required")
    try:
        payload = decode_access_token(token)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc
    user = db.get(User, payload.get("sub"))
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    if payload.get("role") != user.role:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Stale token")
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def require_permission(permission: str):
    def dependency(user: CurrentUser) -> User:
        if not has_permission(user.role, permission):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Missing permission: {permission}")
        return user

    return dependency
