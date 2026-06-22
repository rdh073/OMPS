#!/usr/bin/env python3
"""Lightweight OMPS validator with no third-party dependencies.

This validator checks the mandatory OMPS v0.1.0 fields and selected semantic
rules. It is not a full JSON Schema implementation.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

MEMORY_TYPES = {
    "preference",
    "profile",
    "project_context",
    "workflow",
    "decision",
    "fact",
    "constraint",
    "credential_reference",
    "temporary_context",
    "correction",
    "deletion_marker",
}

SCOPE_TYPES = {
    "user.global",
    "user.app",
    "project",
    "workspace",
    "organization",
    "conversation",
    "device",
    "agent",
}

SENSITIVITY = {"public", "low", "medium", "high", "restricted"}
CONSENT_BASIS = {
    "explicit_user_request",
    "user_confirmed",
    "inferred",
    "admin_policy",
    "imported",
    "system_generated",
}
RETENTION_MODES = {
    "session",
    "conversation",
    "time_limited",
    "until_deleted",
    "policy_controlled",
}
STATUS = {"active", "inactive", "deleted", "revoked", "expired"}

REQUIRED_ITEM_FIELDS = [
    "omps_version",
    "id",
    "type",
    "subject",
    "scope",
    "content",
    "sensitivity",
    "consent",
    "retention",
    "provenance",
    "status",
]

REQUIRED_CONSENT_FIELDS = [
    "basis",
    "exportable",
    "importable",
    "shareable_with_agents",
    "usable_for_personalization",
    "usable_for_training",
    "requires_confirmation_before_use",
]


def error(errors: list[str], path: str, message: str) -> None:
    errors.append(f"{path}: {message}")


def require_object(errors: list[str], value, path: str) -> bool:
    if not isinstance(value, dict):
        error(errors, path, "must be an object")
        return False
    return True


def validate_memory_item(item, path: str = "$") -> list[str]:
    errors: list[str] = []
    if not require_object(errors, item, path):
        return errors

    for field in REQUIRED_ITEM_FIELDS:
        if field not in item:
            error(errors, f"{path}.{field}", "is required")

    if item.get("type") not in MEMORY_TYPES:
        error(errors, f"{path}.type", f"must be one of {sorted(MEMORY_TYPES)}")

    subject = item.get("subject")
    if require_object(errors, subject, f"{path}.subject"):
        if not subject.get("type"):
            error(errors, f"{path}.subject.type", "is required")

    scope = item.get("scope")
    if require_object(errors, scope, f"{path}.scope"):
        if scope.get("type") not in SCOPE_TYPES:
            error(errors, f"{path}.scope.type", f"must be one of {sorted(SCOPE_TYPES)}")

    content = item.get("content")
    if require_object(errors, content, f"{path}.content"):
        if not content.get("format"):
            error(errors, f"{path}.content.format", "is required")
        if "value" not in content:
            error(errors, f"{path}.content.value", "is required")

    if item.get("sensitivity") not in SENSITIVITY:
        error(errors, f"{path}.sensitivity", f"must be one of {sorted(SENSITIVITY)}")

    consent = item.get("consent")
    if require_object(errors, consent, f"{path}.consent"):
        for field in REQUIRED_CONSENT_FIELDS:
            if field not in consent:
                error(errors, f"{path}.consent.{field}", "is required")
        if consent.get("basis") not in CONSENT_BASIS:
            error(errors, f"{path}.consent.basis", f"must be one of {sorted(CONSENT_BASIS)}")
        for field in REQUIRED_CONSENT_FIELDS:
            if field != "basis" and field in consent and not isinstance(consent[field], bool):
                error(errors, f"{path}.consent.{field}", "must be a boolean")

    retention = item.get("retention")
    if require_object(errors, retention, f"{path}.retention"):
        if retention.get("mode") not in RETENTION_MODES:
            error(errors, f"{path}.retention.mode", f"must be one of {sorted(RETENTION_MODES)}")
        if retention.get("mode") == "time_limited" and not retention.get("expires_at"):
            error(errors, f"{path}.retention.expires_at", "is required when mode is time_limited")

    provenance = item.get("provenance")
    if require_object(errors, provenance, f"{path}.provenance"):
        if not provenance.get("created_at"):
            error(errors, f"{path}.provenance.created_at", "is required")
        if not isinstance(provenance.get("created_by"), dict):
            error(errors, f"{path}.provenance.created_by", "must be an object")
        if not isinstance(provenance.get("source"), dict):
            error(errors, f"{path}.provenance.source", "must be an object")
        confidence = provenance.get("confidence")
        if confidence is not None and not (isinstance(confidence, (int, float)) and 0 <= confidence <= 1):
            error(errors, f"{path}.provenance.confidence", "must be a number from 0 to 1")

    if item.get("status") not in STATUS:
        error(errors, f"{path}.status", f"must be one of {sorted(STATUS)}")

    return errors


def validate_bundle(bundle) -> list[str]:
    errors: list[str] = []
    if not require_object(errors, bundle, "$"):
        return errors

    for field in ["omps_version", "bundle_id", "created_at", "created_by", "items"]:
        if field not in bundle:
            error(errors, f"$.{field}", "is required")

    if not isinstance(bundle.get("created_by"), dict):
        error(errors, "$.created_by", "must be an object")

    items = bundle.get("items")
    if not isinstance(items, list):
        error(errors, "$.items", "must be an array")
    else:
        seen_ids: set[str] = set()
        for index, item in enumerate(items):
            errors.extend(validate_memory_item(item, f"$.items[{index}]"))
            item_id = item.get("id") if isinstance(item, dict) else None
            if item_id:
                if item_id in seen_ids:
                    error(errors, f"$.items[{index}].id", "duplicates an earlier item id")
                seen_ids.add(item_id)

    deletion_markers = bundle.get("deletion_markers", [])
    if deletion_markers is not None and not isinstance(deletion_markers, list):
        error(errors, "$.deletion_markers", "must be an array when present")

    return errors


def detect_kind(document) -> str:
    if isinstance(document, dict) and "items" in document and "bundle_id" in document:
        return "bundle"
    return "item"


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate OMPS JSON files.")
    parser.add_argument("paths", nargs="+", help="OMPS item or bundle JSON files")
    args = parser.parse_args()

    exit_code = 0
    for raw_path in args.paths:
        path = Path(raw_path)
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"{path}: failed to read JSON: {exc}", file=sys.stderr)
            exit_code = 1
            continue

        kind = detect_kind(document)
        errors = validate_bundle(document) if kind == "bundle" else validate_memory_item(document)
        if errors:
            print(f"{path}: invalid {kind}", file=sys.stderr)
            for item in errors:
                print(f"  - {item}", file=sys.stderr)
            exit_code = 1
        else:
            print(f"{path}: valid {kind}")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
