"""Run curl-based API checks against an isolated copy of the application."""

import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlencode


ROOT = Path(__file__).resolve().parents[1]
CURL = shutil.which("curl.exe") or shutil.which("curl")
results = []


def request(base, path, method="GET", body=None):
    command = [CURL, "--silent", "--show-error", "--max-time", "5",
               "--write-out", "\n%{http_code}", "-X", method, base + path]
    if body is not None:
        command += ["-H", "Content-Type: application/json", "--data-binary", "@-"]
    response = subprocess.run(command, input=json.dumps(body) if body is not None else None,
                              capture_output=True, text=True, check=True)
    content, code = response.stdout.rsplit("\n", 1)
    try:
        content = json.loads(content)
    except json.JSONDecodeError:
        pass
    return int(code), content


def check(name, passed, detail=""):
    results.append({"name": name, "passed": bool(passed), "detail": detail})
    print(f"{'PASS' if passed else 'FAIL'}: {name}" + (f" ({detail})" if detail else ""), flush=True)


def ids(tasks):
    return sorted(task["id"] for task in tasks)


def run(base):
    check("Health endpoint", request(base, "/health") == (200, {"status": "ok"}))
    check("Interactive documentation", request(base, "/docs")[0] == 200)
    check("OpenAPI schema", request(base, "/openapi.json")[0] == 200)
    code, initial = request(base, "/tasks")
    check("List tasks", code == 200 and isinstance(initial, list))
    created = []
    for title, description, priority in [
        ("E2E Alpha launch", "First test record", "high"),
        ("E2E Beta planning", "Description contains Orchid", "low"),
    ]:
        code, task = request(base, "/tasks", "POST",
                             {"title": title, "description": description, "priority": priority})
        check("Create " + priority + " priority task", code == 201 and task["status"] == "open"
              and task["priority"] == priority and task["completed_at"] is None
              and bool(task["created_at"]))
        created.append(task)
        check("Retrieve created " + priority + " priority task",
              request(base, f"/tasks/{task['id']}") == (200, task))
    code, default = request(base, "/tasks", "POST", {"title": "E2E default values"})
    created.append(default)
    check("Creation defaults", code == 201 and default["description"] == ""
          and default["priority"] == "medium" and default["status"] == "open")
    check("Sequential unique task IDs", ids(created) == list(range(max(ids(initial), default=0) + 1,
          max(ids(initial), default=0) + 4)))
    target = created[0]["id"]
    code, completed = request(base, f"/tasks/{target}/complete", "POST")
    check("Complete task", code == 200 and completed["status"] == "done"
          and bool(completed["completed_at"]))
    check("Completion persists across separate GET", request(base, f"/tasks/{target}") == (200, completed))
    disk = json.loads(Path("data/tasks.json").read_text(encoding="utf-8"))
    stored = next(task for task in disk if task["id"] == target)
    check("Completion persisted on disk", stored["status"] == "done" and bool(stored["completed_at"]))
    code, all_tasks = request(base, "/tasks")
    check("Unfiltered list preserves all records", code == 200 and ids(all_tasks) == ids(initial + created))
    check("Creating and completing test tasks preserves existing records",
          [task for task in all_tasks if task["id"] in ids(initial)] == initial)
    for status in ("open", "done"):
        code, filtered = request(base, "/tasks?status=" + status)
        check(status + " status filter", code == 200 and ids(filtered) ==
              ids([task for task in all_tasks if task["status"] == status]))
    for name, path, expected in [
        ("Case-insensitive title search", "/tasks?q=ALPHA", [created[0]]),
        ("Case-insensitive description search", "/tasks?q=oRcHiD", [created[1]]),
        ("Search with no matches", "/tasks?q=e2e-no-match-unique", []),
        ("Combined search and status", "/tasks?status=open&q=Orchid", [created[1]]),
        ("Title substring search", "/tasks?q=lPh", [created[0]]),
        ("Description substring search", "/tasks?q=cHiD", [created[1]]),
        ("Completed task matches done search", "/tasks?status=done&q=ALPHA", [created[0]]),
        ("Open search excludes completed matching task", "/tasks?status=open&q=ALPHA", []),
        ("Done search excludes open matching task", "/tasks?status=done&q=ORCHID", []),
    ]:
        code, found = request(base, path)
        check(name, code == 200 and ids(found) == ids(expected),
              f"expected IDs {ids(expected)}, got {ids(found)}")
    for name, path, method, body, expected_code in [
        ("Unknown task", "/tasks/999999999", "GET", None, 404),
        ("Complete unknown task", "/tasks/999999999/complete", "POST", None, 404),
        ("Invalid task ID", "/tasks/not-an-id", "GET", None, 422),
        ("Invalid status", "/tasks?status=invalid", "GET", None, 422),
        ("Empty search query", "/tasks?q=", "GET", None, 422),
        ("Missing title", "/tasks", "POST", {}, 422),
        ("Title too short", "/tasks", "POST", {"title": "ab"}, 422),
        ("Title too long", "/tasks", "POST", {"title": "a" * 81}, 422),
        ("Description too long", "/tasks", "POST", {"title": "Valid title", "description": "a" * 201}, 422),
        ("Invalid priority", "/tasks", "POST", {"title": "Valid title", "priority": "urgent"}, 422),
    ]:
        code, _ = request(base, path, method, body)
        check(name, code == expected_code, f"HTTP {code}")
    check("Rejected requests leave data unchanged", request(base, "/tasks")[1] == all_tasks)


