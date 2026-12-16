---
name: codexlab-workflow
description: Set up, investigate, document, debug, and prepare separate fix pull requests for the CodexLab FastAPI task-tracker lab.
---

# CodexLab workflow

Apply only the parts requested by the user. Inspect the repository README, current code, Git status, and existing instructions before acting; the lab's starter state may have changed. Preserve unrelated edits and runtime task data.

## Setup and exploration

- Create a Python 3.11+ virtual environment and install `requirements.txt`. Start `uvicorn app.main:app --reload` in a persistent session, verify `/health`, and report the URL and commands. Use the platform's virtual-environment executable and follow network approval requirements if dependency downloads are blocked.
- Explain the request flow using the actual code: routes in `app/main.py`, validation in `app/schemas.py`, task logic in `app/service.py`, and JSON persistence in `app/store.py` and `data/tasks.json`. Distinguish implemented behavior from lab exercises.
- When asked for a PRD, derive goals, users, scope, requirements and acceptance criteria from the README and implementation; distinguish intended end state from current bugs and unimplemented features.

## Reproduce, fix, verify

- Reproduce a reported bug against the running app and inspect the corresponding code before changing it. The starter status filter compares with the literal `"status"` rather than the requested value. Verify unfiltered, `open`, and `done` results against actual stored records after correcting it.
- The starter completion operation returns an updated copy without saving it. Correct the operation to update and save the task list, then verify the stored status and completion timestamp on a subsequent read, ideally with isolated temporary data. Confirm unknown IDs still produce the expected result.
- The `q` parameter is a separate lab feature: implement it only when requested. It should match title or description case-insensitively and combine with status filtering.
- If the reload process fails to pick up changes, restart the server and recheck. Report the diff and evidence; do not claim a fix is verified from a stale process. Preserve intentional data changes unless asked to revert them.

## Separate pull requests

When the user requests separate PRs, put each independent fix on its own branch based on the intended target branch, with a focused commit and PR description. Check the remote base and existing changes first; exclude unrelated PRD or runtime data changes. Verify each branch contains only its intended fix, and preserve the user's working tree. Use available GitHub tools or authenticated Git as appropriate. Do not claim PRs were created if branch creation, push, or PR creation fails; report the exact blocker and completed steps. Do not merge without authorization.
