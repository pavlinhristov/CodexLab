from __future__ import annotations

from datetime import datetime
from enum import Enum
import re

from pydantic import BaseModel, Field, field_validator


class TaskStatus(str, Enum):
    open = "open"
    done = "done"


class TaskPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class Task(BaseModel):
    id: int
    title: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    created_at: datetime
    completed_at: datetime | None = None
    github_url: str | None = None


class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=80)
    description: str = Field(default="", max_length=200)
    priority: TaskPriority = TaskPriority.medium
    github_url: str | None = None

    @field_validator('github_url')
    @classmethod
    def valid_github_url(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r'https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/(issues|pull)/[1-9][0-9]*', value):
            raise ValueError('Use a GitHub issue or pull request URL')
        return value
