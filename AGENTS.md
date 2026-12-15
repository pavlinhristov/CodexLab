# Repository Guidelines

## Project Structure & Module Organization

This repository is a small FastAPI task tracker and a hands-on coding lab. `app/main.py` defines HTTP routes, `app/schemas.py` defines Pydantic models, `app/service.py` contains task operations, and `app/store.py` handles JSON persistence and IDs. Sample records live in `data/tasks.json`; `README.md` describes the lab and its exercises. There is currently no test directory or separate assets directory.

## Development Commands

Use Python 3.11 or later from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate       # Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

These commands create and activate an isolated environment, install dependencies, and start the development server. Visit `http://127.0.0.1:8000/docs` for interactive API documentation. Run `python -m pip check` to check installed dependency consistency. No separate build step is configured.

## Coding Style & Naming Conventions

Follow the existing Python style: four-space indentation, type annotations, `snake_case` for functions and modules, and `PascalCase` for models and enums. Keep route handling, business logic, and persistence in their respective modules. No formatter or linter is configured; keep changes consistent with surrounding code.

## Testing Guidelines

No automated test framework or coverage target is currently configured. Verify changes with the API examples in the README, including relevant success and error cases. For new automated tests, use descriptive `test_*.py` filenames and document any added test dependencies and commands. API calls that create or complete tasks can modify `data/tasks.json`; review that file before committing and restore test-only changes when appropriate.

## Commits & Pull Requests

Recent commits use short, imperative subjects, sometimes with a scope prefix such as `docs:`. Describe the change clearly and keep unrelated work separate. Pull requests should explain the behavior changed, how it was verified, and any relevant issue or lab task; include example requests or responses when useful.

## Lab-Specific Notes

The starter code intentionally contains exercises involving status filtering, completion persistence, and search. Preserve these teaching examples unless the requested work explicitly addresses them.
