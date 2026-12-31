# Memory Management

## Overview

Python uses garbage collection; Rust uses ownership and borrowing; the C ABI exposes explicit allocation and deallocation functions. Request limits help bound resource use.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
