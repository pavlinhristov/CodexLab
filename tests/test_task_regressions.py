import json
import tempfile
import unittest
import threading
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from app import store
from app.schemas import TaskStatus
from app.service import complete_task, create_task, get_task, list_tasks


class TaskRegressionTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.data_file = Path(self.directory.name) / "tasks.json"
        self.data_file.write_text(json.dumps([
            {"id": 1, "title": "Launch recap", "description": "Draft a short summary", "status": "open", "completed_at": None},
            {"id": 2, "title": "Fix login", "description": "Review launch redirect", "status": "done", "completed_at": "2026-01-01T00:00:00Z"},
            {"id": 3, "title": "Plan workshop", "description": "Outline agenda", "status": "open", "completed_at": None},
        ]), encoding="utf-8")
        self.file_patch = patch.object(store, "DATA_FILE", self.data_file)
        self.file_patch.start()
        self.addCleanup(self.file_patch.stop)

    def test_open_filter_returns_only_open_tasks(self):
        self.assertEqual([t["id"] for t in list_tasks(status=TaskStatus.open)], [1, 3])

    def test_done_filter_returns_only_done_tasks(self):
        self.assertEqual([t["id"] for t in list_tasks(status=TaskStatus.done)], [2])

    def test_no_filter_returns_all_tasks(self):
        self.assertEqual([t["id"] for t in list_tasks()], [1, 2, 3])

    def test_reads_do_not_require_lock_file_access(self):
        original_open = Path.open
        with patch("app.store.Path.open", autospec=True) as open_file:
            def read_only(path, mode="r", *args, **kwargs):
                if path != self.data_file or mode != "r":
                    raise PermissionError("read-only directory")
                return original_open(path, mode, *args, **kwargs)
            open_file.side_effect = read_only
            self.assertEqual([t["id"] for t in list_tasks()], [1, 2, 3])
            self.assertEqual(get_task(1)["title"], "Launch recap")
            with self.assertRaises(PermissionError):
                complete_task(1)

    def test_failed_save_preserves_existing_data(self):
        before = self.data_file.read_bytes()
        with patch("app.store.os.replace", side_effect=OSError("replacement failed")):
            with self.assertRaises(OSError):
                complete_task(1)
        self.assertEqual(self.data_file.read_bytes(), before)
        self.assertEqual(sorted(p.name for p in self.data_file.parent.iterdir()),
                         ["tasks.json", "tasks.json.lock"])

    def test_filter_with_no_matching_tasks_returns_empty_list(self):
        store.save_tasks([{"id": 1, "status": "open", "completed_at": None}])
        self.assertEqual(list_tasks(status=TaskStatus.done), [])

    def test_completion_is_saved_and_visible_on_fresh_read(self):
        result = complete_task(1)
        saved = store.load_tasks()
        self.assertEqual(result["status"], "done")
        self.assertIsNotNone(result["completed_at"])
        self.assertEqual(saved[0], result)
        self.assertEqual([t["id"] for t in list_tasks(status=TaskStatus.done)], [1, 2])
        self.assertEqual(saved[1]["completed_at"], "2026-01-01T00:00:00Z")
        self.assertEqual(saved[2]["status"], "open")

    def test_unknown_task_does_not_modify_data(self):
        before = self.data_file.read_bytes()
        self.assertIsNone(complete_task(999))
        self.assertEqual(self.data_file.read_bytes(), before)

    def test_repeated_completion_preserves_timestamp(self):
        first = complete_task(1)
        with patch("app.service.datetime") as clock:
            second = complete_task(1)
            clock.now.assert_not_called()
        self.assertEqual(second, first)
        self.assertEqual(store.load_tasks()[0], first)
        self.assertEqual(complete_task(2)["completed_at"], "2026-01-01T00:00:00Z")

    def test_concurrent_creates_and_completions_preserve_all_updates(self):
        barrier = threading.Barrier(4)
        def update(operation):
            barrier.wait(timeout=5)
            if operation < 2:
                return complete_task((1, 3)[operation])
            return create_task({"title": f"Created {operation}", "description": "", "priority": "medium"})
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(update, range(4)))
        saved = store.load_tasks()
        self.assertEqual(len(saved), 5)
        self.assertEqual(len({task["id"] for task in saved}), 5)
        self.assertEqual({task["id"] for task in saved if task["status"] == "done"}, {1, 2, 3})
        self.assertEqual({task["id"] for task in results[2:]}, {4, 5})

    def test_cross_process_updates_preserve_all_changes(self):
        # Hold the lock while all workers start, then release them together.
        worker = '''
import sys
from pathlib import Path
from app import store
from app.service import complete_task, create_task
store.DATA_FILE = Path(sys.argv[1])
print("ready", flush=True)
if sys.argv[2] == "complete":
    assert complete_task(int(sys.argv[3])) is not None
else:
    create_task({"title": sys.argv[3], "description": "", "priority": "medium"})
'''
        processes = []
        try:
            with store.task_transaction():
                for action, value in [("complete", "1"), ("complete", "3"),
                                      ("create", "Process A"), ("create", "Process B")]:
                    processes.append(subprocess.Popen(
                        [sys.executable, "-c", worker, str(self.data_file), action, value],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                    ))
                for process in processes:
                    self.assertEqual(process.stdout.readline().strip(), "ready")
            for process in processes:
                stdout, stderr = process.communicate(timeout=15)
                self.assertEqual(process.returncode, 0, f"Worker failed: {stdout} {stderr}")
        finally:
            for process in processes:
                if process.poll() is None:
                    process.kill()
                    process.communicate()
        saved = store.load_tasks()
        self.assertEqual(len(saved), 5)
        self.assertEqual(len({task["id"] for task in saved}), 5)
        self.assertEqual({task["id"] for task in saved if task["status"] == "done"}, {1, 2, 3})
        self.assertEqual({task["title"] for task in saved if task["id"] > 3}, {"Process A", "Process B"})

    def test_search_matches_title_and_description_case_insensitively(self):
        self.assertEqual([t["id"] for t in list_tasks(q="LAUNCH")], [1, 2])
        self.assertEqual([t["id"] for t in list_tasks(q="short sum")], [1])

    def test_search_without_matches_returns_empty(self):
        self.assertEqual(list_tasks(q="not present"), [])

    def test_search_combines_with_status_filter(self):
        self.assertEqual([t["id"] for t in list_tasks(status=TaskStatus.open, q="launch")], [1])
        self.assertEqual([t["id"] for t in list_tasks(status=TaskStatus.done, q="launch")], [2])


if __name__ == "__main__":
    unittest.main()
