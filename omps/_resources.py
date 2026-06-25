"""Locate the canonical JSON Schemas.

The schemas live once, at the repository-root ``schemas/`` directory, and are
the single canonical structural contract. They are loaded relative to this
package file (which resolves correctly for source checkouts and editable
installs) so that no second copy is bundled and kept in sync by hand.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schemas"


def schema_dir() -> Path:
    if not _SCHEMA_DIR.is_dir():
        raise FileNotFoundError(
            f"OMPS schema directory not found at {_SCHEMA_DIR}; "
            "run from a repository checkout"
        )
    return _SCHEMA_DIR


@lru_cache(maxsize=None)
def load_schema(name: str) -> dict:
    return json.loads((schema_dir() / name).read_text(encoding="utf-8"))
