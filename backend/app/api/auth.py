from fastapi import APIRouter, HTTPException

from app.api.deps import CurrentUser, Db
from app.core.security import create_access_token, hash_password, verify_password
from app.db.models import User
from app.schemas.api import LoginRequest, TokenResponse, UserCreate, UserOut
from app.services.audit import audit

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserOut)
def register(payload: UserCreate, db: Db) -> User:
    if db.query(User).filter_by(email=payload.email).first():
        raise HTTPException(status_code=409, detail="Email already registered")
    # Self-service registration always creates the least-privileged role. A
    # client-supplied role is ignored so it cannot escalate to admin/reviewer;
    # elevating a user is an admin-only operation.
    user = User(email=payload.email, hashed_password=hash_password(payload.password), role="viewer")
    db.add(user)
    db.flush()
    audit(db, user.id, "auth.register", "user", user.id)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Db) -> TokenResponse:
    user = db.query(User).filter_by(email=payload.email).first()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    audit(db, user.id, "auth.login", "user", user.id)
    db.commit()
    return TokenResponse(access_token=create_access_token(user.id, user.role))


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser) -> User:
    return user
