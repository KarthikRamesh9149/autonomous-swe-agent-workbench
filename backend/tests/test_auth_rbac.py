from app.db.models import AuditLog
from app.db.session import SessionLocal
from tests.conftest import make_user


def register_and_login(client, email="engineer@example.com", role="engineer"):
    # Roles can't be self-assigned via /auth/register, so provision the user
    # with the requested role through the trusted helper, then log in.
    make_user(email, role)
    response = client.post("/auth/login", json={"email": email, "password": "local-demo-password"})
    assert response.status_code == 200
    return response.json()["access_token"]


def test_register_login_and_me(client):
    token = register_and_login(client)
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json()["email"] == "engineer@example.com"


def test_reject_invalid_password(client):
    client.post("/auth/register", json={"email": "u@example.com", "password": "right-password", "role": "viewer"})
    response = client.post("/auth/login", json={"email": "u@example.com", "password": "wrong-password"})
    assert response.status_code == 401


def test_token_required_for_protected_route(client):
    response = client.get("/repositories")
    assert response.status_code == 401


def test_viewer_cannot_run_agent(client):
    token = register_and_login(client, "viewer@example.com", "viewer")
    response = client.post("/tasks/t1/run-agent", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403


def test_admin_login_creates_audit_log(client):
    token = register_and_login(client, "admin@example.com", "admin")
    response = client.get("/admin/audit-logs", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    with SessionLocal() as db:
        assert db.query(AuditLog).count() >= 1
