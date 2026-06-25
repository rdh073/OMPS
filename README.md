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
|-- SPEC.md                          # OMPS-0001 draft specification (normative prose)
|-- schemas/                         # Canonical structural contract (JSON Schema 2020-12)
|   |-- memory-item.schema.json
|   |-- memory-bundle.schema.json
|   `-- deletion-marker.schema.json
|-- omps/                            # Reference validator (drives the schemas)
|   |-- finding.py                   # Structured Finding{rule_id, severity, level, ...}
|   |-- rules.py                     # Single rule registry -> severity/level/section
|   |-- validate_structural.py       # Schema driver
|   |-- validate_semantic.py         # Relational + time checks
|   |-- canonical.py                 # RFC 8785 JCS + three hash domains
|   `-- cli.py
|-- conformance/                     # Canonical behavioral contract
|   |-- vectors/{valid,invalid}/     # Language-neutral test vectors
|   |-- manifest.json                # vector -> expected verdict + rule_ids
|   `-- rules.md                     # Generated from omps/rules.py
|-- tests/                           # Conformance corpus (TDD) + properties (PBT)
|-- examples/
|-- docs/design/                     # Architecture design notes
|-- scripts/validate.py              # Compatibility shim -> omps.cli
|-- pyproject.toml
|-- CONTRIBUTING.md / GOVERNANCE.md / SECURITY.md / CHANGELOG.md / LICENSE
```

The three contracts are kept separate on purpose: `SPEC.md` is the normative
prose, `schemas/` is the canonical machine-readable structure, and
`conformance/` is the behavioral corpus any implementation in any language can
run. The validator does not re-encode the schema rules — it drives them.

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
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"

# validate any item or bundle (errors fail, warnings do not; --strict flips that)
python -m omps.cli examples/*.omps.json
python -m omps.cli --json examples/memory-bundle.omps.json

# run the conformance corpus and property tests
pytest
```

The historical `python3 scripts/validate.py <file>` invocation still works; it is
now a thin shim over the `omps` package.

## Current Status

Draft v0.1.0. The specification is experimental and intended for public review.

## License

Specification text is provided under Apache License 2.0 unless a future standards body adopts a different permissive specification license.

Reference code and scripts are provided under Apache License 2.0.
