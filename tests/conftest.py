from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CONFORMANCE = REPO / "conformance"
EXAMPLES = REPO / "examples"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_vector(relpath: str):
    return load_json(CONFORMANCE / "vectors" / relpath)
