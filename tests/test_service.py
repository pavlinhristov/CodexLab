from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from app.service import complete_task, get_task, list_tasks
from app.store import save_tasks


class TaskStatusFilterTests(TestCase):
    def test_list_tasks_filters_by_optional_status(self) -> None:
        tasks = [
            {"id": 1, "status": "open"},
            {"id": 2, "status": "done"},
            {"id": 3, "status": "open"},
        ]
        cases = (("open", [1, 3]), ("done", [2]), (None, [1, 2, 3]))

        with patch("app.service.load_tasks", return_value=tasks):
            for status, expected_ids in cases:
                with self.subTest(status=status):
                    actual_ids = [task["id"] for task in list_tasks(status=status)]
                    self.assertEqual(actual_ids, expected_ids)


class TaskSearchTests(TestCase):
    def test_substring_search_in_title_or_description_with_optional_status(self) -> None:
        tasks = [
            {"id": 1, "status": "open", "title": "Launch notes", "description": ""},
            {"id": 2, "status": "done", "title": "Draft memo", "description": "PreLAUNCH review"},
            {"id": 3, "status": "open", "title": "Book room", "description": "Team meeting"},
        ]
        cases = (
            ("aUnC", None, [1, 2]),
            ("aUnC", "open", [1]),
            ("aUnC", "done", [2]),
            ("memo pre", None, []),
        )

        with patch("app.service.load_tasks", return_value=tasks):
            for query, status, expected_ids in cases:
                with self.subTest(q=query, status=status):
                    matches = list_tasks(q=query, status=status)
                    self.assertEqual([task["id"] for task in matches], expected_ids)


class TaskCompletionTests(TestCase):
    def test_completion_persists_across_reads(self) -> None:
        with TemporaryDirectory() as directory, patch(
            "app.store.DATA_FILE", Path(directory) / "tasks.json"
        ):
            save_tasks([{"id": 3, "status": "open", "completed_at": None}])
            completed = complete_task(3)
            reloaded = get_task(3)

        self.assertIsNotNone(reloaded)
        self.assertEqual(reloaded["status"], "done")
        self.assertIsNotNone(reloaded["completed_at"])
        self.assertEqual(reloaded, completed)
