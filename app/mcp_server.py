"""Local MCP interface to the task tracker (stdio transport)."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Annotated, Literal

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from . import service
from .schemas import TaskCreate

mcp = FastMCP("CodexLab and GitHub")


def _github(*args: str) -> object:
    gh = shutil.which("gh")
    if not gh and os.name == "nt":
        candidate = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "GitHub CLI" / "gh.exe"
        if candidate.is_file():
            gh = str(candidate)
    if not gh:
        raise RuntimeError("GitHub CLI not found; install gh and authenticate with gh auth login")
    try:
        result = subprocess.run([gh, *args], capture_output=True, text=True, encoding="utf-8", timeout=30, check=True)
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"GitHub CLI failed: {exc.stderr.strip()}") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("GitHub request timed out") from exc
    return json.loads(result.stdout)


def _repository(repo: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("Repository must be in owner/name format")
    return repo


@mcp.tool()
def list_tasks(status: Literal["open", "done"] | None = None, q: Annotated[str | None, Field(min_length=1)] = None, priority: Literal["low", "medium", "high"] | None = None, sort: Literal["priority"] | None = None, project: str | None = None, tag: str | None = None) -> list[dict]:
    """List tasks, optionally filtering by status and text in title or description."""
    return service.list_tasks(status=status, q=q, priority=priority, sort=sort, project=project, tag=tag)


@mcp.tool()
def get_task(task_id: int) -> dict:
    """Get a task by ID."""
    task = service.get_task(task_id)
    if task is None:
        raise ValueError("Task not found")
    return task


@mcp.tool()
def create_task(title: str, description: str = "", priority: Literal["low", "medium", "high"] = "medium", project: str = "", tags: list[str] | None = None) -> dict:
    """Create a task and save it to the local task file."""
    payload = TaskCreate(title=title, description=description, priority=priority, project=project, tags=tags or [])
    return service.create_task(payload.model_dump())


@mcp.tool()
def complete_task(task_id: int) -> dict:
    """Mark a task complete and save the change."""
    task = service.complete_task(task_id)
    if task is None:
        raise ValueError("Task not found")
    return task


@mcp.tool()
def update_task(task_id: int, title: str, description: str = "", priority: Literal["low", "medium", "high"] = "medium", project: str = "", tags: list[str] | None = None) -> dict:
    """Replace a task's editable fields."""
    payload = TaskCreate(title=title, description=description, priority=priority, project=project, tags=tags or [])
    task = service.update_task(task_id, payload.model_dump())
    if task is None:
        raise ValueError("Task not found")
    return task


@mcp.tool()
def reopen_task(task_id: int) -> dict:
    """Reopen a completed task and clear its completion timestamp."""
    task = service.reopen_task(task_id)
    if task is None:
        raise ValueError("Task not found")
    return task


@mcp.tool()
def delete_task(task_id: int) -> str:
    """Permanently delete a task by ID."""
    if not service.delete_task(task_id):
        raise ValueError("Task not found")
    return "Task deleted"


@mcp.tool()
def github_search_repositories(query: Annotated[str, Field(min_length=1)], limit: Annotated[int, Field(ge=1, le=100)] = 20) -> list[dict]:
    """Search GitHub repositories accessible to the authenticated account."""
    return _github("search", "repos", "--limit", str(limit), "--json", "fullName,description,url,visibility", "--", query)


@mcp.tool()
def github_search_issues(query: Annotated[str, Field(min_length=1)], limit: Annotated[int, Field(ge=1, le=100)] = 20) -> list[dict]:
    """Search GitHub issues and pull requests using GitHub search syntax."""
    return _github("search", "issues", "--limit", str(limit), "--json", "number,title,state,url,repository", "--", query)


@mcp.tool()
def github_get_repository(repo: str) -> dict:
    """Get GitHub repository information by owner/name."""
    return _github("repo", "view", _repository(repo), "--json", "nameWithOwner,description,url,defaultBranchRef,visibility")


@mcp.tool()
def github_get_pull_request(repo: str, number: Annotated[int, Field(gt=0)]) -> dict:
    """Get a GitHub pull request by repository and number."""
    return _github("pr", "view", str(number), "--repo", _repository(repo), "--json", "number,title,body,state,url,baseRefName,headRefName")


if __name__ == "__main__":
    mcp.run(transport="stdio")
