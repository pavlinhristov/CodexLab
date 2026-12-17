"""Run from the repository root: python -m unittest discover -s tests -v."""

import unittest
from unittest.mock import patch

from app.service import list_tasks


class StatusFilterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tasks = [
            {"id": 1, "status": "open"},
            {"id": 2, "status": "done"},
            {"id": 3, "status": "open"},
            {"id": 4, "status": "open"},
        ]
        loader = patch("app.service.load_tasks", return_value=self.tasks)
        self.load_tasks = loader.start()
        self.addCleanup(loader.stop)

    def test_open_filter_returns_only_three_open_tasks(self) -> None:
        self.assertEqual(
            list_tasks(status="open"),
            [self.tasks[0], self.tasks[2], self.tasks[3]],
        )


    def test_done_filter_returns_only_completed_tasks(self) -> None:
        self.assertEqual(list_tasks(status="done"), [self.tasks[1]])

    def test_no_filter_returns_all_tasks(self) -> None:
        self.assertEqual(list_tasks(), self.tasks)

    def test_empty_storage_returns_no_tasks(self) -> None:
        self.load_tasks.return_value = []
        self.assertEqual(list_tasks(status="open"), [])

    def test_filter_with_no_matches_returns_no_tasks(self) -> None:
        self.load_tasks.return_value = [self.tasks[1]]
        self.assertEqual(list_tasks(status="open"), [])

    def test_route_accepts_status_enum(self) -> None:
        from app.main import read_tasks
        from app.schemas import TaskStatus

        for status in TaskStatus:
            with self.subTest(status=status):
                expected = [task for task in self.tasks if task["status"] == status.value]
                self.assertEqual(read_tasks(status=status, q=None), expected)


if __name__ == "__main__":
    unittest.main()
