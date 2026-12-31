# Database

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

UltraF provides a database abstraction layer that works with SQLite, PostgreSQL, MySQL, and async
drivers. It handles connections, pooling, migrations, transactions, and query building — so you
can work with databases without writing boilerplate connection management.

## Table of Contents

- [Database Overview](#database-overview)
- [Engines and Drivers](#engines-and-drivers)
- [Creating an Engine](#creating-an-engine)
- [Connections and Pooling](#connections-and-pooling)
- [Query Builder](#query-builder)
- [Schema and Models](#schema-and-models)
- [Migrations](#migrations)
- [Transactions](#transactions)
- [Integrations](#integrations)

## Database Overview

The database layer is organized into:

| Component | Purpose |
| --- | --- |
| **Engine** | Creates and manages connections to a specific database |
| **Connection** | A single database connection (sync or async) |
| **Pool** | Reuses connections for performance |
| **Query builder** | Constructs SQL queries programmatically |
| **Schema** | Defines table structures and relationships |
| **Migrations** | Version-controlled database schema changes |
| **Transactions** | Atomic units of work with commit/rollback |

## Engines and Drivers

UltraF supports multiple database engines through pluggable drivers:

| Engine | Driver module | Sync | Async |
| --- | --- | --- | --- |
| **SQLite** | `ultraf.database.integrations.sqlite` | ✅ | ✅ |
| **PostgreSQL** | `ultraf.database.integrations.psycopg` | ✅ | ✅ |
| **PostgreSQL (async)** | `ultraf.database.integrations.asyncpg` | — | ✅ |
| **MySQL** | `ultraf.database.integrations.mysql` | ✅ | — |
| **SQLAlchemy** | `ultraf.database.integrations.sqlalchemy` | ✅ | ✅ |

## Creating an Engine

```python
from ultraf.database.engine import DatabaseEngine

# SQLite (built-in, no external dependencies)
engine = DatabaseEngine("sqlite:///app.db")

# PostgreSQL
engine = DatabaseEngine("postgresql://user:password@localhost:5432/mydb")

# PostgreSQL async
engine = DatabaseEngine("postgresql+async://user:password@localhost:5432/mydb")

# MySQL
engine = DatabaseEngine("mysql://user:password@localhost:3306/mydb")
```

### Engine configuration

```python
engine = DatabaseEngine(
    url="sqlite:///app.db",
    pool_size=5,              # Number of connections in the pool
    max_overflow=10,          # Additional connections under load
    pool_recycle=3600,        # Recycle connections after 1 hour
    echo=False,               # Log SQL queries (for debugging)
)
```

## Connections and Pooling

The engine manages a **connection pool** that reuses connections for performance:

```python
# Get a connection from the pool
with engine.connect() as conn:
    result = conn.execute("SELECT * FROM users")
    users = result.fetchall()

# The connection is automatically returned to the pool
```

### Async connections

```python
async with engine.connect() as conn:
    result = await conn.execute("SELECT * FROM users")
    users = await result.fetchall()
```

### Direct connection access

```python
conn = engine.connection()
try:
    conn.execute("INSERT INTO users (name) VALUES (?)", ("Alice",))
    conn.commit()
finally:
    conn.close()
```

## Query Builder

The query builder constructs SQL safely without string concatenation:

```python
from ultraf.database.query import Query

q = Query("users")
q.where("active", True)
q.where("age", ">=", 18)
q.order_by("created_at", "desc")
q.limit(10)

# → SELECT * FROM users WHERE active = ? AND age >= ? ORDER BY created_at DESC LIMIT 10
sql, params = q.build()
```

### Select with joins

```python
q = Query("users", "u")
q.join("orders", "o", "u.id", "=", "o.user_id")
q.select("u.name", "o.total")
q.where("o.total", ">", 100)

sql, params = q.build()
# → SELECT u.name, o.total FROM users u JOIN orders o ON u.id = o.user_id WHERE o.total > ?
```

### Insert and update

```python
# Insert
q = Query("users")
q.insert({"name": "Alice", "email": "alice@example.com"})
sql, params = q.build()
# → INSERT INTO users (name, email) VALUES (?, ?)

# Update
q = Query("users")
q.update({"email": "new@example.com"})
q.where("id", 1)
sql, params = q.build()
# → UPDATE users SET email = ? WHERE id = ?
```

## Schema and Models

Define your database schema with the schema module:

```python
from ultraf.database.schema import Table, Column

users = Table(
    "users",
    Column("id", "INTEGER", primary_key=True, autoincrement=True),
    Column("name", "VARCHAR(100)", nullable=False),
    Column("email", "VARCHAR(255)", unique=True, nullable=False),
    Column("created_at", "TIMESTAMP", default="CURRENT_TIMESTAMP"),
)
```

### Creating tables

```python
engine.create_tables(users)
# Executes the CREATE TABLE statement
```

## Migrations

Migrations manage version-controlled schema changes:

```python
from ultraf.database.migrations import MigrationRunner

runner = MigrationRunner(engine)

# Apply all pending migrations
runner.migrate()

# Create a new migration
runner.create_migration("add_users_table")
```

### Migration structure

Migrations are Python files that define `upgrade()` and `downgrade()` functions:

```python
# migrations/001_add_users_table.py
def upgrade(engine):
    engine.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(255) UNIQUE NOT NULL
        )
    """)

def downgrade(engine):
    engine.execute("DROP TABLE users")
```

## Transactions

Transactions ensure atomicity — all operations succeed or none do:

```python
with engine.transaction() as tx:
    tx.execute("INSERT INTO users (name) VALUES (?)", ("Alice",))
    tx.execute("UPDATE accounts SET balance = balance - 100 WHERE id = ?", (1,))
    # Both execute on commit; if either fails, both are rolled back
```

### Async transactions

```python
async with engine.transaction() as tx:
    await tx.execute("INSERT INTO users (name) VALUES (?)", ("Alice",))
    await tx.execute("UPDATE accounts SET balance = balance - 100 WHERE id = ?", (1,))
```

### Manual transaction control

```python
conn = engine.connection()
try:
    conn.execute("INSERT INTO users (name) VALUES (?)", ("Alice",))
    conn.execute("UPDATE accounts SET balance = balance - 100 WHERE id = ?", (1,))
    conn.commit()
except Exception:
    conn.rollback()
    raise
finally:
    conn.close()
```

## Integrations

### SQLAlchemy

For existing SQLAlchemy projects, UltraF provides a compatibility layer:

```python
from ultraf.database.integrations.sqlalchemy import SQLAlchemyIntegration

sa_engine = create_engine("postgresql://user:pass@localhost/mydb")
integration = SQLAlchemyIntegration(sa_engine)
# Use the engine through UltraF's query builder or directly
```

### Pydantic models with databases

Combine database records with UltraF models:

```python
@dataclass
class UserRecord:
    id: int
    name: str
    email: str

@app.get("/users/{user_id}")
async def get_user(user_id: int, db: DatabaseEngine = inject(get_db)):
    with db.connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        return {"error": "Not found"}, 404
    return UserRecord(**dict(row)).model_dump()
```

## Summary

- UltraF supports SQLite, PostgreSQL, MySQL, and async drivers
- Create an engine with a database URL string
- Connection pooling is built-in — use `engine.connect()` as a context manager
- The query builder constructs SQL safely with parameterized queries
- Define schemas with `Table` and `Column`
- Manage schema changes with the migration runner
- Use transactions for atomic multi-step operations
- SQLAlchemy integration available for existing projects

See [Configuration](configuration.md) for database URL configuration, and [Background Tasks](background-tasks.md) for async database operations in workers.
