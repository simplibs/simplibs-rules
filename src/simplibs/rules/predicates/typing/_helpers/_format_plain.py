from typing import Any
# Outers
from ....base_class import Rule
from ...._helpers import safe_repr


def _format_plain(annotation: Any) -> str:
    """Format an annotation that has no typing origin."""

    # 1. Rule instance used directly as an annotation
    if isinstance(annotation, Rule):
        return annotation.describe()

    # 2. Plain class
    if isinstance(annotation, type):
        return annotation.__name__

    # 3. NewType and other named objects
    name = getattr(annotation, "__name__", None)
    if isinstance(name, str) and name:
        return name

    # 4. Anything else
    return safe_repr(annotation)


_DESIGN_NOTES = """
# _format_plain — Annotation Without an Origin

## Purpose
Spells the annotations that `get_origin` knows nothing about: a `Rule`
instance, a plain class, a `NewType`, or any other object.

---

## 1. Why Separate From `format_annotation`

It is the leaf of the recursion: it never calls back into
`format_annotation`, so it can live in its own file without a cycle. A
`Rule` is described through its own `describe()`, which is contractually
non-raising, and everything unrecognized falls back to `repr()` so building a
rule tree never fails over a text.
"""
