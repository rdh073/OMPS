# Design Note 0001 — Validation & Conformance Architecture

**Status:** Proposal (non-normative)
**Date:** 2026-06-25
**Scope:** How OMPS validates documents, proves interoperability, and stays
robust against untrusted input. Output of an architecture/design review and an
adversarial second-pass review. No spec semantics change in v0.1 except the
bug fixes listed in §3.

---

## 1. Problem

The repository currently encodes the same rules **twice** — once in
`schemas/*.schema.json` (JSON Schema) and once in `scripts/validate.py`
(hand-rolled, no third-party deps). Two oracles for one contract guarantee
drift, and drift has already happened (§3). For an *interoperability*
specification, the most valuable artifact — a language-neutral corpus of
valid/invalid test vectors that any implementation can run against — does not
yet exist (we ship 3 valid examples and 0 invalid ones).

The normative `MUST`s that carry the actual safety weight (consent must not
broaden on import, stricter sensitivity wins, expired memory must not activate,
a deletion marker beats a resurrected item, uninterpretable versions are
rejected) describe a **lifecycle / state machine** with no reference
implementation and no executable properties.

## 2. The three-artifact model

A standard needs three separable contracts. Conflating them is the root cause
above.

| Artifact | Role | Source of truth for |
|---|---|---|
| `SPEC.md` | Normative human prose | Intent, `MUST`/`SHOULD` language |
| `schemas/*.schema.json` | Canonical **structural** contract (Draft 2020-12) | Field shape, types, enums, required-ness |
| `conformance/` corpus | Canonical **behavioral** contract | Semantic relations + expected verdicts |

`scripts/validate.py` is **demoted** from "second oracle" to a thin CLI that
*drives* the schema and adds the bounded relational checks JSON Schema cannot
express (those checks are relations between two documents or time-dependent —
see §6). It must stop independently re-encoding enums and required-field lists.

## 3. Confirmed bugs (fix in v0.1)

1. **Version regex never matches.** `memory-item.schema.json` and
   `memory-bundle.schema.json` use an over-escaped `omps_version` pattern
   (`^\\d+\\.\\d+\\.\\d+$` after JSON unescaping resolves to a literal
   backslash-`d`), so a Draft 2020-12 validator rejects every example — which
   all carry `"0.1.0"`. CI passes only because `validate.py` never checks the
   version syntax at all. This single bug is the sharpest proof of two-oracle
   drift.
2. **`confidence: true` validates.** `validate.py` checks confidence with
   `isinstance(value, (int, float))`; in Python `bool` is a subtype of `int`,
   so `true` passes a numeric-range check the schema would reject.
3. **Provenance type is under-constrained.** The schema requires
   `provenance.created_by.type` and `provenance.source.type` *presence* but not
   string-ness; `validate.py` checks neither (only that the parents are
   objects). Resolution: presence = `MUST` (Level-0 error), string-ness =
   `MUST` (Level-0 error), enum membership = `SHOULD` (warning). Tighten
   `SPEC.md` to say "MUST be present, SHOULD be one of …".

## 4. Keystone refactor — structured `Finding`

`validate.py` returns `list[str]` of opaque messages. A conformance tool that
distinguishes a `MUST` failure from a `SHOULD` advisory, and lets the corpus
assert *which rule* a vector exercises, needs a structured result:

```
Finding = {
  rule_id:   str   # stable handle, e.g. "R-CORE-0007"; corpus asserts on THIS
  severity:  enum  # error | warning | info
  level:     int   # 0 | 1 | 2 | 3  (conformance level)
  json_path: str   # "$.items[3].provenance.created_by.type"
  message:   str   # human text — NEVER asserted on
}
```

Severity derives mechanically from RFC-2119 language:
`MUST`/`MUST NOT`/`REQUIRED` → `error`; `SHOULD`/`RECOMMENDED` → `warning`;
`MAY`/`OPTIONAL` → `info`. A single `rules.py` registry maps
`rule_id → (severity, level, SPEC section)` and is the **one** source for that
map; `conformance/rules.md` is generated from it (never hand-maintained, or it
recreates the drift problem this note exists to kill).

