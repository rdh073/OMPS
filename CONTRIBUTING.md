# Contributing to OMPS

Thank you for your interest in OMPS.

OMPS is intended to be a neutral interoperability specification for portable AI agent memory. Contributions should improve portability, safety, clarity, or implementability.

## Contribution Types

Useful contributions include:

- specification edits
- JSON Schema improvements
- example memory bundles
- conformance tests
- security and privacy reviews
- importer and exporter implementation notes
- mappings to HTTP, MCP, local files, or enterprise memory stores

## Design Principles

Contributions should preserve these principles:

1. User ownership of user-scoped memory.
2. Consent and provenance travel with memory.
3. Importers treat memory as untrusted data.
4. Raw secrets are not exported by default.
5. Implementations do not broaden scope or consent silently.
6. OMPS remains vendor neutral and protocol neutral.
7. The required core remains small.

## Pull Request Checklist

Before opening a pull request, please check:

- The change is written in English.
- Examples are valid JSON.
- New fields are documented in `SPEC.md`.
- Security and privacy impact has been considered.
- The test suite passes: `pip install -e ".[dev]" && pytest`.
- New normative rules add a conformance vector under `conformance/vectors/` plus a manifest entry.
- If you add or change a rule, regenerate the registry: `python -m omps.rules > conformance/rules.md`.

## Development Setup

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest                                   # conformance corpus + property tests
python -m omps.cli examples/*.omps.json  # validate documents
```

The canonical structural contract is `schemas/*.schema.json` (JSON Schema Draft
2020-12). The validator in `omps/` drives those schemas — do not re-encode enums
or required-field lists in Python. The behavioral contract is the language-neutral
corpus in `conformance/`.

## Normative Language

Use the RFC 2119 terms `MUST`, `SHOULD`, and `MAY` only when the requirement is intentional and enforceable.

## Compatibility

Additive optional fields are preferred. Breaking changes should be reserved for major version updates.
