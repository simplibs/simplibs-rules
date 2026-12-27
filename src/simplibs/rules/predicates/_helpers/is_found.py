from contextlib import suppress
from typing import Any


def is_found(value: Any, item: Any) -> bool:
    """Return True only if `item in value` answers so without raising."""

    # 1. A comparison that raises does not count as present
    with suppress(ArithmeticError, ValueError):
        return item in value
    return False


_DESIGN_NOTES = """
# is_found — Membership That Survives a Signaling NaN

## Purpose
Lets `HasKeys` list the missing keys even when a comparison raises
`InvalidOperation`.
"""
