import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.service import complete_task, get_task, list_tasks


class ListTasksTests(unittest.TestCase):
    def test_filters_by_requested_status(self):
        tasks = [
            {"id": 1, "status": "open"},
            {"id": 2, "status": "done"},
        ]
        with patch("app.service.load_tasks", return_value=tasks):
            self.assertEqual(list_tasks(status="open"), [tasks[0]])
            self.assertEqual(list_tasks(status="done"), [tasks[1]])
            self.assertEqual(list_tasks(), tasks)

    def test_searches_title_and_description_case_insensitively(self):
        tasks = [
            {"id": 1, "status": "open", "title": "Launch recap", "description": "Draft summary"},
            {"id": 2, "status": "done", "title": "Fix login", "description": "LAUNCH redirect"},
            {"id": 3, "status": "open", "title": "Plan workshop", "description": "Partner session"},
        ]
        with patch("app.service.load_tasks", return_value=tasks):
            self.assertEqual(list_tasks(q="laUNch"), tasks[:2])
            self.assertEqual(list_tasks(status="open", q="LAUNCH"), [tasks[0]])
            self.assertEqual(list_tasks(q="missing"), [])

    def test_completion_persists_to_storage(self):
        tasks = [
            {"id": 1, "status": "open", "completed_at": None},
            {"id": 2, "status": "open", "completed_at": None},
        ]
        with tempfile.TemporaryDirectory() as directory:
            data_file = Path(directory) / "tasks.json"
            data_file.write_text(json.dumps(tasks), encoding="utf-8")
            with patch("app.store.DATA_FILE", data_file):
                completed = complete_task(1)
                self.assertEqual(completed["status"], "done")
                self.assertIsNotNone(completed["completed_at"])
                self.assertEqual(get_task(1), completed)
                self.assertEqual(get_task(2), tasks[1])


if __name__ == "__main__":
    unittest.main()
