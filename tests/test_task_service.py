import unittest
from unittest.mock import patch

from app.service import list_tasks


TASKS = [
    {
        "id": 1,
        "title": "Write launch recap",
        "description": "Draft a short internal summary of the product launch.",
        "status": "open",
    },
    {
        "id": 2,
        "title": "Fix login redirect",
        "description": "Resolve the redirect loop after the OAuth callback.",
        "status": "done",
    },
    {
        "id": 3,
        "title": "Plan workshop agenda",
        "description": "Outline topics for the partner onboarding session.",
        "status": "open",
    },
]


class ListTasksTests(unittest.TestCase):
    def test_without_query_preserves_existing_list(self):
        with patch("app.service.load_tasks", return_value=TASKS):
            self.assertEqual(list_tasks(), TASKS)

    def test_search_is_case_insensitive_across_title_and_description(self):
        with patch("app.service.load_tasks", return_value=TASKS):
            self.assertEqual([task["id"] for task in list_tasks(q="LAUNCH")], [1])
            self.assertEqual([task["id"] for task in list_tasks(q="oauth")], [2])

    def test_search_supports_combined_status_filter(self):
        with patch("app.service.load_tasks", return_value=TASKS):
            self.assertEqual(
                [task["id"] for task in list_tasks(status="open", q="plan")],
                [3],
            )


if __name__ == "__main__":
    unittest.main()
