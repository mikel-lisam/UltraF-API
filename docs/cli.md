# Command-line interface

UltraF installs the `ultraf` command (also available as `python -m ultraf`).
Application locations use `module:app` or `path/to/file.py:app`.

```bash
# Development with automatic reload
ultraf dev main:app --reload

# Production ASGI server
ultraf run main:app --host 0.0.0.0 --port 8000

# Multiple workers require an importable module, not a file path
ultraf run my_project.main:app --workers 4

# Inspect routes and installation health
ultraf routes main:app
ultraf doctor
```

`ULTRAF_HOST`, `ULTRAF_PORT`, `ULTRAF_WORKERS`, and `ULTRAF_LOG_LEVEL` provide
defaults; explicit command-line options take precedence.

## Projects and databases

```bash
ultraf create my_service --name my_service
ultraf database migrate main:app --directory migrations
ultraf database status main:app --directory migrations
```

Migration files are SQL scripts named by version, for example
`migrations/001_create_items.sql`. The command uses `app.database`,
`app.state.database`, or the application's `database_url` configuration.

## Operations

```bash
ultraf logs logs/ultraf.log 100
ultraf deploy docker --config deployments/docker/compose.yaml
ultraf security
ultraf benchmark routing
ultraf test tests -q
```

`deploy` validates that a configuration exists for review; it does not push
images or apply manifests without an explicit platform deployment command.
Repository security and benchmark commands are available in a source checkout.
