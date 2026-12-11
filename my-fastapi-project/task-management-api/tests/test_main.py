import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.schemas.task import TaskUpdate

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_valid_create_task():
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Learn FastAPI",
            "description": "Testing task creation",
            "completed": False,
        },
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 201


def test_create_task_missing_title():
    response = client.post(
        "/api/v1/tasks",
        json={"description": "Testing task creation", "completed": False},
    )
    assert response.status_code == 422


def test_create_task_title_too_short():
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "AI",
            "description": "Testing task creation",
            "completed": False,
        },
    )
    assert response.status_code == 422


def test_create_task_title_too_long():
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "description": "Testing task creation",
            "completed": False,
        },
    )
    assert response.status_code == 422


def test_create_task_rejects_integer_title():
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": 101,
            "description": "Testing task creation",
            "completed": False,
        },
    )
    assert response.status_code == 422


def test_create_task_description_too_long():
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Python API",
            "description": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "completed": False,
        },
    )
    assert response.status_code == 422


def test_create_task_rejects_unexpected_fields():
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "Python AI",
            "description": "Testing task creation",
            "is_admin": True,
        },
    )
    assert response.status_code == 422


def test_task_update_rejects_unexpected_fields():
    with pytest.raises(ValidationError):
        TaskUpdate(is_admim=True, title="Python API")


def test_get_tasks():
    response = client.get("/api/v1/tasks")
    assert response.status_code == 200
    returned_tasks = response.json()["tasks"]
    assert len(returned_tasks) == 3
    assert [task["id"] for task in returned_tasks] == [101, 102, 103]


def test_get_task_by_id():
    response = client.get("/api/v1/tasks/101")
    assert response.status_code == 200
    assert response.json()["id"] == 101


def test_get_missing_task():
    response = client.get("/api/v1/tasks/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Task not found"}


def test_dependency_injection():
    response = client.get("/api/v1/dependency-test")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Dependency injected successfully",
        "task_count": 3,
    }
