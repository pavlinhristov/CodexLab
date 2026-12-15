# Bug 2: Task completion does not persist

## Issue

Completing a task should save its `done` status and completion timestamp so a subsequent request returns them.

## Reproduction and observed behavior

```powershell
curl.exe -X POST http://127.0.0.1:8000/tasks/1/complete
curl.exe http://127.0.0.1:8000/tasks/1
```

The POST response returned task 1 with status `done` and a completion timestamp. The subsequent GET returned the same task with status `open` and `completed_at: null`.

## Cause

In `app/service.py`, `complete_task` updates and returns a copy of the task but does not update the task list or save it to storage.

## Fix

Updated `complete_task` to modify the task in the loaded list and save the list before returning the task.

## Verification after the fix

After restarting the server, reran the POST and GET commands above. Both returned task 1 with status `done` and the same non-null completion timestamp. A POST to `/tasks/999999/complete` returned HTTP 404, as expected for a missing task.

The original `data/tasks.json` contents were restored after verification, so the test did not leave task 1 completed.
