# Concurrency Model

## Overview

Python endpoints may be synchronous or asynchronous. Native runtime and Go worker components provide explicit worker, scheduler, and shutdown primitives.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
