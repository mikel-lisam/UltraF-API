# Routing Engine

## Overview

Routes compile path templates into matchers with typed parameter converters. Routers preserve registration order and detect method and path conflicts.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
