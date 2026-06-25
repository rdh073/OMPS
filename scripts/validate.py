#!/usr/bin/env python3
"""Compatibility shim.

The OMPS validator now lives in the ``omps`` package, which drives the canonical
JSON Schemas in ``schemas/`` (a single source of truth) and returns structured
findings. This script preserves the historical invocation
``python3 scripts/validate.py file.omps.json`` by delegating to ``omps.cli``.

It requires the package's dependencies (``jsonschema``, ``rfc8785``); install
them with ``pip install -e .`` from the repository root.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from omps.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
