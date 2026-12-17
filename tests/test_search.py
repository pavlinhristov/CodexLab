"""Run from the repository root: python -m unittest discover -s tests -v."""

import unittest
from unittest.mock import patch

from app.service import list_tasks


class TaskSearchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tasks = [
            {"id": 1, "title": "Write Launch plan", "description": "Prepare release", "status": "open"},
            {"id": 2, "title": "Budget review", "description": "Review launch costs", "status": "done"},
            {"id": 3, "title": "Workshop", "description": "Finalize the plan", "status": "open"},
            {"id": 4, "title": "LAUNCH retrospective", "description": "Archive notes", "status": "open"},
        ]
        loader = patch("app.service.load_tasks", return_value=self.tasks)
        self.load_tasks = loader.start()
        self.addCleanup(loader.stop)

    def test_search_matches_title_substring(self) -> None:
        self.assertEqual(list_tasks(q="Launch"), [self.tasks[0]])

    def test_search_matches_description_substring(self) -> None:
        self.assertEqual(list_tasks(q="launch costs"), [self.tasks[1]])

    def test_search_is_case_sensitive(self) -> None:
        for query, expected in [
            ("Launch", [self.tasks[0]]),
            ("launch", [self.tasks[1]]),
            ("LAUNCH", [self.tasks[3]]),
            ("LaUnCh", []),
        ]:
            with self.subTest(q=query):
                self.assertEqual(list_tasks(q=query), expected)

    def test_search_combines_with_status(self) -> None:
        for status, query, expected in [
            ("open", "launch", []),
            ("done", "launch", [self.tasks[1]]),
            ("open", "plan", [self.tasks[0], self.tasks[2]]),
        ]:
            with self.subTest(status=status, q=query):
                self.assertEqual(list_tasks(status=status, q=query), expected)

    def test_omitted_query_preserves_listing_and_status_filter(self) -> None:
        self.assertEqual(list_tasks(), self.tasks)
        for status in ["open", "done"]:
            with self.subTest(status=status):
                expected = [task for task in self.tasks if task["status"] == status]
                self.assertEqual(list_tasks(status=status), expected)

    def test_unmatched_search_returns_no_tasks(self) -> None:
        self.assertEqual(list_tasks(q="not present"), [])

    def test_search_on_empty_storage_returns_no_tasks(self) -> None:
        self.load_tasks.return_value = []
        self.assertEqual(list_tasks(q="Launch"), [])

    def test_route_combines_search_and_status_enum(self) -> None:
        from app.main import read_tasks
        from app.schemas import TaskStatus

        self.assertEqual(
            read_tasks(status=TaskStatus.open, q="plan"),
            [self.tasks[0], self.tasks[2]],
        )


if __name__ == "__main__":
    unittest.main()
