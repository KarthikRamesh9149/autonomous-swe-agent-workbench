from pathlib import Path

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.base import Base
from app.db.models import Repository, User
from app.db.session import SessionLocal, engine
from app.services.repo_scanner import scan_repository

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
USERS = [
    ("admin@example.com", "admin"),
    ("engineer@example.com", "engineer"),
    ("reviewer@example.com", "reviewer"),
    ("viewer@example.com", "viewer"),
]


def seed_users(db: Session) -> None:
    settings = get_settings()
    if not settings.enable_demo_seed:
        return
    for email, role in USERS:
        if not db.query(User).filter_by(email=email).first():
            db.add(User(email=email, role=role, hashed_password=pwd_context.hash(settings.demo_seed_password)))


def seed_repositories(db: Session) -> None:
    settings = get_settings()
    for path in sorted(settings.demo_repos_dir.glob("*")):
        if not path.is_dir() or db.query(Repository).filter_by(name=path.name).first():
            continue
        summary = scan_repository(path)
        db.add(
            Repository(
                name=path.name,
                path=str(path.resolve()),
                language=summary["language"],
                framework=summary["framework"],
                test_command=summary["test_command"],
                build_command=summary["build_command"],
                lint_command=summary["lint_command"],
                security_commands=summary["security_commands"],
            )
        )


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_users(db)
        if Path(get_settings().demo_repos_dir).exists():
            seed_repositories(db)
        db.commit()


if __name__ == "__main__":
    seed()
