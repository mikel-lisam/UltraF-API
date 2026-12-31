# Native Runtime

## Overview

The Rust workspace contains independent crates for core application state, HTTP, runtime, routing, validation, serialization, logging, security, observability, database abstractions, and Studio bridging.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
