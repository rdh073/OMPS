"""Bounded-resource guard so the validator stays resilient against hostile input.

SPEC §26.6: importers SHOULD enforce limits on bundle size, item count, field
size, and nesting depth. A validator that recurses into an adversarial bundle is
itself a denial-of-service vector, so we walk the document once with explicit
caps before handing it to the schema engine.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Limits:
    max_depth: int = 64
    max_nodes: int = 200_000
    max_string: int = 1_000_000
    max_array: int = 50_000


DEFAULT_LIMITS = Limits()


def exceeds_limits(value, limits: Limits = DEFAULT_LIMITS) -> str | None:
    """Return a human reason if ``value`` breaches a limit, else ``None``.

    Iterative (explicit stack) so a deeply nested document cannot blow the
    Python recursion limit before we get the chance to reject it.
    """

    nodes = 0
    stack = [(value, 1)]
    while stack:
        current, depth = stack.pop()
        nodes += 1
        if nodes > limits.max_nodes:
            return f"document has more than {limits.max_nodes} nodes"
        if depth > limits.max_depth:
            return f"document nesting exceeds depth {limits.max_depth}"
        if isinstance(current, str):
            if len(current) > limits.max_string:
                return f"a string exceeds {limits.max_string} characters"
        elif isinstance(current, dict):
            if len(current) > limits.max_array:
                return f"an object has more than {limits.max_array} members"
            for key, child in current.items():
                if isinstance(key, str) and len(key) > limits.max_string:
                    return f"an object key exceeds {limits.max_string} characters"
                stack.append((child, depth + 1))
        elif isinstance(current, list):
            if len(current) > limits.max_array:
                return f"an array has more than {limits.max_array} elements"
            for child in current:
                stack.append((child, depth + 1))
    return None
