from typing import Any
# Outers
from ....base_class import Rule
from ...._helpers import safe_repr


def _describe_metadata(item: Any) -> str:
    """Describe one Annotated metadata item."""

    # 1. A Rule describes itself, a callable is named by its `__name__`
    if isinstance(item, Rule):
        return item.describe()
    return getattr(item, "__name__", safe_repr(item))


_DESIGN_NOTES = """
# _describe_metadata — One Annotated Metadata Item

## Purpose
Gives the short text of a single validating `Annotated` metadata item: a
rule's `describe()`, or the name of a callable predicate.

---

## 1. Only Validating Items Arrive Here

`format_annotation` passes only items accepted by `is_validating_metadata`,
so the fallback to `repr()` is a safety net for callables without a
`__name__` (for example a `functools.partial`), not a path for foreign
metadata.
"""
