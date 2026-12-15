# Bug 1: Task status filter

## Before the fix

`GET /tasks` returned four tasks: IDs 1, 3, and 4 were `open`, and ID 2 was `done`. However, `GET /tasks?status=open` returned `[]` instead of the three open tasks.

The service compared each task's status with the literal string `"status"` rather than the requested status value, so no task matched the filter.

## Fix

Updated `app/service.py` to compare each task's status with the `status` parameter.

## Verification after the fix

After restarting the server, ran:

```powershell
curl.exe http://127.0.0.1:8000/tasks
curl.exe "http://127.0.0.1:8000/tasks?status=open"
curl.exe "http://127.0.0.1:8000/tasks?status=done"
```

- The unfiltered request returned all four tasks (IDs 1, 2, 3, and 4).
- The `open` request returned the three open tasks (IDs 1, 3, and 4).
- The `done` request returned the one completed task (ID 2).

The observed results match the expected status filtering behavior.
