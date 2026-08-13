import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("DATABASE_URL", "sqlite:///./test-workbench.db")
os.environ.setdefault("AI_PROVIDER", "mock")
os.environ.setdefault("JWT_SECRET_KEY", "test-only-jwt-secret-key-with-at-least-32-characters")

from app.core.security import hash_password
from app.db.base import Base
from app.db.models import User
from app.db.session import SessionLocal, engine
from app.main import app


def make_user(email: str, role: str, password: str = "local-demo-password") -> None:  # noqa: S107
    """Create a user with a specific role directly in the DB.

    Registration always creates a viewer (roles cannot be self-assigned), so
    tests that need a privileged role must provision it through a trusted path
    rather than through the public /auth/register endpoint.
    """
    with SessionLocal() as db:
        if not db.query(User).filter_by(email=email).first():
            db.add(User(email=email, hashed_password=hash_password(password), role=role))
            db.commit()


@pytest.fixture(autouse=True)
def reset_db() -> Generator[None, None, None]:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
