"""The structured result type produced by every OMPS validation check.

A ``Finding`` is the keystone of the conformance design: validators emit
findings (never opaque strings), so the conformance corpus asserts on the
stable ``rule_id`` rather than on brittle human message text.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Severity(str, Enum):
    """Maps directly to RFC 2119 language in SPEC.md.

    ``MUST``/``REQUIRED`` -> ``error``; ``SHOULD``/``RECOMMENDED`` -> ``warning``;
    ``MAY``/``OPTIONAL`` -> ``info``.
    """

    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: Severity
    level: int
    json_path: str
    message: str

    @property
    def is_error(self) -> bool:
        return self.severity is Severity.ERROR

    def as_dict(self) -> dict:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity.value,
            "level": self.level,
            "json_path": self.json_path,
            "message": self.message,
        }

    def __str__(self) -> str:
        return f"[{self.severity.value}] {self.rule_id} {self.json_path}: {self.message}"
