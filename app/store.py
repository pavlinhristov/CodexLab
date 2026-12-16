import json
import errno
import os
import threading
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any


DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "tasks.json"
_thread_lock = threading.Lock()


@contextmanager
def task_transaction():
    """Serialize read-modify-write operations across threads and processes."""
    lock_path = DATA_FILE.with_suffix(DATA_FILE.suffix + ".lock")
    with _thread_lock, lock_path.open("a+b") as lock_file:
        if os.name == "nt":
            import msvcrt
            while True:
                try:
                    lock_file.seek(0)
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as error:
                    if error.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                        raise
                    time.sleep(0.05)
        else:
            import fcntl
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def load_tasks() -> list[dict[str, Any]]:
    """Read all task records from the local JSON data file."""
    if not DATA_FILE.exists():
        return []

    with DATA_FILE.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_tasks(tasks: list[dict[str, Any]]) -> None:
    """Atomically replace task data so readers see a complete snapshot."""
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=DATA_FILE.parent, delete=False) as handle:
            temporary_path = Path(handle.name)
            json.dump(tasks, handle, indent=2)
        if DATA_FILE.exists():
            os.chmod(temporary_path, DATA_FILE.stat().st_mode)
        os.replace(temporary_path, DATA_FILE)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def next_task_id(tasks: list[dict[str, Any]]) -> int:
    """Generate the next numeric ID based on the existing records."""
    return max((task["id"] for task in tasks), default=0) + 1
