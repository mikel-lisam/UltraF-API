# Deployment Model

## Overview

The same application can run locally, in containers, under systemd, or on cloud platforms. Health probes and graceful shutdown are part of the deployment contract.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
