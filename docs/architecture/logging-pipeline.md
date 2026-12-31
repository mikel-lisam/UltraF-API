# Logging Pipeline

## Overview

Log events flow through formatters, filters, redaction, handlers, and optional native subscribers. Sensitive fields are redacted before output.

## Design considerations

- Keep public contracts explicit and typed.
- Preserve pure Python fallbacks for optional native features.
- Test security, lifecycle, and failure behavior.

## Related

- [Architecture overview](overview.md)
- [Request lifecycle](request-lifecycle.md)
