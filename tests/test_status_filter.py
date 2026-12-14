import tempfile
import unittest
from pathlib import Path

from app import service, store
from app.schemas import TaskStatus


class StatusFilterTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.original = store.DATA_FILE
        self.original_bytes = self.original.read_bytes()
        store.DATA_FILE = Path(self.directory.name) / "tasks.json"
        store.save_tasks([
            {"id": 1, "status": "open"},
            {"id": 2, "status": "done"},
            {"id": 3, "status": "open"},
        ])

    def tearDown(self):
        store.DATA_FILE = self.original
        self.directory.cleanup()
        self.assertEqual(self.original.read_bytes(), self.original_bytes)

    def test_no_filter_returns_all(self):
        self.assertEqual([t["id"] for t in service.list_tasks()], [1, 2, 3])

    def test_open_and_done_filters(self):
        for status, expected in [(TaskStatus.open, [1, 3]), (TaskStatus.done, [2])]:
            with self.subTest(status=status):
                self.assertEqual(
                    [t["id"] for t in service.list_tasks(status=status)], expected
                )

    def test_no_matching_status_returns_empty(self):
        store.save_tasks([{"id": 1, "status": "done"}])
        self.assertEqual(service.list_tasks(status="open"), [])

    def test_empty_store(self):
        store.save_tasks([])
        self.assertEqual(service.list_tasks(status="open"), [])
