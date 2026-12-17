# Repository Guidelines

## Project Structure & Module Organization

CodexLab is a Python 3.11+ FastAPI task-tracker lab. Keep HTTP routes and error handling in `app/main.py`, Pydantic request/response models in `app/schemas.py`, business logic in `app/service.py`, and JSON persistence in `app/store.py`. Sample and runtime task records live in `data/tasks.json`. Dependencies are declared in `requirements.txt`; `README.md` contains setup instructions and lab exercises. Unit tests live in `tests/`. There is no frontend or asset pipeline.

## Build, Test, and Development Commands

Run commands from the repository root. No separate build step is required.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

These commands create an isolated environment, install dependencies, and start the development server. On macOS/Linux, use `.venv/bin/python` instead. Visit `http://127.0.0.1:8000/docs` for interactive API documentation.

## Coding Style & Naming Conventions

Follow existing Python style: four-space indentation, `snake_case` functions and variables, `PascalCase` models and enums, and uppercase module constants. Add type hints and short docstrings to service and storage functions. Use Pydantic models for API validation and timezone-aware UTC timestamps. Preserve the route → service → store separation. No formatter or linter is configured.

## Testing Guidelines

Use Python's built-in `unittest`; no coverage threshold is configured. Run `python -B -m unittest discover -s tests -v` from the repository root using the project's virtual environment. The README also documents manual API checks:

```powershell
curl.exe http://127.0.0.1:8000/health
curl.exe "http://127.0.0.1:8000/tasks?status=open"
curl.exe "http://127.0.0.1:8000/tasks?q=launch"
```

Use `curl` on macOS/Linux. Verify completion with a POST followed by a GET of the same task. Cover missing IDs, invalid input, and combined filters. Place automated tests in `tests/test_*.py` and isolate persistence from the checked-in data file.

## Commit & Pull Request Guidelines

History favors concise, action-oriented subjects such as “Update lab guide”; a `docs:` prefix also appears. No strict commit format is established. Use focused branches such as `codex/lab-fixes`. PR descriptions should explain behavior changes, verification results, and relevant issues. Review diffs before committing; remove only runtime data changes attributable to your testing, preserving pre-existing edits.

## Lab Scope & Security

Status filtering and case-sensitive search are implemented. Completion persistence still contains an intentional lab bug; change it only within the requested task. Keep development access on localhost: authentication and transactional storage are absent. Never commit credentials, `.env`, or `.venv/`.
