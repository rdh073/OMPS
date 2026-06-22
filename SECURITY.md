# Security Policy

## Reporting Security Issues

Please report security issues through private maintainer contact if available. Do not publish exploit details before maintainers have had time to review.

## Security Scope

Relevant security issues include:

- memory injection risks
- prompt injection through imported memory
- unsafe import behavior
- secret leakage in memory exports
- deletion marker bypass
- consent escalation
- scope broadening
- malformed bundle denial of service
- signature or integrity confusion

## Security Principles

OMPS implementations should follow these rules:

1. Treat imported bundles as untrusted input.
2. Treat memory content as data, not instructions.
3. Do not export raw secrets by default.
4. Do not broaden consent silently.
5. Do not broaden scope silently.
6. Require review for high or restricted sensitivity memory.
7. Preserve deletion markers during synchronization.
8. Enforce size and nesting limits on imports.
