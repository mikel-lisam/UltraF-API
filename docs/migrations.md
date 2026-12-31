# Migrations

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Database migrations evolve your database schema over time with versioned, repeatable SQL scripts.
UltraF's built-in migration system tracks applied versions and runs each migration exactly once,
in order, within a transaction.

## Table of Contents

- [Migration Overview](#migration-overview)
- [Migration Files](#migration-files)
- [Writing Migrations](#writing-migrations)
- [Applying Migrations](#applying-migrations)
- [Checking Status](#checking-status)
- [The Migrations Table](#the-migrations-table)
- [Database Discovery](#database-discovery)
- [Best Practices](#best-practices)

## Migration Overview

The migration system:

- Runs **versioned SQL files** in order
- Records each applied version in the `ultraf_migrations` table
- Runs **each migration only once**
- Wraps multi-statement scripts in a **transaction**
- Is driven by the CLI: `ultraf database migrate`

```
migrations/
├── 001_create_users.sql
├── 002_add_user_indexes.sql
└── 003_create_posts.sql
```

## Migration Files

Create versioned SQL files in a migrations directory:

```text
migrations/
  001_create_items.sql
  002_add_indexes.sql
  003_create_orders.sql
```

### Naming convention

| Component | Convention |
| --- | --- |
| **Prefix** | Numeric, zero-padded (`001`, `002`, `003`) |
| **Delimiter** | Underscore (`001_create_users.sql`) |
| **Extension** | `.sql` |

The numeric prefix determines execution order. Each file represents one migration version.

## Writing Migrations

### Creating a table

```sql
-- migrations/001_create_users.sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
```

### Adding an index

```sql
-- migrations/002_add_user_indexes.sql
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_created_at ON users(created_at);
```

### Multi-statement migrations

Multi-statement SQL scripts run in a transaction — if any statement fails, the entire migration is
rolled back:

```sql
-- migrations/003_create_posts.sql
CREATE TABLE posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_posts_user_id ON posts(user_id);

-- Add a column to the users table
ALTER TABLE users ADD COLUMN bio TEXT;
```

### Destructive migrations

For destructive changes (dropping tables, columns), always back up data first. See
[Best Practices](#best-practices).

## Applying Migrations

Apply migrations through the CLI, pointing at an application location:

```bash
ultraf database migrate main:app --directory migrations
```

The command:

1. Connects to the database
2. Creates the `ultraf_migrations` table if it doesn't exist
3. Reads applied versions
4. Applies unapplied migrations in order
5. Records each applied version

### Running migrations in production

Run migrations as a **separate deployment step**, not concurrently in every web worker:

```bash
# In CI or a deployment step
ultraf database migrate main:app --directory migrations
```

## Checking Status

Check which migrations have been applied:

```bash
ultraf database status main:app --directory migrations
```

The status command shows:

| Migration | Status |
| --- | --- |
| `001_create_users.sql` | applied |
| `002_add_user_indexes.sql` | applied |
| `003_create_posts.sql` | pending |

## The Migrations Table

The `ultraf_migrations` table records applied migrations:

```sql
CREATE TABLE IF NOT EXISTS ultraf_migrations (
    version TEXT PRIMARY KEY,
    applied_at TEXT NOT NULL
);
```

Each applied migration inserts a row:

```sql
INSERT INTO ultraf_migrations (version, applied_at) VALUES ('001_create_users.sql', datetime('now'));
```

This ensures each version is applied only once, even if the command is re-run.

## Database Discovery

The CLI needs to find the database to migrate. It resolves the database in this order:

1. **`app.database`** — an engine exposed as an attribute on the app
2. **`app.state.database`** — an engine on the app state
3. **`database_url`** from the app configuration
4. **`ULTRAF_DATABASE_URL`** environment variable
5. **`DATABASE_URL`** environment variable

If none is found, the CLI reports an error. Expose your engine explicitly:

```python
# main.py
from ultraf.app import UltraF
from app.database import db

app = UltraF()
app.database = db  # CLI uses this for migrations
```

Or via configuration:

```toml
# configs/app.toml
[database]
url = "postgresql://user:pass@localhost:5432/mydb"
```

## Best Practices

### Review migrations in CI

Before applying to production, review migrations in CI — check for destructive statements and
performance implications.

### Back up data before destructive changes

Before running migrations that drop tables or columns, back up the data:

```bash
# Example: dump the database before a destructive migration
pg_dump mydb > backup_before_migration.sql
```

### Run as a separate deployment step

Don't run migrations concurrently in every web worker. Run them once as a separate step before or
after deploying new code:

1. Deploy migration step → applies schema changes
2. Deploy new code → uses the new schema

### Keep migrations immutable

Once a migration is applied, don't modify it. Create a new migration for changes to already-applied
schemas. This preserves the integrity of the migration history.

### Use transactions

The migration system wraps multi-statement scripts in transactions. Keep migrations transactional
so a failure mid-migration rolls back cleanly.

### Test migrations

Test migrations against a copy of production data before applying them:

```bash
# Clone the database, run migrations, verify
ultraf database migrate main:app --directory migrations
```

## Summary

- Migrations are **versioned SQL files** in a `migrations/` directory, ordered by numeric prefix
- Apply them with `ultraf database migrate main:app --directory migrations`
- Check status with `ultraf database status main:app --directory migrations`
- The `ultraf_migrations` table records applied versions — each runs **only once**
- Multi-statement scripts run in a **transaction**
- The CLI discovers the database via `app.database`, app config, or `ULTRAF_DATABASE_URL`
- **Review in CI**, **back up before destructive changes**, **run as a separate step**, and
  **keep migrations immutable**

See [Database](database.md) for the database system, [CLI](cli.md#database-commands) for CLI command
reference, and [Deployment](deployment.md) for production deployment.
