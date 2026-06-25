"""TDD layer: the language-neutral conformance corpus is the behavioral
contract. Every vector asserts on a stable ``rule_id``, never on message text."""

from __future__ import annotations

import pytest

from omps import has_errors, validate
from omps.rules import render_markdown

from conftest import CONFORMANCE, EXAMPLES, load_json, load_vector

_MANIFEST = load_json(CONFORMANCE / "manifest.json")["vectors"]


@pytest.mark.parametrize("entry", _MANIFEST, ids=[v["path"] for v in _MANIFEST])
def test_vector_matches_manifest(entry):
    document = load_vector(entry["path"])
    findings = validate(document, kind=entry["kind"])
    got = {f.rule_id for f in findings}

    assert has_errors(findings) == (not entry["valid"]), (
        f"{entry['path']}: valid={entry['valid']} but findings={[str(f) for f in findings]}"
    )
    for rule_id in entry["expect_rules"]:
        assert rule_id in got, f"{entry['path']}: expected {rule_id}, got {sorted(got)}"


# The first RED of this build: the published examples must validate against the
# fixed Draft 2020-12 schema. Before the omps_version regex fix this failed.
_EXAMPLE_FILES = sorted(EXAMPLES.glob("*.omps.json"))


@pytest.mark.parametrize("path", _EXAMPLE_FILES, ids=[p.name for p in _EXAMPLE_FILES])
def test_published_examples_are_valid(path):
    findings = validate(load_json(path))
    assert not has_errors(findings), [str(f) for f in findings]


def test_rules_md_is_in_sync_with_registry():
    """rules.md is generated from rules.py; a drift here re-creates exactly the
    two-source problem this design exists to kill."""
    on_disk = (CONFORMANCE / "rules.md").read_text(encoding="utf-8")
    assert on_disk == render_markdown(), "run `python -m omps.rules > conformance/rules.md`"
