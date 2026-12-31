# Installation

## Requirements

UltraF supports Python 3.11 or newer. Building the native wheel requires a recent Rust toolchain and Maturin (installed automatically by the PEP 517 build backend). The Go worker requires Go 1.22 or newer. Studio asset builds require Node.js 22 and npm.

## Install the Python package

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
```

The package uses Maturin for wheels and editable installs. A source checkout can also be used without compiling Rust by setting `PYTHONPATH=python`; in that mode `ultraf.native` uses its Python fallback.

## Build the embedded Studio

The React application is staged as package data, not committed as generated output:

```bash
python tools/build_studio.py
```

Use `--skip-install` after running `npm ci` in `studio-ui`. Release builds invoke this step through `build/build_wheels.py`; use `--skip-studio` only when reusing an already staged bundle.

## Verify the installation

```bash
ultraf --version
python -c "import ultraf; print(ultraf.__version__); print(ultraf.native.runtime_info())"
```

The pure Python application remains importable without the compiled extension. Native wheel compilation and platform-specific wheel checks are separate release gates.
