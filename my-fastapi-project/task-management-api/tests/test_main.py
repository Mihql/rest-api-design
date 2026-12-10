from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_get_tasks():
    response = client.get("/api/v1/tasks")
    assert response.status_code == 200
    returned_tasks = response.json()["tasks"]
    assert len(returned_tasks) == 3
    assert [task["id"] for task in returned_tasks] == [101, 102, 103]


def test_get_task_by_id():
    response = client.get("/api/v1/tasks/101")
    assert response.status_code == 200
    assert response.json()["task"]["id"] == 101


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
