"""Structural validation: drive the canonical JSON Schema, emit Findings.

This module is a thin driver over the schemas in ``schemas/``. It does not
re-encode any enum or required-field list — that is the whole point of demoting
the old hand-rolled validator to a single source of truth.
"""

from __future__ import annotations

from functools import lru_cache

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from ._resources import load_schema
from .finding import Finding
from .rules import make_finding

# jsonschema reports the failing keyword; map it to a stable OMPS rule_id.
_KEYWORD_TO_RULE = {
    "required": "R-REQUIRED",
    "type": "R-TYPE",
    "enum": "R-ENUM",
    "const": "R-ENUM",
    "pattern": "R-PATTERN",
    "minLength": "R-MINLENGTH",
    "minimum": "R-RANGE",
    "maximum": "R-RANGE",
    "exclusiveMinimum": "R-RANGE",
    "exclusiveMaximum": "R-RANGE",
}


@lru_cache(maxsize=None)
def _registry() -> Registry:
    item = load_schema("memory-item.schema.json")
    bundle = load_schema("memory-bundle.schema.json")
    resources = [
        (item["$id"], Resource.from_contents(item)),
        (bundle["$id"], Resource.from_contents(bundle)),
    ]
    return Registry().with_resources(resources)


@lru_cache(maxsize=None)
def _validator(kind: str) -> Draft202012Validator:
    name = "memory-bundle.schema.json" if kind == "bundle" else "memory-item.schema.json"
    schema = load_schema(name)
    return Draft202012Validator(schema, registry=_registry())


def _json_path(path) -> str:
    out = "$"
    for token in path:
        out += f"[{token}]" if isinstance(token, int) else f".{token}"
    return out


def validate_structural(document, kind: str) -> list[Finding]:
    validator = _validator(kind)
    findings: list[Finding] = []
    # Sort for deterministic output across runs / Python versions.
    for error in sorted(validator.iter_errors(document), key=lambda e: (list(e.absolute_path), e.validator)):
        rule_id = _KEYWORD_TO_RULE.get(error.validator, "R-SCHEMA")
        findings.append(make_finding(rule_id, _json_path(error.absolute_path), error.message))
    return findings
