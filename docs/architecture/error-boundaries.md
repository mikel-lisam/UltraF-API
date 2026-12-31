# Error Boundaries

## Overview

HTTP and validation exceptions become structured responses. Error boundary middleware provides a final boundary for unexpected failures without exposing internal details.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
