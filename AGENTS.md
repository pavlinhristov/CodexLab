# Repository Guidelines

## Project Structure & Module Organization

This repository is a FastAPI task-tracker lab. `app/main.py` defines HTTP routes, `app/schemas.py` defines Pydantic models and validation, `app/service.py` contains task behavior, and `app/store.py` reads and writes `data/tasks.json`. The JSON file contains sample tasks and is also the application's runtime data store. `README.md` describes the exercises and expected behavior. There is currently no test directory or separate asset directory.

## Build, Test, and Development Commands

Use Python 3.11 or later. From the repository root:

```bash
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS or Linux, or `.venv\Scripts\Activate.ps1` in PowerShell. Then run:

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

The first command installs dependencies; the second starts the development server at `http://127.0.0.1:8000`. Visit `/docs` for interactive API documentation or `/health` for a health check. No build step is required.

## Coding Style & Naming Conventions

Follow the existing Python style: four-space indentation, `snake_case` for functions and variables, and `PascalCase` for models and enums. Add type annotations and short docstrings where they clarify behavior. Keep routes thin, task logic in the service, and file operations in the store. No formatter or linter is configured in the repository.

## Testing Guidelines

No automated test framework or coverage threshold is currently configured. Verify changes through the API and the examples in the README; check both successful responses and persisted state when changing writes. For example, request `/tasks?status=open`, then complete a task and retrieve it again. If adding automated tests, place them in `tests/` and use descriptive `test_*.py` names. Review `data/tasks.json` after manual testing and remove unintended runtime data changes before committing.

## Commit & Pull Request Guidelines

Existing commit subjects are short and descriptive; one uses a `docs:` prefix. Use a concise imperative subject, with a scope prefix when helpful. For pull requests, describe the behavior changed and how it was verified; link a relevant issue when available. Include screenshots only when they help explain a visible change.
