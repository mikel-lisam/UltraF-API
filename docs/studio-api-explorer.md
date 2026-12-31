# Studio API Explorer

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

The Studio API Explorer is the interactive request builder — compose and send HTTP requests against
your running UltraF application without writing code. This guide covers every editor, how requests
are executed, and how to inspect responses.

## Table of Contents

- [Overview](#overview)
- [Opening the Explorer](#opening-the-explorer)
- [The Request Editor](#the-request-editor)
- [Request Editors](#request-editors)
- [Sending a Request](#sending-a-request)
- [The Response Viewer](#the-response-viewer)
- [Execution Modes](#execution-modes)

## Overview

The Explorer provides a full-featured request composer with editors for every part of an HTTP
request. Requests are sent to the Studio's `/execute` endpoint, which dispatches them to your
running UltraF application using the selected execution mode.

## Opening the Explorer

1. Start your UltraF application (e.g., `ultraf dev`)
2. Launch the Studio UI (`npm run dev` in `studio-ui`, or the built-in Studio at `/studio`)
3. Open the **Explorer** page in the Studio navigation

## The Request Editor

The request editor is the primary workspace. It is organized into sections for each part of the
request:

```
┌─────────────────────────────────────────────┐
│ Method  [GET     ]  URL  [http://...]  [Send] │
├─────────────────────────────────────────────┤
│ Tabs: Params  Headers  Body  Auth             │
│                                               │
│ [Request configuration editors]               │
├─────────────────────────────────────────────┤
│ Response                                      │
│ Status: 200    Time: 23ms   Size: 512 bytes    │
│ [Response body viewer]                        │
└─────────────────────────────────────────────┘
```

## Request Editors

### Method and URL

- **Method**: Select the HTTP method (GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS)
- **URL**: Enter the full request URL (path relative to the app, or full URL)

### Query parameters

Add query parameters as key-value pairs. These are appended to the URL as `?key=value`:

```
/search?q=ultraf&page=1
```

### Path parameters

Path parameters are filled into route path placeholders. For a route like `/users/{user_id}`,
enter the value for `user_id`.

### Headers

Add custom request headers:

```
Content-Type: application/json
Authorization: Bearer <token>
X-Custom-Header: value
```

### Body

For requests with a body (POST, PUT, PATCH), choose a body type:

| Body type | Use |
| --- | --- |
| **JSON** | JSON object or array |
| **Text** | Plain text |
| **Form** | URL-encoded form data |

### Authentication

Configure authentication for the request:

- **Bearer token** — attach an `Authorization: Bearer <token>` header
- **Basic auth** — attach `Authorization: Basic <base64>`
- **API key** — attach a custom header with the API key

## Sending a Request

Click **Send** (or press the send button/keyboard shortcut) to execute the request. The request is
sent to the Studio's `/execute` endpoint, which dispatches it to your running application.

The Studio shows:

- **Status code** and reason phrase
- **Response time** (duration)
- **Response size**
- **Response body**

## The Response Viewer

The response viewer displays the response with:

- **Status** — HTTP status code and reason
- **Timing** — request duration
- **Size** — response body size
- **Headers** — response headers (with sensitive values redacted)
- **Body** — the response body, rendered based on content type (JSON, text, HTML)

### Response rendering

| Content type | Rendering |
| --- | --- |
| JSON | Formatted, syntax-highlighted |
| HTML | Rendered preview |
| Text | Plain text |
| Binary | Size and type information |

## Execution Modes

The Explorer supports two execution modes:

| Mode | Description |
| --- | --- |
| **Native** | Invokes the UltraF application in-process — the default, fastest mode |
| **Browser** | Uses an isolated HTTP client with destination allowlists and response limits (opt-in) |

Native execution is the default and recommended mode. Browser execution is disabled by default —
enable it only after reviewing the `ExecutionPolicy`, allowlist, timeout, and response-size settings.

See [Studio Execution Modes](studio-execution-modes.md) for details on execution modes and
[Studio Security](studio-security.md) for the execution policy.

## Summary

- The **Explorer** is the interactive request builder for testing your API
- It provides editors for **method, URL, params, headers, body, and auth**
- Requests are sent via the Studio's `/execute` endpoint
- The **response viewer** shows status, timing, size, headers, and body
- **Native execution** is the default; **browser execution** is opt-in and allowlisted

See [Studio](studio.md) for the full Studio guide, [Studio Collections](studio-collections.md) for
saving requests, and [Studio Environments](studio-environments.md) for variables.
