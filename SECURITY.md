# Security Policy

<p align="center">
  <img src="docs/assets/ultra-f-api.png" alt="UltraF API logo" width="180" />
</p>

<p align="center">
  <em>Security is a core design principle in UltraF. This document describes how we handle vulnerability reports.</em>
</p>

## Table of Contents

- [Supported Versions](#supported-versions)
- [Reporting a Vulnerability](#reporting-a-vulnerability)
- [What to Include](#what-to-include)
- [Response Timeline](#response-timeline)
- [Security Features](#security-features)
- [Disclosure Policy](#disclosure-policy)

## Supported Versions

Security fixes are applied to the **latest release** of UltraF. Please upgrade to the
most recent version before reporting an issue that may already be addressed.

| Version | Support Status |
| --- | --- |
| **0.2.x** (latest) | ✅ Actively supported |
| **0.1.x** | ⚠️ Security-only, best effort |
| Earlier | ❌ Not supported |

## Reporting a Vulnerability

**Please do not open a public GitHub issue for security vulnerabilities.**

Instead, report security issues through a **private security advisory** on GitHub:

1. Navigate to the [Security Advisories](https://github.com/mikel-lisam/UltraF-API/security/advisories/new) page
2. Click **"Report a vulnerability"**
3. Fill in the details using the template below

Alternatively, you can email the maintainer directly with a detailed description.

## What to Include

A complete report helps us triage and resolve the issue quickly. Please include:

- **Affected version** — the exact UltraF version and, if applicable, the deployment environment
- **Vulnerability type** — e.g., authentication bypass, injection, information disclosure, CSRF
- **Reproduction steps** — a clear, step-by-step description or a minimal proof of concept
- **Impact assessment** — your understanding of the potential impact and affected components
- **Suggested remediation** — if you have ideas on how to fix the issue, include them

> ⚠️ **Do not include real credentials, personal data, or production logs** in your report.
> Use redacted or synthetic examples instead.

## Response Timeline

We aim to acknowledge all security reports promptly and follow a structured response process:

| Stage | Target |
| --- | --- |
| **Acknowledge receipt** | Within **5 business days** |
| **Initial triage and assessment** | Within **10 business days** |
| **Fix development** | Depends on severity and complexity |
| **Coordinated disclosure** | After the fix is released and verified |

Severity is assessed using the [CVSS](https://www.first.org/cvss/) framework. Critical
issues are prioritized and may receive expedited handling.

## Security Features

UltraF includes several built-in security capabilities to help you build safe applications:

- **Authentication** — JWT, OAuth2, OIDC, API keys, and session management
- **Authorization** — permission-based access control with scopes
- **CSRF protection** — signed, session-bound double-submit tokens
- **CORS** — configurable origin allowlisting
- **Rate limiting** — request rate throttling per client
- **SSRF protection** — server-side request forgery prevention with host allowlisting
- **Secret redaction** — automatic redaction of sensitive values in logs and execution results
- **Security headers** — CSRF, X-Content-Type-Options, X-Frame-Options, and related headers
- **Path traversal prevention** — route-level input sanitization

## Disclosure Policy

When a vulnerability is confirmed and a fix is available:

1. A patch is developed and tested in a private branch
2. The fix is released in a new version with a security note in the [Changelog](CHANGELOG.md)
3. The reporter is notified and credited (if they wish)
4. A public advisory is published after the fix is available

We coordinate disclosure with the reporter to ensure the vulnerability is resolved
before public disclosure.

---

<p align="center">
  <em>Thank you for helping keep UltraF and its users safe.</em>
</p>
