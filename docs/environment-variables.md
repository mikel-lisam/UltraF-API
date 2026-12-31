# Environment variables

Common variables include:

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_HOST` | `127.0.0.1` | Bind address |
| `ULTRAF_PORT` | `8000` | HTTP port |
| `ULTRAF_DEBUG` | `false` | Debug responses |
| `ULTRAF_DATABASE_URL` | SQLite file | Database connection |
| `ULTRAF_SECRET_KEY` | development value | Signing secret |
| `ULTRAF_QUEUE_URL` | in-memory queue | Worker queue |

Never commit real secrets. Use a secret manager in production.
