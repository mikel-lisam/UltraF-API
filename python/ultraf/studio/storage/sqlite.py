"""SQLite-backed Studio repository."""
import contextlib
import json
import sqlite3
import threading
import uuid
from pathlib import Path

from ..storage.quotas import StorageQuota
from ..storage.retention import RetentionPolicy
from .schema import SCHEMA

_VALID_TABLES = {"collections", "environments", "requests", "tests"}


class StudioStore:
    """SQLite repository with lock-protected access and bounded growth.

    A single connection is shared across threads (Studio execution can run in
    worker threads), so every operation is serialized with a lock and the
    connection is configured with a busy timeout.  File-backed databases use
    WAL journaling for safer concurrent reads.
    """

    def __init__(
        self,
        path: str | Path = ":memory:",
        *,
        max_history: int | None = None,
        max_items: int | None = None,
        max_bytes: int | None = None,
    ) -> None:
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = self._connect()
        self._lock = threading.RLock()
        self.retention = RetentionPolicy(
            max_history=max_history if max_history is not None else 1000
        )
        self.quota = StorageQuota(
            max_items=max_items if max_items is not None else 10000,
            max_bytes=max_bytes if max_bytes is not None else 100 * 1024 * 1024,
        )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, check_same_thread=False, timeout=5.0)
        connection.row_factory = sqlite3.Row
        if self.path != ":memory:":
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA synchronous=NORMAL")
        connection.executescript(SCHEMA)
        connection.commit()
        return connection

    def reopen(self) -> None:
        """Close and reopen the connection (used after a backup restore)."""
        with self._lock:
            previous = self.connection
            self.connection = self._connect()
            previous.close()

    # -- internals ---------------------------------------------------------
    def _check_table(self, table: str) -> None:
        if table not in _VALID_TABLES:
            raise ValueError("Invalid Studio table")

    def _count_and_size(self) -> tuple[int, int]:
        total_items = 0
        total_bytes = 0
        # Table names are internal constants, so they are safe to interpolate.
        for table in _VALID_TABLES:
            row = self.connection.execute(
                f"SELECT COUNT(*) AS count, COALESCE(SUM(LENGTH(data)), 0) AS size FROM {table}"
            ).fetchone()
            total_items += int(row["count"])
            total_bytes += int(row["size"])
        return total_items, total_bytes

    def _save(self, table: str, item_id: str, data: dict) -> dict:
        self._check_table(table)
        payload = json.dumps(data)
        with self._lock:
            item_count, byte_count = self._count_and_size()
            self.quota.check(item_count + 1, byte_count + len(payload))
            self.connection.execute(
                f"INSERT INTO {table}(id, name, data) VALUES (?, ?, ?) ON CONFLICT(id) DO UPDATE SET name=excluded.name, data=excluded.data, updated_at=CURRENT_TIMESTAMP"
                if table != "requests" else
                "INSERT INTO requests(id, collection_id, data) VALUES (?, ?, ?) ON CONFLICT(id) DO UPDATE SET collection_id=excluded.collection_id, data=excluded.data, updated_at=CURRENT_TIMESTAMP",
                (item_id, data.get("name", data.get("collection_id", "")), payload),
            )
            self.connection.commit()
        return data

    def _get(self, table: str, item_id: str) -> dict | None:
        self._check_table(table)
        with self._lock:
            row = self.connection.execute(f"SELECT data FROM {table} WHERE id = ?", (item_id,)).fetchone()
        return json.loads(row["data"]) if row else None

    def _list(self, table: str) -> list[dict]:
        self._check_table(table)
        with self._lock:
            rows = self.connection.execute(f"SELECT data FROM {table} ORDER BY rowid").fetchall()
        return [json.loads(row["data"]) for row in rows]

    def _delete(self, table: str, item_id: str) -> bool:
        self._check_table(table)
        with self._lock:
            cursor = self.connection.execute(f"DELETE FROM {table} WHERE id = ?", (item_id,))
            self.connection.commit()
        return cursor.rowcount > 0

    # -- collections -------------------------------------------------------
    def save_collection(self, data: dict) -> dict:
        data = dict(data)
        data.setdefault("id", uuid.uuid4().hex)
        return self._save("collections", data["id"], data)

    def get_collection(self, item_id: str):
        return self._get("collections", item_id)

    def list_collections(self):
        return self._list("collections")

    def delete_collection(self, item_id: str):
        return self._delete("collections", item_id)

    # -- environments -----------------------------------------------------
    def save_environment(self, data: dict) -> dict:
        data = dict(data)
        data.setdefault("id", uuid.uuid4().hex)
        return self._save("environments", data["id"], data)

    def get_environment(self, item_id: str):
        return self._get("environments", item_id)

    def list_environments(self):
        return self._list("environments")

    def delete_environment(self, item_id: str):
        return self._delete("environments", item_id)

    # -- saved requests ---------------------------------------------------
    def save_request(self, data: dict) -> dict:
        data = dict(data)
        data.setdefault("id", uuid.uuid4().hex)
        return self._save("requests", data["id"], data)

    def get_request(self, item_id: str):
        return self._get("requests", item_id)

    def list_requests(self, collection_id: str | None = None):
        values = self._list("requests")
        return [v for v in values if collection_id is None or v.get("collection_id") == collection_id]

    def delete_request(self, item_id: str):
        return self._delete("requests", item_id)

    # -- tests ------------------------------------------------------------
    def save_test(self, data: dict) -> dict:
        data = dict(data)
        data.setdefault("id", uuid.uuid4().hex)
        data.setdefault("name", "Untitled test")
        return self._save("tests", data["id"], data)

    def get_test(self, item_id: str):
        return self._get("tests", item_id)

    def list_tests(self):
        return self._list("tests")

    def delete_test(self, item_id: str):
        return self._delete("tests", item_id)

    # -- history ----------------------------------------------------------
    def add_history(self, data: dict) -> int:
        with self._lock:
            cursor = self.connection.execute("INSERT INTO history(data) VALUES (?)", (json.dumps(data),))
            self.connection.commit()
            self._enforce_retention()
        return int(cursor.lastrowid or 0)

    def _enforce_retention(self) -> None:
        """Trim history to the configured maximum inside the write lock."""
        cutoff = self.retention.cutoff().strftime("%Y-%m-%d %H:%M:%S")
        # Remove entries older than the retention window, then cap the count.
        self.connection.execute("DELETE FROM history WHERE created_at < ?", (cutoff,))
        row = self.connection.execute("SELECT COUNT(*) AS count FROM history").fetchone()
        if row["count"] <= self.retention.max_history:
            self.connection.commit()
            return
        self.connection.execute(
            "DELETE FROM history WHERE id NOT IN (SELECT id FROM history ORDER BY id DESC LIMIT ?)",
            (self.retention.max_history,),
        )
        self.connection.commit()

    def list_history(self, limit: int = 100) -> list[dict]:
        limit = max(1, min(int(limit), 1000))
        with self._lock:
            rows = self.connection.execute(
                "SELECT id, created_at, data FROM history ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        entries: list[dict] = []
        for row in rows:
            payload = json.loads(row["data"])
            if not isinstance(payload, dict):
                payload = {"value": payload}
            # Merge row metadata with the stored payload so one shape serves
            # both execution-history consumers (status_code/body/...) and
            # activity consumers (action/resource/actor/created_at).
            entry = dict(payload)
            entry.setdefault("action", payload.get("action", "execute"))
            entry.setdefault(
                "resource",
                payload.get("resource", payload.get("url", "")),
            )
            entry.setdefault("actor", payload.get("actor", "studio"))
            entry.setdefault("kind", payload.get("kind", "execution"))
            entry["id"] = row["id"]
            entry["created_at"] = row["created_at"]
            entries.append(entry)
        return entries

    # -- test runs ---------------------------------------------------------
    def add_test_run(self, data: dict) -> int:
        payload = json.dumps(data)
        with self._lock:
            cursor = self.connection.execute(
                "INSERT INTO test_runs(name, passed, error, data) VALUES (?, ?, ?, ?)",
                (
                    str(data.get("name", "test")),
                    1 if data.get("passed") else 0,
                    data.get("error"),
                    payload,
                ),
            )
            self.connection.commit()
            self.connection.execute(
                "DELETE FROM test_runs WHERE id NOT IN "
                "(SELECT id FROM test_runs ORDER BY id DESC LIMIT 500)"
            )
            self.connection.commit()
        return int(cursor.lastrowid or 0)

    def list_test_runs(self, limit: int = 100) -> list[dict]:
        limit = max(1, min(int(limit), 1000))
        with self._lock:
            rows = self.connection.execute(
                "SELECT id, created_at, data FROM test_runs ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        runs: list[dict] = []
        for row in rows:
            entry = json.loads(row["data"])
            if not isinstance(entry, dict):
                entry = {"value": entry}
            entry["id"] = row["id"]
            entry["created_at"] = row["created_at"]
            runs.append(entry)
        return runs

    def close(self) -> None:
        with self._lock, contextlib.suppress(sqlite3.Error):
            self.connection.close()
