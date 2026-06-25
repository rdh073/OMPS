# Changelog

## Unreleased

Validation and conformance hardening.

- Fixed the `omps_version` pattern in both schemas (it was over-escaped and
  matched no valid version string).
- Constrained `provenance.created_by.type` and `provenance.source.type` to
  strings in the item schema, and tightened `SPEC.md` to require their presence.
- Named the `schemas/` files as the canonical structural contract; the appendix
  schema in `SPEC.md` is now explicitly a non-normative excerpt.
- Added `schemas/deletion-marker.schema.json`.
- Replaced the hand-rolled validator with the `omps` package, which drives the
  JSON Schemas (single source of truth) and returns structured findings with
  stable rule IDs and severity. `scripts/validate.py` is now a compatibility shim.
- Added a single rule registry (`omps/rules.py`) generating `conformance/rules.md`.
- Added RFC 8785 (JCS) canonicalization and three hash domains (`bundle_hash`,
  `item_content_hash`, `item_version_hash`).
- Added a resource-limit guard so the validator is total over hostile input.
- Added a language-neutral conformance corpus (`conformance/`) plus a TDD corpus
  test and Hypothesis property tests (totality, metamorphic, JCS round-trip,
  hash-domain separation).
- Documented the deferred Level-3 sync design (semilattice merge,
  conflict-preserving with `parent_version`) in `docs/design/0001-*`.

## 0.1.0

Initial draft repository.

- Added `SPEC.md` with OMPS-0001 draft specification.
- Added JSON Schemas for memory items and memory bundles.
- Added examples for user preference, project context, and memory bundle.
- Added lightweight validator script.
- Added contribution, governance, and security documentation.
