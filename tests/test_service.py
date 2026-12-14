import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from app import service, store
from app.schemas import TaskStatus


class TaskServiceTests(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.data_file = Path(temporary_directory.name) / "tasks.json"
        self.tasks = [
            {
                "id": 1,
                "title": "Write launch recap",
                "description": "Share the release notes.",
                "status": "open",
                "priority": "high",
                "created_at": "2026-02-25T16:00:00+00:00",
                "completed_at": None,
            },
            {
                "id": 2,
                "title": "Plan workshop",
                "description": "Summarize the launch results.",
                "status": "done",
                "priority": "medium",
                "created_at": "2026-02-25T16:00:00+00:00",
                "completed_at": "2026-02-26T16:00:00+00:00",
            },
            {
                "id": 3,
                "title": "Archive report",
                "description": "Prepare the planning handout.",
                "status": "open",
                "priority": "low",
                "created_at": "2026-02-25T16:00:00+00:00",
                "completed_at": None,
            },
        ]
        self.data_file.write_text(json.dumps(self.tasks), encoding="utf-8")
        data_file_patch = patch.object(store, "DATA_FILE", self.data_file)
        data_file_patch.start()
        self.addCleanup(data_file_patch.stop)

    def test_omitting_filters_returns_all_tasks(self):
        self.assertEqual(service.list_tasks(), self.tasks)

    def test_status_filters_open_and_done_tasks(self):
        for status, expected_ids in (("open", [1, 3]), ("done", [2])):
            with self.subTest(status=status):
                self.assertEqual(
                    [task["id"] for task in service.list_tasks(status=status)],
                    expected_ids,
                )

    def test_status_accepts_the_enum_passed_by_the_route(self):
        self.assertEqual(
            [task["id"] for task in service.list_tasks(status=TaskStatus.open)],
            [1, 3],
        )

    def test_search_matches_title_substrings_without_case_sensitivity(self):
        self.assertEqual(service.list_tasks(q="ITE LAUn"), [self.tasks[0]])

    def test_search_matches_description_substrings_without_case_sensitivity(self):
        self.assertEqual(service.list_tasks(q="LAUNCH RESULTS"), [self.tasks[1]])

    def test_search_matches_either_title_or_description(self):
        self.assertEqual(service.list_tasks(q="LaUnCh"), self.tasks[:2])

    def test_search_combines_with_status(self):
        for status, query, expected_ids in (
            ("open", "launch", [1]),
            ("done", "LAUNCH", [2]),
            ("open", "plan", [3]),
            ("done", "plan", [2]),
        ):
            with self.subTest(status=status, query=query):
                self.assertEqual(
                    [task["id"] for task in service.list_tasks(status=status, q=query)],
                    expected_ids,
                )

    def test_unmatched_search_returns_no_tasks(self):
        self.assertEqual(service.list_tasks(q="no matching phrase"), [])

    def test_completing_a_task_persists_status_and_timestamp(self):
        completed = service.complete_task(1)
        self.assertIsNotNone(completed)
        self.assertEqual(completed["status"], "done")
        self.assertIsNotNone(datetime.fromisoformat(completed["completed_at"]).tzinfo)
        stored_tasks = json.loads(self.data_file.read_text(encoding="utf-8"))
        self.assertEqual(stored_tasks[0], completed)
        self.assertEqual(service.get_task(1), completed)
        self.assertEqual(stored_tasks[1:], self.tasks[1:])

    def test_completing_a_missing_task_leaves_storage_unchanged(self):
        original_data = self.data_file.read_bytes()
        self.assertIsNone(service.complete_task(999))
        self.assertEqual(self.data_file.read_bytes(), original_data)


if __name__ == "__main__":
    unittest.main()
