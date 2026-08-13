from pathlib import Path

from app.core.security import create_access_token
from app.db.models import User
from app.db.session import SessionLocal
from tests.conftest import make_user


def auth_headers(client, role: str = "engineer") -> dict[str, str]:
    email = f"{role}@example.com"
    make_user(email, role)
    with SessionLocal() as db:
        user = db.query(User).filter_by(email=email).one()
        token = create_access_token(user.id, user.role)
    return {"Authorization": f"Bearer {token}"}


def import_repo(client, headers: dict[str, str], path: Path) -> str:
    response = client.post(
        "/repositories/import-local",
        headers=headers,
        json={"path": str(path), "name": path.name},
    )
    assert response.status_code == 200
    return response.json()["id"]


def test_import_repo_create_task_and_read_views(client):
    headers = auth_headers(client, "engineer")
    repo_path = Path(__file__).resolve().parents[2] / "demo-repos" / "nextjs-checkout-buggy"
    repo_id = import_repo(client, headers, repo_path)
    task_response = client.post(
        "/tasks",
        headers=headers,
        json={
            "repo_id": repo_id,
            "title": "Checkout total is wrong when discount and tax are both applied.",
            "description": "Discount before tax.",
            "priority": "high",
        },
    )
    assert task_response.status_code == 200
    task_id = task_response.json()["id"]
    assert client.get(f"/repositories/{repo_id}/tree", headers=headers).status_code == 200
    assert client.get(f"/tasks/{task_id}/events", headers=headers).json()["events"]


def test_reviewer_can_approve_and_engineer_cannot_view_audit(client):
    engineer = auth_headers(client, "engineer")
    reviewer = auth_headers(client, "reviewer")
    repo_path = Path(__file__).resolve().parents[2] / "demo-repos" / "fastapi-todo-buggy"
    repo_id = import_repo(client, engineer, repo_path)
    task_id = client.post(
        "/tasks",
        headers=engineer,
        json={
            "repo_id": repo_id,
            "title": "PUT todo does not persist completed=true.",
            "description": "Persist completed.",
        },
    ).json()["id"]
    approval = client.post(
        f"/tasks/{task_id}/approve",
        headers=reviewer,
        json={"reviewer_notes": "Looks targeted."},
    )
    assert approval.status_code == 200
    assert approval.json()["status"] == "approved"
    assert client.get("/admin/audit-logs", headers=engineer).status_code == 403
