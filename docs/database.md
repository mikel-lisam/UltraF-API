# Database

The built-in SQLite engine provides async-friendly connections, queries, transactions, pools, schemas, and migrations.

```python
from ultraf.database import Engine

engine = Engine("sqlite:///./app.db")
connection = engine.connect()
await connection.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, body TEXT)")
```

Optional SQLAlchemy, PostgreSQL, asyncpg, and MySQL integrations are import-safe when their packages are not installed.
