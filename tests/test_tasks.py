import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import service, store


class TaskServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.data_file = Path(self.temp_dir.name) / "tasks.json"
        self.data_file.write_text(json.dumps([
            {"id": 1, "title": "Launch plan", "description": "Prepare a report", "status": "open", "priority": "high", "created_at": "2026-01-01T00:00:00Z", "completed_at": None},
            {"id": 2, "title": "Review", "description": "Launch retrospective", "status": "done", "priority": "low", "created_at": "2026-01-01T00:00:00Z", "completed_at": "2026-01-02T00:00:00Z"},
        ]), encoding="utf-8")
        data_file_patch = patch.object(store, "DATA_FILE", self.data_file)
        data_file_patch.start()
        self.addCleanup(data_file_patch.stop)

    def test_list_all_tasks(self):
        self.assertEqual([task["id"] for task in service.list_tasks()], [1, 2])

    def test_filter_by_status(self):
        self.assertEqual([task["id"] for task in service.list_tasks(status="open")], [1])
        self.assertEqual([task["id"] for task in service.list_tasks(status="done")], [2])

    def test_search_title_and_description_case_insensitively(self):
        self.assertEqual([task["id"] for task in service.list_tasks(q="LAUNCH")], [1, 2])
        self.assertEqual([task["id"] for task in service.list_tasks(q="REPORT")], [1])
        self.assertEqual(service.list_tasks(q="missing"), [])

    def test_search_combines_with_status(self):
        self.assertEqual([task["id"] for task in service.list_tasks(status="done", q="launch")], [2])
        self.assertEqual(service.list_tasks(status="done", q="report"), [])
        self.assertEqual([task["id"] for task in service.list_tasks(status="open", q="report")], [1])

    def test_create_persists_task(self):
        created = service.create_task({"title": "New task", "description": "Details", "priority": "medium"})
        self.assertEqual(created["id"], 3)
        self.assertEqual(created["status"], "open")
        self.assertEqual(service.get_task(3), created)

    def test_complete_persists_status_and_timestamp(self):
        result = service.complete_task(1)
        self.assertEqual(result["status"], "done")
        self.assertIsNotNone(result["completed_at"])
        saved = service.get_task(1)
        self.assertEqual(saved["status"], "done")
        self.assertEqual(saved["completed_at"], result["completed_at"])

    def test_missing_task(self):
        self.assertIsNone(service.get_task(999))
        self.assertIsNone(service.complete_task(999))

    def test_missing_data_file_is_empty(self):
        self.data_file.unlink()
        self.assertEqual(store.load_tasks(), [])
        self.assertEqual(store.next_task_id([]), 1)


if __name__ == "__main__":
    unittest.main()
