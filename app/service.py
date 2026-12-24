from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from .store import load_tasks, next_task_id, save_tasks


def list_tasks(status: Optional[str] = None, q: Optional[str] = None) -> list[dict[str, Any]]:
    """Return task records, optionally filtered by status and search text."""
    tasks = load_tasks()
    search_text = q.casefold() if q is not None else None
    filtered: list[dict[str, Any]] = []

    for task in tasks:
        if status is not None and task["status"] != status:
            continue

        if (
            search_text is not None
            and search_text not in task["title"].casefold()
            and search_text not in task["description"].casefold()
        ):
            continue

        filtered.append(task)

    return filtered


def get_task(task_id: int) -> Optional[dict[str, Any]]:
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
        "created_at": datetime.now(timezone.utc).isoformat(),
        "completed_at": None,
    }
    tasks.append(task)
    save_tasks(tasks)
    return task


def complete_task(task_id: int) -> Optional[dict[str, Any]]:
    """Mark a task as completed."""
    tasks = load_tasks()

    for task in tasks:
        if task["id"] == task_id:
            updated_task = dict(task)
            updated_task["status"] = "done"
            updated_task["completed_at"] = datetime.now(timezone.utc).isoformat()

            # Instructor note: intentional bug for the lab.
            # The updated task is returned, but the stored list is never updated or saved.
            return updated_task

    return None
