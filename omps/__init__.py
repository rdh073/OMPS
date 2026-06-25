"""OMPS reference validator and conformance tooling.

Public API:

    validate(document, kind=None) -> list[Finding]
        Total over arbitrary parsed JSON: never raises, always returns findings.

    detect_kind(document) -> "bundle" | "item"
"""

from __future__ import annotations

from .canonical import bundle_hash, item_content_hash, item_version_hash
from .finding import Finding, Severity
from .limits import DEFAULT_LIMITS, Limits, exceeds_limits
from .rules import Rule, all_rules, get_rule, make_finding
from .validate_semantic import validate_bundle_semantic, validate_item_semantic
from .validate_structural import validate_structural

__all__ = [
    "validate",
    "detect_kind",
    "has_errors",
    "Finding",
    "Severity",
    "Rule",
    "all_rules",
    "get_rule",
    "make_finding",
    "bundle_hash",
    "item_content_hash",
    "item_version_hash",
    "Limits",
    "DEFAULT_LIMITS",
]

__version__ = "0.1.0"


def detect_kind(document) -> str:
    """Discriminate bundle vs item.

    Uses an OR heuristic (``bundle_id`` *or* ``items``) so a bundle that is
    *missing* its required ``bundle_id`` is still validated as a bundle — and
    reports R-REQUIRED — instead of being misclassified as an item and drowning
    the user in irrelevant errors.
    """

    if isinstance(document, dict) and ("bundle_id" in document or "items" in document):
        return "bundle"
    return "item"


def validate(document, kind: str | None = None, limits: Limits = DEFAULT_LIMITS) -> list[Finding]:
    reason = exceeds_limits(document, limits)
    if reason is not None:
        return [make_finding("R-LIMITS", "$", reason)]

    if not isinstance(document, dict):
        return [make_finding("R-JSON", "$", "document must be a JSON object")]

    if kind is None:
        kind = detect_kind(document)

    findings = list(validate_structural(document, kind))
    if kind == "bundle":
        findings += validate_bundle_semantic(document)
    else:
        findings += validate_item_semantic(document, "$")
    return findings


def has_errors(findings: list[Finding]) -> bool:
    return any(f.is_error for f in findings)
