from fastapi.testclient import TestClient

from app.main import TODOS, app

client = TestClient(app)


def setup_function():
    TODOS.clear()
    TODOS.update({
        1: {"id": 1, "title": "Write tests", "completed": False},
        2: {"id": 2, "title": "Review patch", "completed": False},
        3: {"id": 3, "title": "Run security scan", "completed": False},
    })


def test_update_title():
    response = client.put("/todos/1", json={"title": "Write focused tests"})
    assert response.status_code == 200
    assert response.json()["title"] == "Write focused tests"


def test_pagination_limit_expected_behavior():
    response = client.get("/todos?limit=2")
    assert response.status_code == 200
    assert len(response.json()) == 2
