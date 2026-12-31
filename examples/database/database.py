"""SQLite setup for the database example."""
from ultraf.database import Engine

engine = Engine("sqlite:///./example.db")

async def setup_database() -> None:
    connection = engine.connect()
    try:
        await connection.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, body TEXT NOT NULL DEFAULT '')")
    finally:
        await connection.close()
