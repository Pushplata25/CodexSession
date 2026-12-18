import json
import os
import tempfile
from pathlib import Path
from threading import RLock
from typing import Any


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "tasks.json"
# Serialize reads and complete read-modify-write operations in this process.
TASK_LOCK = RLock()


def load_tasks() -> list[dict[str, Any]]:
    """Read all task records from the local JSON data file."""
    with TASK_LOCK:
        if not DATA_FILE.exists():
            return []

        with DATA_FILE.open("r", encoding="utf-8") as handle:
            return json.load(handle)


def save_tasks(tasks: list[dict[str, Any]]) -> None:
    """Replace stored tasks only after the new JSON has been fully written."""
    with TASK_LOCK:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=DATA_FILE.parent,
                prefix=".tasks-", suffix=".tmp", delete=False,
            ) as handle:
                temporary_path = Path(handle.name)
                json.dump(tasks, handle, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary_path, DATA_FILE)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)


def next_task_id(tasks: list[dict[str, Any]]) -> int:
    """Generate the next numeric ID based on the existing records."""
    return max((task["id"] for task in tasks), default=0) + 1
