import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from app import service, store


class SearchCompletionTests(unittest.TestCase):
    def setUp(self):
        self.original = store.DATA_FILE
        self.original_bytes = self.original.read_bytes()
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.addCleanup(setattr, store, "DATA_FILE", self.original)
        store.DATA_FILE = Path(self.directory.name) / "tasks.json"
        self.records = [
            dict(id=1, title="Launch plan", description="Release checklist",
                 status="open", priority="high", created_at="2026-01-01T00:00:00Z", completed_at=None),
            dict(id=2, title="Login fix", description="Launch feedback",
                 status="done", priority="low", created_at="2026-01-01T00:00:00Z", completed_at="2026-01-02T00:00:00Z"),
        ]
        store.save_tasks(self.records)

    def tearDown(self):
        self.assertEqual(self.original.read_bytes(), self.original_bytes)

    def test_title_and_description_search(self):
        for query, expected in [("LAUNCH PLAN", [1]), ("FEEDBACK", [2]), ("launch", [1, 2]), ("missing", [])]:
            with self.subTest(query=query):
                self.assertEqual([t["id"] for t in service.list_tasks(q=query)], expected)

    def test_combined_status_and_search(self):
        self.assertEqual([t["id"] for t in service.list_tasks(status="open", q="LAUNCH")], [1])
        self.assertEqual([t["id"] for t in service.list_tasks(status="done", q="launch")], [2])
        self.assertEqual(service.list_tasks(status="open", q="feedback"), [])

    def test_completion_persists_across_processes(self):
        completed = service.complete_task(1)
        self.assertEqual(completed["status"], "done")
        self.assertIsNotNone(completed["completed_at"])
        self.assertEqual(service.get_task(1), completed)
        saved = json.loads(store.DATA_FILE.read_text())
        self.assertEqual(saved[0], completed)
        self.assertEqual(saved[1], self.records[1])
        for key in ("id", "title", "description", "priority", "created_at"):
            self.assertEqual(completed[key], self.records[0][key])
        fresh = subprocess.check_output([
            sys.executable, "-c",
            "import json,sys; print(json.dumps(json.load(open(sys.argv[1]))))",
            str(store.DATA_FILE),
        ], text=True)
        self.assertEqual(json.loads(fresh), saved)

    def test_missing_completion_does_not_write(self):
        before = store.DATA_FILE.read_bytes()
        self.assertIsNone(service.complete_task(999))
        self.assertEqual(store.DATA_FILE.read_bytes(), before)
