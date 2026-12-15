# Bug 3: Task search parameter is ignored

## Requirement

`GET /tasks` should use the optional `q` parameter to find text anywhere in a task's title or description, without regard to case. Search must work together with the `status` filter. When `q` is omitted, existing behavior should remain unchanged.

## Reproduction and observed behavior

```powershell
curl.exe "http://127.0.0.1:8000/tasks?q=launch"
curl.exe "http://127.0.0.1:8000/tasks?status=open&q=plan"
```

- `q=launch` returned all four tasks (IDs 1, 2, 3, and 4); only ID 1 matches the search text.
- `status=open&q=plan` returned all three open tasks (IDs 1, 3, and 4); only ID 3 matches both filters.

## Cause

The route passes `q` to `list_tasks` in `app/service.py`, but the service does not use it to filter records.

## Implementation

`list_tasks` now compares the case-folded query against both the title and description and applies it alongside the status filter.

## Verification after the fix

After restarting the server, ran the original requests and additional checks:

| Request | Returned task IDs | Purpose |
| --- | --- | --- |
| `GET /tasks?q=launch` | 1 | Title search |
| `GET /tasks?status=open&q=plan` | 3 | Combined filters |
| `GET /tasks?q=LAUNCH` | 1 | Case-insensitive search |
| `GET /tasks?q=oauth` | 2 | Description search |
| `GET /tasks?status=open&q=oauth` | None | Combined filters exclude a match with the wrong status |
| `GET /tasks` | 1, 2, 3, 4 | No search parameter |
| `GET /tasks?status=done` | 2 | Status filter without search |

All results matched expectations using the existing sample data.
