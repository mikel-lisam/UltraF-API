# Environment variables

Common variables include:

| Variable | Default | Purpose |
| --- | --- | --- |
| `ULTRAF_HOST` | `127.0.0.1` | Bind address |
| `ULTRAF_PORT` | `8000` | HTTP port |
| `ULTRAF_DEBUG` | `false` | Debug responses |
| `ULTRAF_DATABASE_URL` | SQLite file | Database connection (`DATABASE_URL` is also accepted) |
| `ULTRAF_SECRET_KEY` | development value | Signing secret |
| `ULTRAF_RATE_LIMIT_REQUESTS` | `0` (disabled) | Requests per window per client |
| `ULTRAF_RATE_LIMIT_WINDOW_SECONDS` | `60` | Rate-limit window length |
| `ULTRAF_MAX_REQUEST_BYTES` | `10485760` | Maximum request body size |
| `ULTRAF_MAX_HEADER_BYTES` | `65536` | Maximum request header size |

`ULTRAF_QUEUE_URL` is read by the Go background worker service
(`services/ultraf-worker`), not by the Python framework; the Python in-process
queue is in-memory by default.

Never commit real secrets. Use a secret manager in production.
