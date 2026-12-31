# Contributing to UltraF

<p align="center">
  <img src="docs/assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

<p align="center">
  <em>Thank you for taking the time to contribute to UltraF! Every contribution makes the framework better.</em>
</p>

## Table of Contents

- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Development Workflow](#development-workflow)
- [Code Standards](#code-standards)
- [Testing Requirements](#testing-requirements)
- [Pull Request Guidelines](#pull-request-guidelines)
- [Reporting Issues](#reporting-issues)

## Getting Started

1. **Fork** the repository on GitHub
2. **Clone** your fork locally:

   ```bash
   git clone https://github.com/<your-username>/UltraF-API.git
   cd UltraF-API
   ```

3. **Create a focused branch** from `main`:

   ```bash
   git checkout -b feat/my-feature
   # or
   git checkout -b fix/my-bug-fix
   ```

## Development Setup

### Python framework

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
```

### Studio UI

```bash
cd studio-ui
npm ci
npm run dev
```

### Toolchains

- **Rust** — required for native (`Maturin`) package builds
- **Node.js 22+** — required for Studio asset builds

> Source-only Python development works with `PYTHONPATH=python` and does not require Rust compilation.

## Development Workflow

1. **Make your changes** — keep them focused and scoped to a single feature or fix
2. **Add or update tests** — cover new behavior and regression tests for bug fixes
3. **Update documentation** — keep docs, API reference, and changelog entries current
4. **Run the checks** — see [Code Standards](#code-standards) below
5. **Commit with clear messages** — follow the conventional format:

   ```
   feat: add streaming response support
   fix: correct path parameter parsing in nested routes
   docs: expand database integration guide
   refactor: simplify middleware composition
   ```

6. **Push and open a pull request**

## Code Standards

Run the following before submitting:

```bash
# Python
make lint    # ruff check
make test    # pytest

# Studio UI
cd studio-ui
npm run typecheck
npm run lint
npm run test
```

**Python** follows `ruff` for linting and formatting. Keep the public API typed and
documented with docstrings.

**Studio UI** follows the TypeScript and React conventions defined in the project.
Run `npm run build` to verify the production build succeeds.

## Testing Requirements

- **All new behavior requires tests.** Add unit tests for logic and integration tests for behavior.
- **Bug fixes require a regression test** that fails before the fix and passes after.
- **Coverage matters** — ensure new code paths are exercised by the test suite.
- **Security changes** should include security-focused tests where applicable.

The Python suite spans unit, integration, security, conformance, compatibility, and deployment tests.
Place new tests in the appropriate `tests/` subdirectory.

## Pull Request Guidelines

1. **Keep PRs focused** — one feature or fix per pull request
2. **Use the pull request template** — fill in all sections
3. **Describe the change** — explain what changed, why, and how it was tested
4. **Link related issues** — reference any issues this PR addresses
5. **Ensure CI is green** — all checks must pass before review
6. **Be responsive to review feedback** — maintainers may request changes or clarifications

## Reporting Issues

- **Bugs** — open a [GitHub Issue](https://github.com/mikel-lisam/UltraF-API/issues) with a minimal reproduction
- **Feature requests** — open a discussion or issue describing the use case and proposed behavior
- **Security issues** — **do not** open a public issue. Follow [SECURITY.md](SECURITY.md) instead

---

<p align="center">
  <em>By contributing, you agree that your contributions are licensed under the project's [Apache License 2.0](LICENSE).</em>
</p>