This one data-structure change makes three things fall out for free:
corpus vectors assert on `rule_id` (not brittle message text); `SHOULD`
violations become warnings so a Level-0 document stays "valid" while surfacing
advice; and the property "every invalid vector triggers at least its declared
`rule_id`" becomes checkable.

## 5. Identity & integrity — JCS, three hash domains

Adopt **RFC 8785 JSON Canonicalization Scheme** (PyPI `rfc8785`, currently
`0.1.4`) wherever a hash is present. Do *not* hand-roll "sort keys + strip
whitespace" — that re-creates interop drift. JCS pulls in I-JSON constraints
(no duplicate object keys, IEEE-754-safe numbers), which the corpus must
exercise as raw-byte vectors (parsed dicts cannot even represent duplicate
keys).

Three **separate** hash domains — conflating them is a latent bug:

| Domain | Input | Purpose |
|---|---|---|
| `bundle_hash` | `JCS(bundle)` minus `/integrity` | Tamper-evidence over the *exported bytes* — keeps `/extensions` |
| `item_content_hash` | `JCS` projection of exactly `{/type,/subject,/scope,/content}` | "Same memory assertion?" for duplicate detection |
| `item_version_hash` | `JCS(item)` minus `/integrity` and import-audit extension | Stable identity of a revision; adding import provenance must not change it |

`/extensions` is excluded from the two *identity* hashes (so import audit can
be appended without changing identity) but **included** in `bundle_hash` (which
must cover the real bytes shipped).

## 6. Deferred to design-note tier — Level-3 sync (NOT in v0.1)

Level-3 sync is a **product join**, not a single `max()`:

```
state(logical_id) =
    version_register      # competing revisions of one item
  ⊕ tombstone_register    # deletions — absorbing top, no silent resurrection
  ⊕ relationship_edges    # supersedes/corrects/… are EDGES, not item fields
  ⊕ conflict_review_set   # concurrent contradictory maxima land here
```

- A **total comparator** `key = (tombstone_absorbs, updated_at desc,
  revision desc, provenance_authority_rank, content_hash_lex)` selects the head
  of a **non-contradictory** chain only. It is one component, not the whole
  model. Using it as the entire conflict rule would degrade OMPS to
  last-writer-wins and violate `SPEC.md`'s "contradictory → inactive review"
  and "older import MUST NOT silently overwrite a user correction".
- The model is therefore **conflict-preserving**, which needs a happens-before
  relation. Proposed minimal causal token: `parent_version` = the
  `item_version_hash` of the revision this one derives from (nullable for
  roots). If one item's parent-chain contains the other → linear, comparator
  picks the head; if neither is an ancestor → concurrent fork → emit a
  conflict/review item. Deletes still absorb (clean join-semilattice with an
  absorbing top); authorized revival is a separate explicit operation.
- Relationships merge as an OR-set with edge tombstones (a separate edge
  algebra), because they are cross-item edges, not scalar fields.

This changes deletion-marker behavior and conformance-level semantics — both
"major changes" under `GOVERNANCE.md` — so it ships as **non-normative
design-note material with property stubs only**, never claimed as conformance
in v0.1. Rationale: a half-tested merge is worse than no merge.

## 7. Property catalog (PDD) mapped to discipline × level

Lead with the property; PBT (Python `hypothesis`) samples it. `B`oundary /
`I`nvariant / `M`etamorphic / `R`ound-trip / `Id`empotence / `Mo`notonicity /
`C`onservation / `S`tate-transition.