if __name__ == "__main__":
    if not CURL:
        raise SystemExit("curl is required")
    original = (ROOT / "data/tasks.json").read_bytes()
    live = "http://127.0.0.1:8000"
    check("Live server health", request(live, "/health") == (200, {"status": "ok"}))
    live_tasks = request(live, "/tasks")[1]
    for status in ("open", "done"):
        code, tasks = request(live, "/tasks?status=" + status)
        check("Live " + status + " filter", code == 200 and ids(tasks) ==
              ids([task for task in live_tasks if task["status"] == status]))
    search_text = live_tasks[0]["title"].upper() if live_tasks else "no-match"
    expected = [task for task in live_tasks if search_text.casefold() in task["title"].casefold()
                or search_text.casefold() in task["description"].casefold()]
    code, found = request(live, "/tasks?" + urlencode({"q": search_text}))
    check("Live case-insensitive search", code == 200 and ids(found) == ids(expected))
    with tempfile.TemporaryDirectory(prefix="codexlab-e2e-") as directory:
        temporary = Path(directory)
        shutil.copytree(ROOT / "app", temporary / "app", ignore=shutil.ignore_patterns("__pycache__"))
        (temporary / "data").mkdir()
        (temporary / "data/tasks.json").write_bytes(original)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        base = f"http://127.0.0.1:{port}"
        with (temporary / "server.log").open("w") as log:
            server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port)],
                                      cwd=temporary, stdout=log, stderr=log)
            previous = Path.cwd()
            try:
                os.chdir(temporary)
                for _ in range(60):
                    try:
                        if request(base, "/health")[0] == 200:
                            break
                    except subprocess.CalledProcessError:
                        pass
                    if server.poll() is not None:
                        raise RuntimeError("Test server exited before startup")
                    time.sleep(0.1)
                else:
                    raise RuntimeError("Test server did not start")
                run(base)
            finally:
                os.chdir(previous)
                if os.name == "nt":
                    # The venv launcher can spawn a child Python process that
                    # keeps the server socket and log open after it is stopped.
                    subprocess.run(["taskkill", "/PID", str(server.pid), "/T", "/F"],
                                   capture_output=True, check=True)
                else:
                    server.terminate()
                try:
                    server.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    server.kill()
                    server.wait()
    check("Original task file unchanged", (ROOT / "data/tasks.json").read_bytes() == original)
    check("Live server still available", request(live, "/health")[0] == 200)
    report = ROOT / "e2e-results.json"
    report.write_text(json.dumps(results, indent=2), encoding="utf-8")
    failed = sum(not result["passed"] for result in results)
    print(f"\n{len(results) - failed} passed, {failed} failed. Report: {report}")
    raise SystemExit(bool(failed))
