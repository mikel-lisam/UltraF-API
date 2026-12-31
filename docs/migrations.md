# Database migrations

The built-in engine supports SQLite. Create versioned SQL files in a migrations
directory:

```text
migrations/
  001_create_items.sql
  002_add_indexes.sql
```

Apply them through an application location:

```bash
ultraf database migrate main:app --directory migrations
ultraf database status main:app --directory migrations
```

An application can expose an engine as `app.database` or
`app.state.database`; otherwise the CLI uses `database_url` from the app
configuration, `ULTRAF_DATABASE_URL`, or `DATABASE_URL`. Multi-statement SQL
scripts run in a transaction, and each version is recorded in
`ultraf_migrations` so it is applied only once.

For production, review migrations in CI, back up data before destructive
changes, and run them as a separate deployment step rather than concurrently
in every web worker.
