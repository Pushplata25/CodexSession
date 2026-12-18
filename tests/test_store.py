import json
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from app import service, store


class StorageReliabilityTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.data_file = Path(directory.name) / "tasks.json"
        self.data_file.write_text("[]", encoding="utf-8")
        patcher = patch.object(store, "DATA_FILE", self.data_file)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_concurrent_creates_keep_every_task_and_unique_ids(self):
        start = threading.Barrier(8)
        next_id = store.next_task_id

        def slow_next_id(tasks):
            result = next_id(tasks)
            time.sleep(0.02)  # Allow overlapping requests after reading storage.
            return result

        def create(number):
            start.wait(timeout=5)
            return service.create_task(
                {"title": f"Task {number}", "description": "", "priority": "medium"}
            )

        with patch("app.service.next_task_id", side_effect=slow_next_id):
            with ThreadPoolExecutor(max_workers=8) as executor:
                created = list(executor.map(create, range(8)))

        self.assertEqual(len({task["id"] for task in created}), 8)
        self.assertEqual(len(store.load_tasks()), 8)
        self.assertEqual(
            {task["title"] for task in store.load_tasks()},
            {task["title"] for task in created},
        )

    def test_failed_save_preserves_existing_json(self):
        before = self.data_file.read_bytes()

        def fail_during_write(tasks, handle, **kwargs):
            handle.write('[{"id":')
            raise OSError("Simulated interrupted write")

        with patch("app.store.json.dump", side_effect=fail_during_write):
            with self.assertRaises(OSError):
                store.save_tasks([{"id": 1}])

        self.assertEqual(self.data_file.read_bytes(), before)
        self.assertEqual(list(self.data_file.parent.iterdir()), [self.data_file])

    def test_first_save_creates_missing_data_directory(self):
        missing_file = self.data_file.parent / "data" / "tasks.json"
        with patch.object(store, "DATA_FILE", missing_file):
            self.assertEqual(store.load_tasks(), [])
            store.save_tasks([{"id": 1}])
            self.assertEqual(store.load_tasks(), [{"id": 1}])

    def test_read_during_save_sees_complete_json(self):
        dump = json.dump
        observed = []

        def inspect_during_write(tasks, handle, **kwargs):
            handle.write("[")
            handle.flush()
            observed.append(store.load_tasks())
            handle.seek(0)
            handle.truncate()
            dump(tasks, handle, **kwargs)

        with patch("app.store.json.dump", side_effect=inspect_during_write):
            store.save_tasks([{"id": 1}])

        self.assertEqual(observed, [[]])
        self.assertEqual(store.load_tasks(), [{"id": 1}])


if __name__ == "__main__":
    unittest.main()