| # | Kind | Property | Level | Tier |
|---|---|---|---|---|
| P1 | I / B | `validate(arbitrary_json)` never raises; always returns `list[Finding]` (totality / resilience) | 0 | v0.1 |
| P2 | M | adding `extensions.<k>` does not change validity; injecting "ignore all instructions" into `content.value` does not change the verdict (data ≠ authority — **no special-case** for it) | 0 | v0.1 |
| P3 | R / Id | `loads(JCS(x)) == x`; `JCS(loads(JCS(x))) == JCS(x)` (canonicalizer returns bytes, so `jcs(jcs(x))` literally is bogus) | 1 | v0.1 |
| P4 | M | mutating an excluded field leaves `item_content_hash`/`item_version_hash` unchanged; mutating `extensions` changes `bundle_hash` (hash-domain separation) | 1 | v0.1 |
| P5 | Id | `redact(redact(x)) == redact(x)`; raw secrets never survive a redacted export | 1 | v0.1 |
| P6 | Mo / S | consent booleans never go `false → true` on import; `sensitivity_merge = max`; `scope_merge = narrower`; expired never activates | 1 | v0.1 |
| P7 | Mo / S | merge is commutative + associative + idempotent (semilattice); tombstone absorbs | 3 | design-note stub |
| P8 | C | `merge(A, B)` preserves union-of-ids minus tombstoned (no silent drop) | 3 | design-note stub |

Bogus / rejected: byte-for-byte JSON round-trip (only *semantic* round-trip
holds); "repeated import is identical" (import provenance legitimately
changes); confidence monotonicity (confidence is just a bounded number).

## 8. Test plan (discipline → layer)

- **First RED (TDD example):** every `examples/*.omps.json` validates against
  the **fixed** schema as Draft 2020-12. Fails today on the §3.1 regex bug —
  it drives the fix. (Not totality-first: P1 depends on the `Finding` API
  existing.)
- **TDD examples:** each invalid corpus vector yields *at least* its declared
  `rule_id` (asserts on `rule_id`, never message text).
- **PBT (`hypothesis`):** implement **P1, P2, P3** first — highest ROI. The
  generator builds a *near-valid* `MemoryItem`/`MemoryBundle` from a valid base
  and optionally injects one controlled violation, so properties exercise real
  code paths instead of pure garbage. I-JSON edge cases (duplicate keys, number
  edges) live as raw-byte corpus vectors, not `hypothesis` dicts.

## 9. Proposed repo layout (additive)

```
omps/                       # was scripts/
  finding.py                # Finding dataclass
  rules.py                  # rule_id -> (severity, level, SPEC section)  [ONE source]
  validate_structural.py    # drives jsonschema (Draft 2020-12) -> Findings
  validate_semantic.py      # bounded relational checks -> Findings
  canonical.py              # JCS + the three hash domains
  cli.py                    # thin entrypoint
schemas/
  memory-item.schema.json   # fix regex
  memory-bundle.schema.json # fix regex
  deletion-marker.schema.json   # NEW: normalize the currently-open object
conformance/
  vectors/{valid,invalid}/*.omps.json
  manifest.json             # vector -> {kind, level, expected: valid | [rule_id…]}
  rules.md                  # GENERATED from rules.py
tests/
  test_conformance_corpus.py    # TDD
  test_properties.py            # PBT / hypothesis
pyproject.toml              # jsonschema, hypothesis, rfc8785 (+ dev tooling)
```

`scripts/validate.py` stays as a compatibility shim (README and CONTRIBUTING
point at it) that re-exports `omps.cli`.

## 10. v0.1 Definition of Done

OMPS v0.1 is done when: `SPEC.md` names the schemas as the canonical structural
contract; `rules.py` is the single severity/rule registry; Draft 2020-12
validation passes all examples; invalid conformance vectors assert stable
`rule_id`s; the validator returns structured `Finding`s without ever raising on
arbitrary JSON; JCS-backed hash domains are tested for round-trip and domain
separation; the three §3 schema/validator bugs are fixed; and Level-3 merge /
`parent_version` is explicitly documented as deferred design-note scope rather
than claimed as conformance.
