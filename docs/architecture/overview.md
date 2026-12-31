# Overview

## Overview

The Python application layer coordinates routing, middleware, dependency injection, and lifecycle. Native crates provide optional runtime primitives, while Studio adds an administrative API and web client.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
