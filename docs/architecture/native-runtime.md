# Native Runtime

## Overview

The Rust workspace contains crates for core application state, HTTP, runtime, routing, validation, serialization, logging, security, observability, database abstractions, and Studio bridging. The `ultraf-python` crate is the PyO3 boundary used by Maturin to install `ultraf._native`.

## Python boundary

The extension exposes explicit primitives such as path normalization/matching and request handoff. Request execution remains in the Python application; the bridge does not embed a second Python interpreter. `ultraf.native` provides the same public operations through a Python fallback when the extension is absent.

The crate uses PyO3's `abi3-py311` stable ABI and builds both `cdylib` and `rlib` outputs. Wheel portability still requires platform-specific validation (including manylinux/musl policy where applicable); a successful source parse is not a native build.

## Build and test

```bash
cargo test --workspace
python -m pip install maturin build
python tools/build_studio.py
python -m build
```

Keep public contracts typed, preserve Python fallbacks for optional native features, and test lifecycle, security, and failure behavior.

## Related

- [Python/Rust bridge](python-rust-bridge.md)
- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
