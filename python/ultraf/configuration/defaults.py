"""Default application settings."""
DEFAULTS = {
    "app_name": "ultraf",
    "debug": False,
    "host": "127.0.0.1",
    "port": 8000,
    "workers": 1,
    "log_level": "INFO",
    "database_url": "sqlite:///./ultraf.db",
    "secret_key": "development-only-change-me",
    "allowed_origins": [],
    "trusted_hosts": [],
    "environment": "development",
    "secure_cookies": True,
    "csrf_enabled": True,
}
