# Studio Visual Testing

<p align="center">
  <img src="assets/ultra-f-api.png" alt="UltraF API logo" width="200" />
</p>

The Studio's visual builder lets you create test runs that combine requests, assertions, variables,
and multiple steps — all composed visually without writing code. This guide covers building test
flows, configuring assertions, and running them.

## Table of Contents

- [Overview](#overview)
- [Opening the Visual Builder](#opening-the-visual-builder)
- [Building a Test Run](#building-a-test-run)
- [Steps](#steps)
- [Assertions](#assertions)
- [Variables in Test Runs](#variables-in-test-runs)
- [Running a Test Run](#running-a-test-run)
- [Test Results](#test-results)

## Overview

The visual builder combines:

- **Requests** — HTTP requests to send
- **Assertions** — checks on responses
- **Variables** — values that steps can reference and update
- **Test runs** — ordered sequences of steps that execute together

This lets you test multi-step flows (create → read → update → delete) and verify each step's
response without writing script code.

## Opening the Visual Builder

1. Start your UltraF application
2. Launch the Studio UI
3. Open the **Visual Builder** page in the Studio navigation

## Building a Test Run

A test run is an ordered list of steps. Start by creating a new test run and adding steps:

```
Test Run: "User CRUD Flow"
┌──────────────────────────────────────────┐
│ Step 1: POST /users        (create)       │
│ Step 2: GET /users/{{id}}  (read)        │
│ Step 3: PUT /users/{{id}}  (update)      │
│ Step 4: DELETE /users/{{id}} (delete)    │
└──────────────────────────────────────────┘
```

### Adding steps

1. Click **Add Step**
2. Choose the request (or compose a new one)
3. Configure assertions for the step
4. Repeat for each step in the flow

## Steps

Each step is an HTTP request with optional assertions. Steps execute in order.

### Step configuration

A step includes:

| Component | Description |
| --- | --- |
| **Request** | Method, URL, headers, body, auth |
| **Assertions** | Checks to run against the response |
| **Variables** | Values to save from the response for later steps |

### Extracting values

A step can save values from its response into variables for later steps to reference:

```
Step 1: POST /users
  Response body: {"id": 1, "name": "Alice"}
  Save: id → {{userId}}
```

Later steps reference the saved variable:

```
Step 2: GET /users/{{userId}}
```

## Assertions

Assertions verify that a response meets expectations. The visual builder supports these assertion
types:

| Assertion type | What it checks |
| --- | --- |
| **Status** | Response status code (e.g., `200`, `201`) |
| **Headers** | Response headers (presence, value) |
| **Text** | Response body contains specific text |
| **JSON** | Response body matches a JSON structure |
| **JSON path** | A value at a JSON path (e.g., `$.data.id`) |

### Configuring assertions

For each step, add assertions in the inspector:

```
Step 1: POST /users
  Assertions:
  ✓ Status is 201
  ✓ JSON path $.id exists
```

### Assertion examples

**Status assertion:**

```
Status equals 201
```

**JSON path assertion:**

```
JSON path $.data.name equals "Alice"
```

**Text assertion:**

```
Body contains "created"
```

**Header assertion:**

```
Header Location contains "/users/"
```

## Variables in Test Runs

Variables let steps share state across a test run:

- **Pre-defined variables** — set before running (e.g., a base URL or token)
- **Extracted variables** — saved from a response during the run
- **Referenced variables** — used in later steps' URLs, headers, bodies, and assertions

### Variable lifecycle

```
Pre-defined variables → Step 1 (extract {{userId}}) → Step 2 (use {{userId}}) → ...
```

1. Pre-defined variables are available from the start
2. Each step can save values from its response into variables
3. Subsequent steps reference those variables

### Example

```
Pre-defined: BASE_URL = http://localhost:8000

Step 1: POST {{BASE_URL}}/users
  Save: id → {{userId}}

Step 2: GET {{BASE_URL}}/users/{{userId}}
  Assert: Status is 200
```

## Running a Test Run

1. Open the test run in the Visual Builder
2. Click **Run** to execute all steps in order
3. The Studio executes each step and evaluates its assertions

Steps execute sequentially. If a step fails an assertion, the run continues (or stops, depending on
configuration) and reports the failure.

## Test Results

After running, the Studio reports results for each step:

| Result | Meaning |
| --- | --- |
| **Pass** | The request succeeded and all assertions passed |
| **Fail** | The request failed or an assertion did not pass |

### Result details

For each step, the Studio shows:

- **Request** — method, URL, headers, body
- **Response** — status, headers, body
- **Assertions** — each assertion's pass/fail status and detail
- **Duration** — request time

### Debugging failures

When a step fails:

1. Inspect the response — check status, body, and headers
2. Review the assertion details — which assertion failed and why
3. Check variables — verify extracted values are correct
4. Re-run after fixing the request or assertions

## Summary

- The **visual builder** creates test runs combining requests, assertions, variables, and steps
- **Steps** are HTTP requests that execute in order
- **Assertions** check status, headers, text, JSON, and JSON paths
- **Variables** share state across steps — pre-defined and extracted from responses
- **Run** executes all steps and reports pass/fail per step
- Inspect response and assertion details to **debug** failures

See [Studio](studio.md) for the full Studio guide, [Studio Collections](studio-collections.md) for
saving requests, and [Testing](testing.md) for programmatic API testing.
