from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .store import load_tasks, next_task_id, save_tasks


def list_tasks(status: str | None = None, q: str | None = None, priority: str | None = None, sort: str | None = None, project: str | None = None, tag: str | None = None) -> list[dict[str, Any]]:
    """Return task records, optionally filtered by status and search text."""
    tasks = load_tasks()
    filtered: list[dict[str, Any]] = []

    search = q.casefold() if q is not None else None

    for task in tasks:
        if status and task["status"] != status:
            continue
        if priority and task["priority"] != priority:
            continue
        if project and task.get("project", "").casefold() != project.casefold():
            continue
        if tag and tag.casefold() not in [value.casefold() for value in task.get("tags", [])]:
            continue

        if search is not None and not any(
            search in task[field].casefold() for field in ("title", "description")
        ):
            continue
        filtered.append(task)

    if sort == "priority":
        ranks = {"high": 0, "medium": 1, "low": 2}
        filtered.sort(key=lambda task: ranks[task["priority"]])
    return filtered


def get_task(task_id: int) -> dict[str, Any] | None:
    """Find a single task by ID."""
    tasks = load_tasks()
    return next((task for task in tasks if task["id"] == task_id), None)


def create_task(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a new task and persist it."""
    tasks = load_tasks()
    task = {
        "id": next_task_id(tasks),
        "title": payload["title"],
        "description": payload["description"],
        "status": "open",
        "priority": payload["priority"],
        "project": payload.get("project", ""),
        "tags": payload.get("tags", []),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "completed_at": None,
    }
    tasks.append(task)
    save_tasks(tasks)
    return task


def complete_task(task_id: int) -> dict[str, Any] | None:
    """Mark a task as completed."""
    tasks = load_tasks()

    for task in tasks:
        if task["id"] == task_id:
            task["status"] = "done"
            task["completed_at"] = datetime.now(timezone.utc).isoformat()
            save_tasks(tasks)
            return task

    return None


def update_task(task_id: int, payload: dict[str, Any]) -> dict[str, Any] | None:
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task.update(payload)
            save_tasks(tasks)
            return task
    return None


def reopen_task(task_id: int) -> dict[str, Any] | None:
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["status"] = "open"
            task["completed_at"] = None
            save_tasks(tasks)
            return task
    return None


def delete_task(task_id: int) -> bool:
    tasks = load_tasks()
    remaining = [task for task in tasks if task["id"] != task_id]
    if len(remaining) == len(tasks):
        return False
    save_tasks(remaining)
    return True
