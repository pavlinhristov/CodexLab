import json

from fastapi.testclient import TestClient

from app import store
from app.main import app


TASKS = [
    {
        "id": 1,
        "title": "Write launch recap",
        "description": "Draft a short internal summary of the product launch.",
        "status": "open",
        "priority": "high",
        "created_at": "2026-02-25T16:00:00+00:00",
        "completed_at": None,
    },
    {
        "id": 2,
        "title": "Fix login redirect",
        "description": "Resolve the redirect loop after the OAuth callback.",
        "status": "done",
        "priority": "high",
        "created_at": "2026-02-20T14:30:00+00:00",
        "completed_at": "2026-02-21T09:15:00+00:00",
    },
    {
        "id": 3,
        "title": "Plan workshop agenda",
        "description": "Outline topics for the partner onboarding session.",
        "status": "open",
        "priority": "medium",
        "created_at": "2026-02-27T11:45:00+00:00",
        "completed_at": None,
    },
    {
        "id": 4,
        "title": "Archive weekly report",
        "description": "Move the final report into the shared archive.",
        "status": "open",
        "priority": "low",
        "created_at": "2026-03-01T08:20:00+00:00",
        "completed_at": None,
    },
]


def use_temporary_tasks(monkeypatch, tmp_path):
    tasks_file = tmp_path / "tasks.json"
    tasks_file.write_text(json.dumps(TASKS), encoding="utf-8")
    monkeypatch.setattr(store, "DATA_FILE", tasks_file)


def test_status_filter_returns_matching_tasks(monkeypatch, tmp_path):
    use_temporary_tasks(monkeypatch, tmp_path)

    with TestClient(app) as client:
        response = client.get("/tasks", params={"status": "open"})

    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [1, 3, 4]


def test_list_without_q_returns_all_tasks(monkeypatch, tmp_path):
    use_temporary_tasks(monkeypatch, tmp_path)

    with TestClient(app) as client:
        response = client.get("/tasks")

    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [1, 2, 3, 4]


def test_search_is_case_insensitive(monkeypatch, tmp_path):
    use_temporary_tasks(monkeypatch, tmp_path)

    with TestClient(app) as client:
        lowercase = client.get("/tasks", params={"q": "launch"})
        uppercase = client.get("/tasks", params={"q": "LAUNCH"})
        mixed_case = client.get("/tasks", params={"q": "Launch"})

    assert lowercase.status_code == 200
    assert [task["id"] for task in lowercase.json()] == [1]
    assert uppercase.json() == lowercase.json()
    assert mixed_case.json() == lowercase.json()


def test_search_matches_title_and_description(monkeypatch, tmp_path):
    use_temporary_tasks(monkeypatch, tmp_path)

    with TestClient(app) as client:
        title_result = client.get("/tasks", params={"q": "login"})
        description_result = client.get("/tasks", params={"q": "report"})

    assert [task["id"] for task in title_result.json()] == [2]
    assert [task["id"] for task in description_result.json()] == [4]


def test_search_works_with_status_filter(monkeypatch, tmp_path):
    use_temporary_tasks(monkeypatch, tmp_path)

    with TestClient(app) as client:
        response = client.get("/tasks", params={"status": "open", "q": "plan"})

    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [3]


def test_search_returns_empty_list_for_no_matches(monkeypatch, tmp_path):
    use_temporary_tasks(monkeypatch, tmp_path)

    with TestClient(app) as client:
        response = client.get("/tasks", params={"q": "nonexistentkeyword"})

    assert response.status_code == 200
    assert response.json() == []


def test_search_supports_partial_substrings(monkeypatch, tmp_path):
    use_temporary_tasks(monkeypatch, tmp_path)

    with TestClient(app) as client:
        response = client.get("/tasks", params={"q": "pla"})

    assert response.status_code == 200
    assert [task["id"] for task in response.json()] == [3]


def test_search_does_not_modify_data(monkeypatch, tmp_path):
    use_temporary_tasks(monkeypatch, tmp_path)
    tasks_file = tmp_path / "tasks.json"
    original = tasks_file.read_text(encoding="utf-8")

    with TestClient(app) as client:
        response = client.get("/tasks", params={"q": "launch"})

    assert response.status_code == 200
    assert tasks_file.read_text(encoding="utf-8") == original


def test_complete_task_persists_update(monkeypatch, tmp_path):
    use_temporary_tasks(monkeypatch, tmp_path)
    tasks_file = tmp_path / "tasks.json"

    with TestClient(app) as client:
        response = client.post("/tasks/1/complete")

    assert response.status_code == 200
    assert response.json()["status"] == "done"
    assert response.json()["completed_at"] is not None

    persisted = json.loads(tasks_file.read_text(encoding="utf-8"))
    task = next(task for task in persisted if task["id"] == 1)
    assert task["status"] == "done"
    assert task["completed_at"] is not None
