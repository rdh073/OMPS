"""The single source of truth mapping ``rule_id`` -> (severity, level, section).

Both the structural and semantic validators construct findings through
``make_finding`` so that severity and conformance level are never re-declared at
the call site. ``conformance/rules.md`` is generated from this registry
(``python -m omps.rules`` prints it) and must never be hand-maintained.
"""

from __future__ import annotations

from dataclasses import dataclass

from .finding import Finding, Severity


@dataclass(frozen=True)
class Rule:
    rule_id: str
    severity: Severity
    level: int
    section: str
    summary: str


_RULES: dict[str, Rule] = {}


def _register(rule: Rule) -> Rule:
    if rule.rule_id in _RULES:
        raise ValueError(f"duplicate rule_id {rule.rule_id!r}")
    _RULES[rule.rule_id] = rule
    return rule


# --- Structural rules (Level 0, derived from the canonical JSON Schema) -------
_register(Rule("R-JSON", Severity.ERROR, 0, "SPEC §7", "Document must be a JSON object"))
_register(Rule("R-LIMITS", Severity.ERROR, 1, "SPEC §26.6", "Document exceeds safe resource limits"))
_register(Rule("R-REQUIRED", Severity.ERROR, 0, "SPEC §8/§9", "A required field is missing"))
_register(Rule("R-TYPE", Severity.ERROR, 0, "SPEC §8", "A field has the wrong JSON type"))
_register(Rule("R-ENUM", Severity.ERROR, 0, "SPEC §11/§13/§14/§15/§18", "A field value is not an allowed enum member"))
_register(Rule("R-PATTERN", Severity.ERROR, 0, "SPEC §29", "A field does not match the required pattern"))
_register(Rule("R-MINLENGTH", Severity.ERROR, 0, "SPEC §8", "A string is shorter than the minimum length"))
_register(Rule("R-RANGE", Severity.ERROR, 0, "SPEC §17", "A number is outside the allowed range"))
_register(Rule("R-SCHEMA", Severity.ERROR, 0, "SPEC Appendix A", "Structural schema violation"))

# --- Semantic rules (relations / time, which JSON Schema cannot express) ------
_register(Rule("R-VERSION-UNSUPPORTED", Severity.ERROR, 1, "SPEC §29", "omps_version is not interpretable by this implementation"))
_register(Rule("R-TIMESTAMP", Severity.ERROR, 0, "SPEC §6", "A timestamp must be RFC 3339 in UTC"))
_register(Rule("R-EXPIRES-ORDER", Severity.ERROR, 1, "SPEC §16", "retention.expires_at must be after provenance.created_at"))

# --- Advisory rules (SHOULD -> warning) ---------------------------------------
_register(Rule("R-ADV-ACTOR", Severity.WARNING, 0, "SPEC §17", "provenance.created_by.type SHOULD be a recommended actor type"))
_register(Rule("R-ADV-SOURCE", Severity.WARNING, 0, "SPEC §17", "provenance.source.type SHOULD be a recommended source type"))


def get_rule(rule_id: str) -> Rule:
    return _RULES[rule_id]


def all_rules() -> list[Rule]:
    return sorted(_RULES.values(), key=lambda r: r.rule_id)


def make_finding(rule_id: str, json_path: str, message: str | None = None) -> Finding:
    rule = _RULES[rule_id]
    return Finding(
        rule_id=rule.rule_id,
        severity=rule.severity,
        level=rule.level,
        json_path=json_path,
        message=message or rule.summary,
    )


def render_markdown() -> str:
    lines = [
        "# OMPS Conformance Rule Registry",
        "",
        "> Generated from `omps/rules.py` via `python -m omps.rules`. Do not edit by hand.",
        "",
        "| Rule ID | Severity | Level | Section | Summary |",
        "|---|---|---:|---|---|",
    ]
    for rule in all_rules():
        lines.append(
            f"| `{rule.rule_id}` | {rule.severity.value} | {rule.level} | {rule.section} | {rule.summary} |"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(render_markdown(), end="")
