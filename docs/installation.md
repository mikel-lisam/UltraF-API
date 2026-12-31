# Installation

## Requirements

UltraF supports Python 3.11 or newer. The native workspace requires a recent Rust toolchain; the worker requires Go 1.22 or newer.

## Install the Python package

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
```

For development and tests, install the extra dependencies:

```bash
pip install -e '.[dev]'
```

## Verify the installation

```bash
ultraf --version
python -c "import ultraf; print(ultraf.__version__)"
```

The optional native extension is not required for the pure Python runtime. See [the native runtime architecture](architecture/native-runtime.md) for build details.
