# Product requirements: CodexLab task tracker

## Purpose

CodexLab is a hands-on exercise that teaches learners to use Codex to explore, debug, extend, and prepare changes to a small backend. Its example product is a task-tracking API. The lab is designed for a 30–45 minute session using Codex App or Codex Cloud.

## Users and goals

- **Learners** need a compact, understandable codebase where they can practice directing Codex, reviewing changes, and verifying results.
- **Instructors** need a repeatable exercise with observable bugs and a bounded feature to implement.
- **API clients** need to create, find, list, and complete tasks through HTTP.

## Scope and requirements

### Task API

The intended completed application must:

1. Expose a health endpoint that reports whether the application is running.
2. List all tasks and optionally filter them by `open` or `done` status.
3. Retrieve a task by ID and return HTTP 404 when it does not exist.
4. Create a task with a title, description, and priority. New tasks receive an ID, an `open` status, and a creation timestamp.
5. Mark an existing task as `done`, record a completion timestamp, and persist the change. Return HTTP 404 for an unknown task.
6. Support an optional `q` parameter on the task list. Match text anywhere in the title or description, without regard to case. Search must work together with the status filter; omitting `q` must preserve existing behavior.
7. Validate requests and expose interactive API documentation.

Tasks have an ID, title, description, status, priority, creation timestamp, and optional completion timestamp. Status values are `open` and `done`; priorities are `low`, `medium`, and `high`. A title must contain 3–80 characters and a description at most 200 characters.

### Lab experience

Learners should be able to set up a Python environment, start the API, trace a request through the code, reproduce and fix two bugs, implement search, verify behavior, review the diff, and prepare a Git commit. The README provides the exercise sequence and example commands.

## Acceptance criteria

- `GET /health` returns an OK status.
- `GET /tasks` returns all stored tasks; `GET /tasks?status=open` and `?status=done` return only tasks with the requested status.
- After `POST /tasks/{id}/complete`, a subsequent `GET /tasks/{id}` returns `done` with a non-null completion timestamp, including after an application restart.
- A search for mixed-case text matches title or description regardless of case. Combining `q` and `status` returns only records satisfying both filters.
- Invalid task input is rejected; retrieving or completing an unknown ID returns 404.
- Task changes are saved to the local JSON file and remain available on subsequent requests.

## Starter state and constraints

The starter code intentionally compares the status filter with a literal string and returns a completed task without saving it. The route accepts `q`, but the search logic is not implemented. These are lab exercises, so the acceptance criteria above describe the desired end state, not the current behavior.

The project requires Python 3.11 or later and uses FastAPI, Pydantic, Uvicorn, and a local JSON file. It is a compact educational API; authentication, multi-user access, production deployment, and database scaling are outside the documented lab scope.

## Success measures

The lab succeeds when a learner can explain the request flow, demonstrate both bug fixes and search through API calls, and review a focused change set without incidental task-data changes. The 30–45 minute duration is an estimate, not a measured performance target.
