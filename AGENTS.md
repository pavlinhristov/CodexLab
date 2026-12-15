# Repository Guidelines

## Project Structure & Module Organization

This repository is a FastAPI task-tracker lab. `app/main.py` defines routes, `app/schemas.py` defines Pydantic models, `app/service.py` contains task logic, and `app/store.py` reads and writes `data/tasks.json`. The JSON file contains sample tasks. `README.md` describes the lab and its intentionally incomplete behavior. There is currently no tests directory or separate assets directory.

## Build, Test, and Development Commands

Use Python 3.11 or later. From the repository root:

```bash
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS/Linux or `.venv\Scripts\Activate.ps1` in PowerShell, then run:

```bash
python -m pip install -r requirements.txt  # Install dependencies
python -m uvicorn app.main:app --reload    # Start the development server
```

Visit `http://127.0.0.1:8000/docs` for interactive API documentation or `http://127.0.0.1:8000/health` for a health check. There is no separate build step.

## Coding Style & Naming Conventions

Follow the existing Python style: four-space indentation, type annotations where practical, `snake_case` for functions and variables, and `PascalCase` for models and enums. Keep routes thin, business logic in `service.py`, and file operations in `store.py`. No formatter or linter is configured.

## Testing Guidelines

No test framework, automated suite, or coverage target is currently configured. Verify changes with focused API requests, including error cases and relevant combinations of query parameters. For persistence changes, read the task again after writing it. If adding automated tests, use a `tests/` directory and descriptive `test_*.py` names; document any new test dependencies and commands.

## Commits & Pull Requests

History uses short, imperative descriptions, sometimes with a scope prefix, such as `docs: align ...`. Keep commits focused and describe the behavior changed. Before committing, review `data/tasks.json` and remove changes caused solely by API testing, preserving intentional data edits. For a pull request, summarize the change and verification performed, and link a relevant issue if one exists.

## Lab-Specific Guidance

The lab describes exercises involving task filtering, completion, and search; this branch implements those fixes. Avoid committing `.venv`, caches, or `.env` files.
