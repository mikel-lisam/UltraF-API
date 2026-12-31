# Studio security

Studio is an administrative interface. Keep authentication enabled, restrict origins, use CSRF protection, redact secrets, and disable browser execution unless it is required.

Review `access.py`, `origin_policy.py`, `authentication.py`, `authorization.py`, and the execution policy before exposing Studio to a network.
