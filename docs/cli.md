# CLI

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

The UltraF command-line interface (CLI) is the primary tool for creating, running, testing, and
deploying UltraF applications. It provides commands for every stage of the development lifecycle.

## Table of Contents

- [CLI Overview](#cli-overview)
- [Installation](#installation)
- [ultraf create](#ultraf-create)
- [ultraf dev](#ultraf-dev)
- [ultraf run](#ultraf-run)
- [ultraf routes](#ultraf-routes)
- [ultraf test](#ultraf-test)
- [ultraf logs](#ultraf-logs)
- [ultraf doctor](#ultraf-doctor)
- [ultraf benchmark](#ultraf-benchmark)
- [ultraf deploy](#ultraf-deploy)
- [ultraf database](#ultraf-database)
- [ultraf security](#ultraf-security)
- [Global Options](#global-options)

## CLI Overview

The UltraF CLI provides commands for the full development lifecycle:

| Command | Purpose |
| --- | --- |
| `ultraf create` | Scaffold a new application |
| `ultraf dev` | Run the development server with live reload |
| `ultraf run` | Run the production server |
| `ultraf routes` | List all registered routes |
| `ultraf test` | Run the test suite |
| `ultraf logs` | View application logs |
| `ultraf doctor` | Diagnose the environment |
| `ultraf benchmark` | Run performance benchmarks |
| `ultraf deploy` | Deploy to a target platform |
| `ultraf database` | Database management |
| `ultraf security` | Security audit and management |

## Installation

The CLI is installed with the UltraF package:

```bash
pip install ultraf-api
```

Or from source:

```bash
pip install -e '.[dev]'
```

Verify the installation:

```bash
ultraf --version
```

## ultraf create

Scaffold a new UltraF application:

```bash
# Create a new application in the current directory
ultraf create my-app

# Create with a specific template
ultraf create my-api --template rest-api
```

### Available templates

| Template | Description |
| --- | --- |
| `hello-world` | Minimal application with a single route |
| `rest-api` | REST API with models, routing, and testing |
| `authentication` | Application with JWT authentication |
| `database` | Application with database integration |
| `background-tasks` | Application with scheduled tasks |
| `production` | Production-ready application structure |
| `studio` | Application focused on Studio usage |
| `websocket` | Application with WebSocket support |

### After creating

```bash
cd my-app
ultraf dev app.py:app --reload
```

## ultraf dev

Run the development server with automatic reloading on file changes:

```bash
# Basic usage
ultraf dev app.py:app

# With custom host and port
ultraf dev app.py:app --host 0.0.0.0 --port 3000

# With reload enabled (default in dev)
ultraf dev app.py:app --reload
```

### Options

| Option | Description | Default |
| --- | --- | --- |
| `--host` | Host to bind | `127.0.0.1` |
| `--port` | Port to bind | `8000` |
| `--reload` | Auto-reload on file changes | `true` |
| `--log-level` | Logging level | `info` |

The dev server starts the UltraF Studio at `/studio` automatically.

## ultraf run

Run the production server:

```bash
# Single process
ultraf run app.py:app --host 0.0.0.0 --port 8000

# Multiple workers
ultraf run app.py:app --host 0.0.0.0 --port 8000 --workers 4
```

### Options

| Option | Description | Default |
| --- | --- | --- |
| `--host` | Host to bind | `0.0.0.0` |
| `--port` | Port to bind | `8000` |
| `--workers` | Number of worker processes | `1` |
| `--log-level` | Logging level | `info` |

> **Note:** Multi-worker mode requires an importable `module:app` location (not a file path).

## ultraf routes

List all routes registered on an application:

```bash
# List routes
ultraf routes app.py:app

# JSON output
ultraf routes app.py:app --json

# Filter by method
ultraf routes app.py:app --method GET
```

### Options

| Option | Description |
| --- | --- |
| `--json` | Output in JSON format |
| `--method` | Filter by HTTP method |

## ultraf test

Run the test suite:

```bash
# Run all tests
ultraf test

# Run a specific test file
ultraf test tests/test_hello.py

# Run with verbose output
ultraf test --verbose

# Run with coverage
ultraf test --coverage
```

### Options

| Option | Description |
| --- | --- |
| `--verbose` / `-v` | Verbose output |
| `--coverage` | Measure test coverage |
| `--pattern` | Test file pattern |
| `--failfast` | Stop on first failure |

## ultraf logs

View application logs:

```bash
# View recent logs
ultraf logs app.py:app

# Follow logs (tail -f style)
ultraf logs app.py:app --follow

# Filter by level
ultraf logs app.py:app --level error
```

### Options

| Option | Description |
| --- | --- |
| `--follow` / `-f` | Continuously follow logs |
| `--level` | Filter by log level (debug, info, warning, error) |
| `--lines` | Number of recent log lines to show |

## ultraf doctor

Diagnose the environment and check for issues:

```bash
ultraf doctor
```

This checks:

- Python version compatibility
- Installed dependencies
- Configuration validity
- Environment variable setup
- Database connectivity
- Studio build status

## ultraf benchmark

Run performance benchmarks:

```bash
# Run the default benchmark suite
ultraf benchmark

# Benchmark a specific endpoint
ultraf benchmark --url http://localhost:8000/api/hello --duration 10 --users 50

# Compare against a baseline
ultraf benchmark --compare benchmarks/baseline.json
```

### Options

| Option | Description |
| --- | --- |
| `--url` | Target URL to benchmark |
| `--duration` | Benchmark duration in seconds |
| `--users` | Number of virtual users |
| `--compare` | Compare results against a baseline |
| `--output` | Output results to a file |

## ultraf deploy

Deploy to a target platform:

```bash
# Deploy to Docker
ultraf deploy --platform docker

# Deploy to Kubernetes
ultraf deploy --platform kubernetes

# Deploy to Fly
ultraf deploy --platform fly

# Deploy to Cloud Run
ultraf deploy --platform cloud-run
```

### Options

| Option | Description |
| --- | --- |
| `--platform` | Target platform (docker, kubernetes, fly, cloud-run, render) |
| `--env` | Environment profile to use |
| `--image` | Docker image name (for container platforms) |

## ultraf database

Database management commands:

```bash
# Create all tables from the schema
ultraf database migrate app.py:app

# Roll back the last migration
ultraf database rollback app.py:app

# Show database status
ultraf database status app.py:app

# Run raw SQL
ultraf database execute app.py:app "SELECT * FROM users"
```

### Options

| Command | Description |
| --- | --- |
| `migrate` | Apply pending migrations |
| `rollback` | Roll back the last migration |
| `status` | Show migration status |
| `execute` | Run a raw SQL query |
| `create` | Create a new migration |

## ultraf security

Security audit and management:

```bash
# Run a security audit
ultraf security audit

# Check for common vulnerabilities
ultraf security check

# Generate a security report
ultraf security report
```

### Security audit

The security audit checks:

- Configuration security (debug mode, secret keys, CORS)
- Dependency vulnerabilities
- Studio security settings
- Authentication and authorization configuration
- Logging and secret redaction

## Global Options

All commands accept these global options:

| Option | Description |
| --- | --- |
| `--help` / `-h` | Show help for the command |
| `--version` / `-V` | Show the UltraF version |
| `--profile` | Configuration profile to use |
| `--verbose` / `-v` | Enable verbose output |

### Getting help

```bash
# Help for the CLI
ultraf --help

# Help for a specific command
ultraf run --help
ultraf dev --help
ultraf create --help
```

## Summary

- **`ultraf create`** scaffolds new applications from templates
- **`ultraf dev`** runs the development server with live reload
- **`ultraf run`** runs the production server with optional multi-worker support
- **`ultraf routes`** lists all registered routes
- **`ultraf test`** runs the test suite with optional coverage
- **`ultraf logs`** views application logs with filtering and follow mode
- **`ultraf doctor`** diagnoses the environment
- **`ultraf benchmark`** runs performance benchmarks
- **`ultraf deploy`** deploys to Docker, Kubernetes, Fly, Cloud Run, or Render
- **`ultraf database`** manages migrations and executes SQL
- **`ultraf security`** audits configuration and dependencies

See [Getting Started](getting-started.md) for the development workflow, and [Deployment](deployment.md) for production deployment.
