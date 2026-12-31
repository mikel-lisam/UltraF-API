# Contributing

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Contributing to UltraF — how to set up your development environment, the workflow for making changes,
and the checks that must pass before a pull request is merged.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Environment](#development-environment)
- [Making Changes](#making-changes)
- [Code Style](#code-style)
- [Testing](#testing)
- [Documentation](#documentation)
- [Pull Requests](#pull-requests)
- [Security Reports](#security-reports)

## Getting Started

The full development workflow is described in [`CONTRIBUTING.md`](../CONTRIBUTING.md). This guide
summarizes the key steps for contributing to the project.

## Development Environment

### Clone and set up

```bash
git clone https://github.com/mikel-lisam/UltraF-API.git
cd UltraF-API

# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install in editable mode
pip install -e .

# Install development tools
pip install pytest ruff uvicorn
```

### Studio development

For Studio UI development:

```bash
cd studio-ui
npm install
npm run dev
```

## Making Changes

1. **Create a branch** for your work
2. **Make your changes** — code, tests, and documentation
3. **Run the checks** locally (tests, linting)
4. **Commit** your changes with a clear message
5. **Push** and open a pull request

### Branch naming

Use a descriptive branch name that reflects the change:

```
feat/add-websocket-broadcast
fix/validation-error-message
docs/update-routing-guide
```

## Code Style

UltraF uses **ruff** for linting and formatting. Ensure your code passes:

```bash
ruff check .
ruff format .
```

The configuration is defined in `pyproject.toml`. Follow the existing style conventions in the
codebase.

## Testing

Every change should include tests. Run the test suite:

```bash
pytest tests/ -q
```

### Test coverage

- **Python tests** — core framework, routes, validation, middleware, security
- **Rust tests** — native extension (`cargo test --workspace`)
- **Go tests** — background worker (`go test ./...` in `services/ultraf-worker`)
- **Studio tests** — UI components and integration (`npm test` in `studio-ui`)

Run the relevant test suites for the area you're changing.

## Documentation

Update documentation when your change affects the public API or developer experience. The learning
guides in `docs/` should stay accurate and comprehensive — if you change an API, update the relevant
guide.

```bash
# Documentation is in docs/
# See docs/ for the learning guides
```

## Pull Requests

1. **Push** your branch and open a PR from it
2. **Describe** the change clearly — what it does, why it's needed, and any breaking changes
3. **Ensure CI passes** — all checks must be green before merging
4. **Respond to review** feedback

Use the pull request template. Keep pull requests focused — one logical change per PR.

### Checks that must pass

| Check | Command |
| --- | --- |
| Python linting | `ruff check .` |
| Python tests | `pytest tests/ -q` |
| Rust tests | `cargo test --workspace` |
| Go tests | `go test ./...` (in `services/ultraf-worker`) |
| Studio tests | `npm test` (in `studio-ui`) |
| License audit | `python tools/security/license_audit.py` |

## Security Reports

Keep security reports **private** through **GitHub advisories**. If you discover a security issue,
do not open a public issue — report it privately through GitHub's security advisory process.

## Summary

- Set up the **development environment** with an editable install and dev tools
- **Create a branch**, make changes, and run the relevant checks locally
- Follow **ruff** for code style
- Include **tests** for every change — Python, Rust, Go, and Studio as applicable
- Update **documentation** when the public API changes
- Open a **focused pull request** with a clear description
- Keep **security reports private** via GitHub advisories

See [`CONTRIBUTING.md`](../CONTRIBUTING.md) for the full contributing guide, [Testing](testing.md)
for the testing system, and [Installation](installation.md) for environment setup.
