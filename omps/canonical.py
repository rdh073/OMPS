"""Canonicalization (RFC 8785 JCS) and the three OMPS hash domains.

A portability standard cannot say "exact duplicate hash" or "bundle_hash"
without pinning *which bytes* are hashed. We anchor on RFC 8785 (JSON
Canonicalization Scheme) and define three deliberately separate domains:

- ``bundle_hash``        : tamper-evidence over the exported bytes (keeps
                           ``extensions``; excludes only ``integrity``).
- ``item_content_hash``  : "is this the same memory assertion?" — a projection
                           of exactly ``type``/``subject``/``scope``/``content``.
- ``item_version_hash``  : stable identity of one revision; excludes
                           ``integrity`` and ``extensions`` so appending import
                           provenance never changes identity.
"""

from __future__ import annotations

import hashlib

import rfc8785

CONTENT_HASH_FIELDS = ("type", "subject", "scope", "content")
_VERSION_HASH_EXCLUDE = ("integrity", "extensions")
_BUNDLE_HASH_EXCLUDE = ("integrity",)


def canonicalize(value) -> bytes:
    """Return the RFC 8785 canonical UTF-8 bytes for a JSON value.

    Raises ``rfc8785.CanonicalizationError`` (and subclasses) for input JCS
    cannot represent: non-finite floats, integers outside the IEEE-754 safe
    range. Callers that accept untrusted input handle that explicitly rather
    than swallowing it.
    """

    return rfc8785.dumps(value)


def _digest(payload: bytes) -> str:
    return "sha256:" + hashlib.sha256(payload).hexdigest()


def hash_value(value) -> str:
    return _digest(canonicalize(value))


def item_content_hash(item: dict) -> str:
    projection = {k: item[k] for k in CONTENT_HASH_FIELDS if k in item}
    return hash_value(projection)


def item_version_hash(item: dict) -> str:
    projection = {k: v for k, v in item.items() if k not in _VERSION_HASH_EXCLUDE}
    return hash_value(projection)


def bundle_hash(bundle: dict) -> str:
    projection = {k: v for k, v in bundle.items() if k not in _BUNDLE_HASH_EXCLUDE}
    return hash_value(projection)
