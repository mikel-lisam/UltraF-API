# Studio Architecture

## Overview

Studio consists of a typed React client, feature stores, API services, a Python storage and execution backend, and optional native or browser executors.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
