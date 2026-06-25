"""Thin CLI over the validator. Errors fail the run; warnings do not (use
``--strict`` to fail on warnings too)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import detect_kind, validate
from .finding import Severity


def _emit_text(path: Path, kind: str, findings, stream) -> None:
    errors = [f for f in findings if f.severity is Severity.ERROR]
    warnings = [f for f in findings if f.severity is Severity.WARNING]
    if not errors:
        label = "valid" if not warnings else "valid (with warnings)"
        print(f"{path}: {label} {kind}")
    else:
        print(f"{path}: invalid {kind}", file=stream)
    for finding in findings:
        print(f"  - {finding}", file=stream)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate OMPS items and bundles.")
    parser.add_argument("paths", nargs="+", help="OMPS item or bundle JSON files")
    parser.add_argument("--kind", choices=["item", "bundle"], help="force document kind")
    parser.add_argument("--json", action="store_true", help="emit findings as JSON")
    parser.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = parser.parse_args(argv)

    exit_code = 0
    json_report = []
    for raw_path in args.paths:
        path = Path(raw_path)
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"{path}: failed to read JSON: {exc}", file=sys.stderr)
            exit_code = 1
            continue

        kind = args.kind or detect_kind(document)
        findings = validate(document, kind=kind)
        failed = any(
            f.severity is Severity.ERROR or (args.strict and f.severity is Severity.WARNING)
            for f in findings
        )
        if failed:
            exit_code = 1

        if args.json:
            json_report.append(
                {"path": str(path), "kind": kind, "findings": [f.as_dict() for f in findings]}
            )
        else:
            _emit_text(path, kind, findings, sys.stderr if failed else sys.stdout)

    if args.json:
        print(json.dumps(json_report, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
