# Configuration

Settings can come from defaults, TOML profiles, environment variables, and explicit overrides.

```python
from ultraf.configuration import Settings

settings = Settings.from_env(port=9000, debug=True)
```

Profiles live in `configs/development.toml`, `configs/testing.toml`, and `configs/production.toml`. Environment variables use the `ULTRAF_` prefix, for example `ULTRAF_PORT` and `ULTRAF_DATABASE_URL`.
