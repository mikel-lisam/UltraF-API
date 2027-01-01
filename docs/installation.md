# Installation

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

This guide covers installing UltraF, its prerequisites, and the optional dependencies you may need
depending on your use case.

> [!IMPORTANT]
> **Beta testing mode.** UltraF is currently in **beta**. The API is feature-complete and stable
> for day-to-day use, but may undergo breaking changes as the framework matures toward a stable
> release.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installing UltraF](#installing-ultraf)
- [Creating a Project](#creating-a-project)
- [Optional Dependencies](#optional-dependencies)
- [Development Setup](#development-setup)
- [Verifying Installation](#verifying-installation)
- [Common Issues](#common-issues)

## Prerequisites

UltraF requires **Python 3.10+** and a modern operating system.

### Python version

| Requirement | Minimum | Recommended |
| --- | --- | --- |
| Python | 3.10 | 3.11 or 3.12 |

Check your Python version:

```bash
python3 --version
```

### System requirements

- **OS**: Linux, macOS, or Windows (WSL2 recommended on Windows)
- **Memory**: 256 MB minimum, 1 GB recommended for development
- **Disk**: 100 MB for UltraF + project files

### Package manager

You'll need `pip` (bundled with Python) or a virtual environment tool. It's strongly recommended to
use a **virtual environment** to avoid dependency conflicts:

```bash
# Create a virtual environment
python3 -m venv .venv

# Activate it
# Linux/macOS:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate
```

## Installing UltraF

### From PyPI

Install the core framework:

```bash
pip install ultraf-api
```

### With optional extras

Install UltraF with common extras in one command:

```bash
# Core + database drivers + authentication
pip install "ultraf-api[database,auth]"

# Core + all common extras
pip install "ultraf-api[full]"
```

### Specific extras

| Extra | Installs | Use when you need |
| --- | --- | --- |
| `database` | SQLite, PostgreSQL, MySQL drivers | Database connectivity |
| `auth` | JWT, OAuth2, session utilities | Authentication |
| `redis` | Redis client | Cache, sessions, rate limiting |
| `opentelemetry` | OpenTelemetry SDK | Distributed tracing |

## Creating a Project

The fastest way to start is the UltraF CLI, which scaffolds a complete project:

```bash
# Create a new project
ultraf create my-app

# Navigate into it
cd my-app

# Install dependencies
pip install -r requirements.txt
```

The CLI creates a project with:

```
my-app/
├── main.py              # Application entry point
├── app/
│   ├── routes/          # Route handlers
│   ├── models/          # Data models
│   ├── services/        # Business logic
│   └── config.py        # Configuration
├── configs/             # Configuration files
├── tests/               # Test suite
├── requirements.txt     # Python dependencies
└── README.md
```

See [CLI](cli.md) for all project creation options.

## Optional Dependencies

UltraF is modular — install only what you need.

### Database drivers

If you use the database module, install a driver:

```bash
# SQLite (built-in, no extra install needed)
pip install ultraf-api

# PostgreSQL
pip install ultraf-api psycopg2-binary

# MySQL
pip install ultraf-api pymysql
```

### Authentication

```bash
# JWT support
pip install ultraf-api pyjwt

# OAuth2 / OIDC
pip install ultraf-api python-jose
```

### Redis

```bash
pip install ultraf-api redis
```

### Background task processing

```bash
# For distributed task queues
pip install ultraf-api redis
```

### Testing

```bash
pip install ultraf-api pytest pytest-asyncio httpx
```

## Development Setup

### Clone from source

```bash
git clone https://github.com/mikel-lisam/UltraF-API.git
cd UltraF-API

# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install in editable mode
pip install -e .
```

### Development tools

```bash
pip install pytest ruff uvicorn
```

### Project structure

A typical UltraF project layout:

```
my-app/
├── main.py                  # Entry point: creates the app and runs the server
├── app/
│   ├── __init__.py
│   ├── config.py            # Application configuration
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── users.py         # User routes
│   │   └── products.py      # Product routes
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py          # Data models
│   ├── services/
│   │   ├── __init__.py
│   │   └── user_service.py  # Business logic
│   └── middleware/
│       └── __init__.py
├── configs/
│   ├── app.toml             # Application config
│   └── logging.toml         # Logging config
├── tests/
│   ├── __init__.py
│   ├── test_users.py
│   └── conftest.py
├── requirements.txt
└── README.md
```

## Verifying Installation

### Check the version

```bash
ultraf --version
```

### Run the doctor command

The CLI includes a diagnostics command that verifies your environment:

```bash
ultraf doctor
```

This checks:

- Python version compatibility
- Required dependencies
- Configuration validity
- Common misconfigurations

### Start the development server

```bash
ultraf dev
```

If the server starts and responds on `http://localhost:8000`, your installation is working.

### Quick smoke test

Create a minimal app to verify:

```python
# main.py
from ultraf.app import UltraF

app = UltraF()

@app.get("/")
async def root():
    return {"message": "UltraF is running!"}

if __name__ == "__main__":
    app.run()
```

Run it and visit `http://localhost:8000`:

```bash
python main.py
```

## Common Issues

### "ModuleNotFoundError: No module named 'ultraf'"

The package isn't installed in the active environment. Make sure your virtual environment is
activated and UltraF is installed:

```bash
source .venv/bin/activate
pip install ultraf-api
```

### Python version too old

UltraF requires Python 3.10+. Check your version and upgrade if needed:

```bash
python3 --version
```

### Port already in use

If `ultraf dev` fails with a port conflict, use a different port:

```bash
ultraf dev --port 8080
```

### Database driver missing

If you get an error about a missing database driver, install it:

```bash
pip install psycopg2-binary  # For PostgreSQL
pip install pymysql          # For MySQL
```

### Virtual environment not activating

Ensure you're using the correct activation command for your shell, and that the `.venv` directory
exists. Recreate it if necessary:

```bash
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Summary

- **Prerequisites**: Python 3.10+ and a virtual environment
- **Install**: `pip install ultraf-api`, or use the CLI to scaffold a project with `ultraf create`
- **Optional extras**: install `[database]`, `[auth]`, `[redis]` as needed
- **Development**: clone from source, install in editable mode, install dev tools
- **Verify**: run `ultraf doctor` and `ultraf dev` to confirm everything works
- **Troubleshoot**: check Python version, virtual environment, and port availability

See [Getting Started](getting-started.md) for a guided tour, [CLI](cli.md) for all commands, and [Configuration](configuration.md) for setting up your project.
