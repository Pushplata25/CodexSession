import unittest
from unittest.mock import patch

from app.service import list_tasks


class TaskSearchTests(unittest.TestCase):
    def test_search_and_status_filters(self):
        tasks = [
            {
                "id": 1,
                "title": "Launch Plan",
                "description": "Prepare release notes",
                "status": "open",
            },
            {
                "id": 2,
                "title": "Write recap",
                "description": "Summarize the LAUNCH results",
                "status": "done",
            },
            {
                "id": 3,
                "title": "Archive report",
                "description": "",
                "status": "open",
            },
        ]
        cases = [
            ({}, [1, 2, 3]),
            ({"status": "open"}, [1, 3]),
            ({"status": "done"}, [2]),
            ({"q": "launch"}, [1, 2]),
            ({"q": "LaUnCh"}, [1, 2]),
            ({"q": "AUNC"}, [1, 2]),
            ({"q": "RELEASE"}, [1]),
            ({"q": "REPORT"}, [3]),
            ({"q": "missing"}, []),
            ({"status": "open", "q": "LAUNCH"}, [1]),
            ({"status": "done", "q": "launch"}, [2]),
            ({"status": "done", "q": "archive"}, []),
        ]
        with patch("app.service.load_tasks", return_value=tasks):
            for filters, expected_ids in cases:
                with self.subTest(filters=filters):
                    self.assertEqual(
                        [task["id"] for task in list_tasks(**filters)],
                        expected_ids,
                    )


if __name__ == "__main__":
    unittest.main()
