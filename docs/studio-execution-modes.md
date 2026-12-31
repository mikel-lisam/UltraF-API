# Studio Execution Modes

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

The Studio can execute requests in two modes: **Native** and **Browser**. Each mode has different
characteristics, trade-offs, and security implications. This guide explains both, how to choose
between them, and the security controls around browser execution.

## Table of Contents

- [Overview](#overview)
- [Native Execution](#native-execution)
- [Browser Execution](#browser-execution)
- [Comparing Modes](#comparing-modes)
- [The Execution Policy](#the-execution-policy)
- [Security Considerations](#security-considerations)
- [Choosing a Mode](#choosing-a-mode)

## Overview

When you send a request from the Studio, it must reach your running UltraF application. The Studio
supports two execution modes for doing so:

| Mode | How it works |
| --- | --- |
| **Native** | Invokes the UltraF application **in-process** — the request is dispatched directly into the running app |
| **Browser** | Uses an **isolated HTTP client** that makes a real HTTP request to the target, with allowlists and response limits |

## Native Execution

Native execution is the **default** and recommended mode. The Studio dispatches the request directly
into the running UltraF application's process — no network hop.

### How it works

1. The Studio receives the request at its `/execute` endpoint
2. It constructs the request and dispatches it into the UltraF app in-process
3. The app processes the request and returns the response
4. The Studio returns the response to the UI

### Characteristics

- **Fastest** — no network overhead
- **In-process** — uses the actual application, its routes, middleware, and dependencies
- **Full fidelity** — exercises the real request pipeline
- **No external network** — the request doesn't leave the process

### When to use native execution

- Development and testing
- Exploring your own API
- Benchmarking with the Performance Lab
- Any scenario where you want the real application behavior with minimal overhead

## Browser Execution

Browser execution is **opt-in** and uses an isolated HTTP client to make a real HTTP request to a
target destination. It is disabled by default.

### How it works

1. The Studio receives the request at its `/execute` endpoint
2. It uses an isolated HTTP client to make a real HTTP request to the target URL
3. The target server processes the request and returns the response
4. The Studio returns the response to the UI

### Characteristics

- **Real HTTP** — makes an actual network request to the target
- **Isolated** — uses a separate HTTP client with its own timeout, credential, and response limits
- **Allowlisted** — follows redirects only to allowlisted destinations, re-checked on every hop
- **Response-limited** — caps response size to prevent large payloads from overwhelming the UI

### When to use browser execution

- Testing **external** or **third-party** APIs from the Studio
- Verifying how your application behaves as a real HTTP client
- Scenarios where you need a genuine network request (e.g., to test CORS, redirects, or TLS)

## Comparing Modes

| Characteristic | Native | Browser |
| --- | --- | --- |
| **Speed** | Fastest (in-process) | Slower (network hop) |
| **Target** | Your running UltraF app | Any HTTP target |
| **Network** | No external network | Real HTTP request |
| **Security surface** | Minimal — in-process | Larger — needs allowlists |
| **Default** | Yes | No (opt-in) |
| **Best for** | Testing your own API | Testing external APIs |

## The Execution Policy

Browser execution is governed by an `ExecutionPolicy` that controls what the HTTP client can do:

| Policy setting | Purpose |
| --- | --- |
| **Allowlist** | Destinations the client can reach — redirects are re-checked against the allowlist on every hop |
| **Timeout** | Maximum time for a browser-execution request |
| **Credential limits** | Whether credentials can be sent to targets |
| **Response size limit** | Maximum response size captured |

### Configuring the policy

Configure `allowed_hosts` / `allowed_origins` on the `ExecutionPolicy` **before** enabling browser
execution:

```python
from ultraf.studio.policy import ExecutionPolicy, Allowlist

policy = ExecutionPolicy(
    allowlist=Allowlist(
        hosts=["localhost", "api.example.com"],
        origins=["https://api.example.com"],
    ),
    timeout_seconds=30,
    max_response_bytes=10 * 1024 * 1024,
)
```

### Re-checking on every hop

For security, the allowlist is **re-checked on every redirect hop**. Even if a redirect target was
not in the original allowlist, the client verifies it before following — preventing redirect-based
escape from the allowlist.

## Security Considerations

### Browser execution is opt-in

Browser execution is **disabled by default**. Enable it only when you need it and only after
reviewing the policy.

### Review before enabling

Before enabling browser execution, review:

- **`ExecutionPolicy`** — allowlist, timeout, credential, and response-size settings
- **`Allowlist`** — which hosts and origins are permitted
- **Credential handling** — whether credentials can be sent to allowlisted targets

### Keep it disabled in production

For production or shared deployments, keep browser execution **disabled** unless there's a specific
need. Native execution is sufficient for testing your own API and has a much smaller security
surface.

### Allowlist discipline

- Only add hosts you trust to the allowlist
- Re-check the allowlist periodically
- Never use a wildcard allowlist in production

See [Studio Security](studio-security.md) for the full security model.

## Choosing a Mode

| Situation | Recommended mode |
| --- | --- |
| Testing your own running UltraF API | **Native** |
| Exploring and developing your API | **Native** |
| Benchmarking with the Performance Lab | **Native** |
| Testing an external/third-party API | **Browser** (after configuring the policy) |
| Verifying real HTTP client behavior | **Browser** |
| Production or shared deployments | **Native** (keep browser disabled) |

## Summary

- **Native execution** is the default — dispatches requests in-process to your running UltraF app,
  fastest and most secure
- **Browser execution** is opt-in — uses an isolated HTTP client for real network requests to
  allowlisted destinations
- Browser execution is governed by an **`ExecutionPolicy`** with allowlists, timeouts, credential
  limits, and response-size limits
- The allowlist is **re-checked on every redirect hop** for security
- **Enable browser execution only when needed** and after reviewing the policy
- **Keep browser execution disabled** in production unless there's a specific need

See [Studio](studio.md) for the full Studio guide, [Studio API Explorer](studio-api-explorer.md) for
composing requests, and [Studio Security](studio-security.md) for the security model.
