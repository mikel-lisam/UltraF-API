"""SQLite-backed Studio repository."""
import json
import sqlite3
import uuid
from pathlib import Path
from .schema import SCHEMA

class StudioStore:
    def __init__(self, path: str | Path = ":memory:") -> None:
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(SCHEMA)
        self.connection.commit()

    def _save(self, table: str, item_id: str, data: dict) -> dict:
        if table not in {"collections", "environments", "requests", "tests"}:
            raise ValueError("Invalid Studio table")
        self.connection.execute(
            f"INSERT INTO {table}(id, name, data) VALUES (?, ?, ?) ON CONFLICT(id) DO UPDATE SET name=excluded.name, data=excluded.data, updated_at=CURRENT_TIMESTAMP"
            if table != "requests" else
            "INSERT INTO requests(id, collection_id, data) VALUES (?, ?, ?) ON CONFLICT(id) DO UPDATE SET collection_id=excluded.collection_id, data=excluded.data, updated_at=CURRENT_TIMESTAMP",
            (item_id, data.get("name", data.get("collection_id", "")), json.dumps(data)))
        self.connection.commit()
        return data

    def _get(self, table: str, item_id: str) -> dict | None:
        if table not in {"collections", "environments", "requests", "tests"}:
            raise ValueError("Invalid Studio table")
        row = self.connection.execute(f"SELECT data FROM {table} WHERE id = ?", (item_id,)).fetchone()
        return json.loads(row["data"]) if row else None

    def _list(self, table: str) -> list[dict]:
        if table not in {"collections", "environments", "requests", "tests"}:
            raise ValueError("Invalid Studio table")
        return [json.loads(row["data"]) for row in self.connection.execute(f"SELECT data FROM {table} ORDER BY rowid")]

    def _delete(self, table: str, item_id: str) -> bool:
        if table not in {"collections", "environments", "requests", "tests"}:
            raise ValueError("Invalid Studio table")
        cursor = self.connection.execute(f"DELETE FROM {table} WHERE id = ?", (item_id,))
        self.connection.commit()
        return cursor.rowcount > 0

    def save_collection(self, data: dict) -> dict:
        data = dict(data); data.setdefault("id", uuid.uuid4().hex); return self._save("collections", data["id"], data)
    def get_collection(self, item_id: str): return self._get("collections", item_id)
    def list_collections(self): return self._list("collections")
    def delete_collection(self, item_id: str): return self._delete("collections", item_id)
    def save_environment(self, data: dict) -> dict:
        data = dict(data); data.setdefault("id", uuid.uuid4().hex); return self._save("environments", data["id"], data)
    def get_environment(self, item_id: str): return self._get("environments", item_id)
    def list_environments(self): return self._list("environments")
    def delete_environment(self, item_id: str): return self._delete("environments", item_id)
    def save_request(self, data: dict) -> dict:
        data = dict(data); data.setdefault("id", uuid.uuid4().hex); return self._save("requests", data["id"], data)
    def get_request(self, item_id: str): return self._get("requests", item_id)
    def list_requests(self, collection_id: str | None = None):
        values = self._list("requests")
        return [v for v in values if collection_id is None or v.get("collection_id") == collection_id]
    def delete_request(self, item_id: str): return self._delete("requests", item_id)
    def save_test(self, data: dict) -> dict:
        data = dict(data); data.setdefault("id", uuid.uuid4().hex); data.setdefault("name", "Untitled test"); return self._save("tests", data["id"], data)
    def get_test(self, item_id: str): return self._get("tests", item_id)
    def list_tests(self): return self._list("tests")
    def delete_test(self, item_id: str): return self._delete("tests", item_id)
    def add_history(self, data: dict) -> int:
        cursor = self.connection.execute("INSERT INTO history(data) VALUES (?)", (json.dumps(data),))
        self.connection.commit(); return int(cursor.lastrowid or 0)
    def list_history(self, limit: int = 100) -> list[dict]:
        return [json.loads(row["data"]) for row in self.connection.execute("SELECT data FROM history ORDER BY id DESC LIMIT ?", (limit,))]
    def close(self) -> None:
        self.connection.close()
