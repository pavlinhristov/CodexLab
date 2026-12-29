from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .store import load_tasks, next_task_id, save_tasks, update_task


def list_tasks(status: str | None = None, q: str | None = None) -> list[dict[str, Any]]:
    """Return tasks filtered by optional status and case-insensitive text search."""
    tasks = load_tasks()
    filtered: list[dict[str, Any]] = []
    query = q.strip().casefold() if q else ""

    for task in tasks:
        if status and task["status"] != status:
            continue

        if query and not (
            query in task["title"].casefold()
            or query in task["description"].casefold()
        ):
            continue

        filtered.append(task)

    return filtered


def get_task(task_id: int) -> dict[str, Any] | None:
    """Find a single task by ID."""
    tasks = load_tasks()
    return next((task for task in tasks if task["id"] == task_id), None)
