
import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):

    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.db")
    })

    with app.test_client() as client:
        yield client


def test_homepage(client):

    response = client.get("/")

    assert response.status_code == 200
    assert b"Welcome to DevTask" in response.data


def test_health_endpoint(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"
    assert response.get_json()["database"] == "connected"


def test_empty_task_list(client):

    response = client.get("/api/tasks")

    assert response.status_code == 200
    assert response.get_json() == []


def test_create_task(client):

    response = client.post(
        "/api/tasks",
        json={
            "title": "Test task",
            "description": "Automated test",
            "priority": "High",
            "status": "Pending"
        }
    )

    assert response.status_code == 201

    task = response.get_json()

    assert task["title"] == "Test task"
    assert task["priority"] == "High"
    assert task["status"] == "Pending"


def test_retrieve_created_task(client):

    client.post(
        "/api/tasks",
        json={"title": "Database test"}
    )

    response = client.get("/api/tasks")

    tasks = response.get_json()

    assert response.status_code == 200
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Database test"


def test_missing_title(client):

    response = client.post(
        "/api/tasks",
        json={"priority": "High"}
    )

    assert response.status_code == 400


def test_invalid_priority(client):

    response = client.post(
        "/api/tasks",
        json={
            "title": "Invalid task",
            "priority": "Urgent"
        }
    )

    assert response.status_code == 400


def test_invalid_status(client):

    response = client.post(
        "/api/tasks",
        json={
            "title": "Invalid status task",
            "status": "Unknown"
        }
    )

    assert response.status_code == 400


def test_invalid_deadline(client):

    response = client.post(
        "/api/tasks",
        json={
            "title": "Invalid deadline task",
            "deadline": "31-12-2027"
        }
    )

    assert response.status_code == 400


def test_dashboard_interface(client):

    response = client.get("/")

    assert response.status_code == 200

    assert b'id="totalTasks"' in response.data

    assert b'id="taskList"' in response.data

    assert b'id="newTaskButton"' in response.data


def test_frontend_stylesheet(client):

    response = client.get("/static/css/style.css")

    assert response.status_code == 200

    assert response.mimetype == "text/css"


def test_frontend_javascript(client):

    response = client.get("/static/js/app.js")

    assert response.status_code == 200

    assert b"refreshDashboard" in response.data


def test_task_form_interface(client):

    response = client.get("/")

    assert response.status_code == 200

    assert b'id="taskForm"' in response.data

    assert b'id="taskTitle"' in response.data

    assert b'id="taskPriority"' in response.data

    assert b'id="taskDeadline"' in response.data


# ========================================
# Helper function for CRUD testing
# ========================================

def create_sample_task(client):

    response = client.post(
        "/api/tasks",
        json={
            "title": "Sample Test Task",
            "description": "Task for automated testing",
            "priority": "Medium",
            "status": "Pending",
            "deadline": "2027-01-15"
        }
    )

    assert response.status_code == 201

    return response.get_json()


# ========================================
# Individual task retrieval tests
# ========================================

def test_get_individual_task(client):

    task = create_sample_task(client)

    response = client.get(
        f"/api/tasks/{task['id']}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["id"] == task["id"]
    assert data["title"] == "Sample Test Task"


def test_get_nonexistent_task(client):

    response = client.get("/api/tasks/999999")

    assert response.status_code == 404


# ========================================
# Task editing tests
# ========================================

def test_update_task(client):

    task = create_sample_task(client)

    response = client.put(
        f"/api/tasks/{task['id']}",
        json={
            "title": "Updated Test Task",
            "description": "Updated description",
            "priority": "High",
            "status": "In Progress",
            "deadline": "2027-02-01"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["title"] == "Updated Test Task"
    assert data["description"] == "Updated description"
    assert data["priority"] == "High"
    assert data["status"] == "In Progress"
    assert data["deadline"] == "2027-02-01"

    # Verify changes were saved in the database

    saved = client.get(
        f"/api/tasks/{task['id']}"
    ).get_json()

    assert saved["title"] == "Updated Test Task"


def test_update_nonexistent_task(client):

    response = client.put(
        "/api/tasks/999999",
        json={
            "title": "Nonexistent Task",
            "description": "Testing missing record",
            "priority": "Medium",
            "status": "Pending",
            "deadline": "2027-01-15"
        }
    )

    assert response.status_code == 404


def test_update_task_invalid_title(client):

    task = create_sample_task(client)

    response = client.put(
        f"/api/tasks/{task['id']}",
        json={
            "title": "",
            "description": "Invalid title test",
            "priority": "Medium",
            "status": "Pending",
            "deadline": "2027-01-15"
        }
    )

    assert response.status_code == 400


# ========================================
# Task status update tests
# ========================================

def test_update_task_status(client):

    task = create_sample_task(client)

    response = client.patch(
        f"/api/tasks/{task['id']}/status",
        json={
            "status": "Completed"
        }
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["status"] == "Completed"

    # Verify the status was saved

    saved = client.get(
        f"/api/tasks/{task['id']}"
    ).get_json()

    assert saved["status"] == "Completed"


def test_update_task_invalid_status(client):

    task = create_sample_task(client)

    response = client.patch(
        f"/api/tasks/{task['id']}/status",
        json={
            "status": "Invalid Status"
        }
    )

    assert response.status_code == 400


def test_update_nonexistent_task_status(client):

    response = client.patch(
        "/api/tasks/999999/status",
        json={
            "status": "Completed"
        }
    )

    assert response.status_code == 404


# ========================================
# Task deletion tests
# ========================================

def test_delete_task(client):

    task = create_sample_task(client)

    response = client.delete(
        f"/api/tasks/{task['id']}"
    )

    assert response.status_code == 200

    # Verify that the task no longer exists

    deleted_response = client.get(
        f"/api/tasks/{task['id']}"
    )

    assert deleted_response.status_code == 404


def test_delete_nonexistent_task(client):

    response = client.delete(
        "/api/tasks/999999"
    )

    assert response.status_code == 404


# ========================================
# Dashboard statistics tests
# ========================================

def test_empty_dashboard_statistics(client):

    response = client.get("/api/stats")

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 0
    assert data["pending"] == 0
    assert data["in_progress"] == 0
    assert data["completed"] == 0
    assert data["completion_percentage"] == 0


def test_dashboard_statistics(client):

    statuses = [
        "Pending",
        "In Progress",
        "Completed",
        "Completed"
    ]

    for index, status in enumerate(statuses):

        response = client.post(
            "/api/tasks",
            json={
                "title": f"Statistics Task {index + 1}",
                "description": "Dashboard statistics test",
                "priority": "Medium",
                "status": status
            }
        )

        assert response.status_code == 201

    response = client.get("/api/stats")

    assert response.status_code == 200

    data = response.get_json()

    assert data["total"] == 4
    assert data["pending"] == 1
    assert data["in_progress"] == 1
    assert data["completed"] == 2
    assert data["completion_percentage"] == 50.0
