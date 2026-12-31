# Request Lifecycle

## Overview

A request enters through an ASGI, WSGI, test, or native adapter, matches a route, resolves dependencies, passes through middleware, and produces a response.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
