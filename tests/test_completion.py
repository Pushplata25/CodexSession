import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from app import service, store


class CompletionPersistenceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.data_file = Path(directory.name) / "tasks.json"
        self.tasks = [
            {
                "id": task_id,
                "title": f"Task {task_id}",
                "description": "",
                "status": "open",
                "priority": "medium",
                "created_at": "2026-01-01T00:00:00+00:00",
                "completed_at": None,
            }
            for task_id in (1, 2)
        ]
        self.data_file.write_text(json.dumps(self.tasks), encoding="utf-8")
        patcher = patch.object(store, "DATA_FILE", self.data_file)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_completion_survives_subsequent_reads(self):
        completed = service.complete_task(1)

        self.assertEqual(completed["status"], "done")
        self.assertIsNotNone(datetime.fromisoformat(completed["completed_at"]).tzinfo)
        self.assertEqual(service.get_task(1), completed)
        persisted = json.loads(self.data_file.read_text(encoding="utf-8"))
        self.assertEqual(persisted[0], completed)
        self.assertEqual(persisted[1], self.tasks[1])

    def test_missing_task_does_not_modify_storage(self):
        before = self.data_file.read_bytes()

        self.assertIsNone(service.complete_task(999))
        self.assertEqual(self.data_file.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
