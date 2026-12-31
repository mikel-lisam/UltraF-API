# Studio Environments

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

Environments hold named variables that your requests can reference — base URLs, tokens, API keys,
and any other configuration that changes between development, staging, and production. This guide
covers creating environments, using variables in requests, and managing secrets.

## Table of Contents

- [Overview](#overview)
- [Creating Environments](#creating-environments)
- [Variables](#variables)
- [Using Variables in Requests](#using-variables-in-requests)
- [Secret Variables](#secret-variables)
- [Switching Environments](#switching-environments)
- [Exporting Environments](#exporting-environments)

## Overview

Environments solve a common problem: the same request needs different values (URLs, tokens, keys)
depending on where it runs. Instead of editing every request, you define variables per environment
and reference them with a template syntax.

```
Development:  HOST = http://localhost:8000
Staging:      HOST = https://staging.example.com
Production:   HOST = https://api.example.com
```

## Creating Environments

1. Open the **Environments** page in the Studio
2. Click **Create Environment**
3. Enter a name (e.g., "Development", "Staging", "Production")

```
Environments
┌──────────────────────────────────────────┐
│ + Create Environment                       │
├──────────────────────────────────────────┤
│ ● Development                              │
│   HOST, TOKEN, APP_URL                     │
├──────────────────────────────────────────┤
│ ● Staging                                 │
│   HOST, TOKEN, APP_URL                     │
└──────────────────────────────────────────┘
```

## Variables

Each environment holds named variables. A variable has a key, a value, and optionally a secret
flag.

### Common variables

| Variable | Example value | Purpose |
| --- | --- | --- |
| `HOST` | `http://localhost:8000` | Base URL of the API |
| `TOKEN` | `eyJhbGciOi...` | Authentication token |
| `API_KEY` | `sk-...` | API key |
| `APP_URL` | `http://localhost:5173` | Frontend URL |
| `DB_NAME` | `mydb` | Database name |

### Adding variables

1. Open an environment
2. Add a variable: key, value, and (optionally) mark as secret

## Using Variables in Requests

Reference variables in any request field using the `{{VARIABLE}}` syntax:

```
URL:   {{HOST}}/users
Header: Authorization: Bearer {{TOKEN}}
Body:  {"name": "Alice", "email": "alice@{{HOST}}"}
```

### Variable resolution

When you send a request:

1. The Studio resolves `{{VARIABLE}}` placeholders against the **active environment**
2. The resolved values replace the placeholders
3. The request is sent with the resolved values

### Example

With `HOST = http://localhost:8000` active, a request URL of `{{HOST}}/users` resolves to
`http://localhost:8000/users`.

## Secret Variables

Mark sensitive variables as **secrets** so they are protected:

- Secret values are **masked** in the UI
- Secrets are **redacted** before logging or exporting
- Use the redaction helpers before sharing or logging environment data

### Marking a variable as secret

When adding or editing a variable, check the **Secret** flag. The value is then treated as
sensitive throughout the Studio.

### Why this matters

Secrets in environments are convenient for development but should be managed properly:

- Never commit real secrets to version control
- Use a secret manager in production
- Mark variables as secret so they don't leak into logs or exports

## Switching Environments

The Studio lets you switch the active environment:

1. Use the environment selector in the Explorer (or the global selector)
2. Choose the desired environment

All `{{VARIABLE}}` references in requests now resolve against the newly selected environment. This
lets you test the same request against development, staging, and production without editing it.

## Exporting Environments

### Export for sharing

Export an environment definition to share with your team. Before exporting, ensure secret values
are either removed or redacted:

```bash
# Export an environment (with redaction applied to secrets)
# Via the Studio API or UI
```

### Importing

Import an environment definition to recreate the variables in your Studio. Review the values after
import — secret values may need to be re-entered.

## Summary

- **Environments** hold named variables that requests reference with `{{VARIABLE}}` syntax
- **Create** environments per deployment (development, staging, production)
- Variables include common values like `HOST`, `TOKEN`, `API_KEY`
- **Secret variables** are masked in the UI and redacted before logging/export
- **Switch** the active environment to reuse requests across deployments
- **Export** environments for sharing — redact secrets before sharing

See [Studio](studio.md) for the full Studio guide, [Studio Collections](studio-collections.md) for
saving requests, and [Studio Security](studio-security.md) for secret redaction details.
