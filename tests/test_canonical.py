"""Hash-domain separation (P4): the three hash domains must isolate concerns.

- item_content_hash ignores everything but type/subject/scope/content.
- item_version_hash ignores integrity + extensions (so import audit can be
  appended without changing identity).
- bundle_hash covers extensions (it protects the exported bytes).
"""

from __future__ import annotations

import copy

from omps.canonical import bundle_hash, item_content_hash, item_version_hash

from conftest import load_vector

ITEM = load_vector("valid/minimal-item.omps.json")
BUNDLE = load_vector("valid/minimal-bundle.omps.json")


def test_content_hash_ignores_non_identity_fields():
    base = item_content_hash(ITEM)
    mutated = copy.deepcopy(ITEM)
    mutated["status"] = "inactive"
    mutated["sensitivity"] = "high"
    mutated["revision"] = 99
    mutated.setdefault("extensions", {})["vendor"] = {"x": 1}
    assert item_content_hash(mutated) == base


def test_content_hash_changes_when_assertion_changes():
    base = item_content_hash(ITEM)
    mutated = copy.deepcopy(ITEM)
    mutated["content"]["value"] = "a different assertion"
    assert item_content_hash(mutated) != base


def test_version_hash_ignores_integrity_and_extensions():
    base = item_version_hash(ITEM)
    mutated = copy.deepcopy(ITEM)
    mutated["integrity"] = {"item_hash": "sha256:deadbeef"}
    mutated.setdefault("extensions", {})["import_audit"] = {"imported_at": "2026-06-25T00:00:00Z"}
    assert item_version_hash(mutated) == base


def test_version_hash_changes_on_status_change():
    base = item_version_hash(ITEM)
    mutated = copy.deepcopy(ITEM)
    mutated["status"] = "revoked"
    assert item_version_hash(mutated) != base


def test_bundle_hash_covers_extensions():
    base = bundle_hash(BUNDLE)
    mutated = copy.deepcopy(BUNDLE)
    mutated.setdefault("extensions", {})["vendor"] = "acme"
    assert bundle_hash(mutated) != base


def test_bundle_hash_excludes_integrity():
    base = bundle_hash(BUNDLE)
    mutated = copy.deepcopy(BUNDLE)
    mutated["integrity"] = {"bundle_hash": "sha256:whatever"}
    assert bundle_hash(mutated) == base
