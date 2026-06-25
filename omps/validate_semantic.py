"""Semantic validation: the relations and time rules JSON Schema cannot express.

Every check guards its inputs (non-dict, non-string) and emits a Finding rather
than raising, so the whole validator is total over arbitrary JSON. The structural
layer separately reports the type errors that make these inputs malformed; here
we only add what the schema cannot see.
"""

from __future__ import annotations

import re
from datetime import datetime

from .finding import Finding
from .rules import make_finding

SUPPORTED_MAJOR = 0

RECOMMENDED_ACTOR_TYPES = {"user", "agent", "application", "admin", "system", "importer"}
RECOMMENDED_SOURCE_TYPES = {
    "conversation",
    "document",
    "manual_entry",
    "import",
    "system_event",
    "admin_policy",
    "unknown",
}

_VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
_RFC3339_UTC_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|\+00:00)$"
)


def _parse_utc(value) -> datetime | None:
    if not isinstance(value, str) or not _RFC3339_UTC_RE.match(value):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _check_version(version, path: str, findings: list[Finding]) -> None:
    if not isinstance(version, str):
        return  # structural R-TYPE already reported it
    match = _VERSION_RE.match(version)
    if not match:
        return  # structural R-PATTERN already reported it
    if int(match.group(1)) != SUPPORTED_MAJOR:
        findings.append(
            make_finding(
                "R-VERSION-UNSUPPORTED",
                f"{path}.omps_version",
                f"unsupported major version {version!r}; this implementation supports {SUPPORTED_MAJOR}.x",
            )
        )


def _check_timestamp(value, path: str, findings: list[Finding]) -> None:
    if value is None:
        return
    if _parse_utc(value) is None:
        findings.append(
            make_finding("R-TIMESTAMP", path, f"{value!r} is not an RFC 3339 UTC timestamp")
        )


def validate_item_semantic(item, path: str = "$") -> list[Finding]:
    findings: list[Finding] = []
    if not isinstance(item, dict):
        return findings

    _check_version(item.get("omps_version"), path, findings)

    provenance = item.get("provenance")
    if isinstance(provenance, dict):
        _check_timestamp(provenance.get("created_at"), f"{path}.provenance.created_at", findings)
        _check_timestamp(provenance.get("updated_at"), f"{path}.provenance.updated_at", findings)

        created_by = provenance.get("created_by")
        if isinstance(created_by, dict) and isinstance(created_by.get("type"), str):
            if created_by["type"] not in RECOMMENDED_ACTOR_TYPES:
                findings.append(
                    make_finding(
                        "R-ADV-ACTOR",
                        f"{path}.provenance.created_by.type",
                        f"{created_by['type']!r} is not a recommended actor type",
                    )
                )
        source = provenance.get("source")
        if isinstance(source, dict) and isinstance(source.get("type"), str):
            if source["type"] not in RECOMMENDED_SOURCE_TYPES:
                findings.append(
                    make_finding(
                        "R-ADV-SOURCE",
                        f"{path}.provenance.source.type",
                        f"{source['type']!r} is not a recommended source type",
                    )
                )

    retention = item.get("retention")
    if isinstance(retention, dict):
        _check_timestamp(retention.get("expires_at"), f"{path}.retention.expires_at", findings)
        _check_timestamp(retention.get("review_after"), f"{path}.retention.review_after", findings)
        if retention.get("mode") == "time_limited":
            created = _parse_utc((provenance or {}).get("created_at") if isinstance(provenance, dict) else None)
            expires = _parse_utc(retention.get("expires_at"))
            if created is not None and expires is not None and expires <= created:
                findings.append(
                    make_finding(
                        "R-EXPIRES-ORDER",
                        f"{path}.retention.expires_at",
                        "expires_at must be after provenance.created_at",
                    )
                )

    return findings


def validate_bundle_semantic(bundle) -> list[Finding]:
    findings: list[Finding] = []
    if not isinstance(bundle, dict):
        return findings

    _check_version(bundle.get("omps_version"), "$", findings)
    _check_timestamp(bundle.get("created_at"), "$.created_at", findings)

    items = bundle.get("items")
    if isinstance(items, list):
        for index, item in enumerate(items):
            findings.extend(validate_item_semantic(item, f"$.items[{index}]"))
    return findings
