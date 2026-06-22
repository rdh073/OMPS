# OMPS: Open Memory Portability Specification

OMPS is a vendor-neutral specification for portable AI agent memory.

It defines a common data model for exporting, importing, reviewing, deleting, and synchronizing memory items used by AI assistants and agent systems. OMPS is not an agent SDK, model API, vector database format, or runtime protocol. It is a portability layer for memory metadata and lifecycle semantics.

## Why OMPS

AI agents increasingly store long-lived context such as preferences, project facts, workflow constraints, decisions, and corrections. Without a common format, this memory becomes locked inside one vendor, app, or framework.

OMPS aims to make memory:

- user portable
- auditable
- consent aware
- provenance preserving
- sensitivity labeled
- retention aware
- deletion safe
- vendor neutral

## Relationship to Other Agent Standards

| Layer | Example Standard or Pattern |
|---|---|
| Agent to tools, data, and apps | MCP |
| Agent to agent | A2A-style protocols |
| Agent memory portability | OMPS |
| Agent tracing and replay | OpenTelemetry-style agent tracing |
| Agent runtime abstraction | Framework-specific SDKs |

## Repository Layout

```text
.
|-- SPEC.md                         # OMPS-0001 draft specification
|-- schemas/
|   |-- memory-item.schema.json      # JSON Schema for a memory item
|   `-- memory-bundle.schema.json    # JSON Schema for a memory bundle
|-- examples/
|   |-- user-preference.omps.json
|   |-- project-context.omps.json
|   `-- memory-bundle.omps.json
|-- scripts/
|   `-- validate.py                  # Lightweight validator with no third-party dependencies
|-- CONTRIBUTING.md
|-- GOVERNANCE.md
|-- SECURITY.md
|-- CHANGELOG.md
`-- LICENSE
```

## Quick Example

```json
{
  "omps_version": "0.1.0",
  "id": "mem_pref_001",
  "type": "preference",
  "subject": { "type": "user", "id": "user_123" },
  "scope": { "type": "user.global" },
  "content": {
    "format": "text/plain",
    "language": "en",
    "value": "User prefers concise English answers."
  },
  "sensitivity": "low",
  "consent": {
    "basis": "explicit_user_request",
    "exportable": true,
    "importable": true,
    "shareable_with_agents": true,
    "usable_for_personalization": true,
    "usable_for_training": false,
    "requires_confirmation_before_use": false
  },
  "retention": { "mode": "until_deleted" },
  "provenance": {
    "created_at": "2026-06-23T00:00:00Z",
    "created_by": { "type": "agent", "id": "agent_001" },
    "source": { "type": "conversation", "ref": "conv_001" },
    "confidence": 1.0
  },
  "status": "active"
}
```

## Validate Examples

```bash
python3 scripts/validate.py examples/user-preference.omps.json
python3 scripts/validate.py examples/project-context.omps.json
python3 scripts/validate.py examples/memory-bundle.omps.json
```

## Current Status

Draft v0.1.0. The specification is experimental and intended for public review.

## License

Specification text is provided under Apache License 2.0 unless a future standards body adopts a different permissive specification license.

Reference code and scripts are provided under Apache License 2.0.
