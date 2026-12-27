from contextlib import suppress
from typing import Any


def is_searchable(value: Any, item: Any) -> bool:
    """Return False if `item in value` raises TypeError."""

    # 1. A signaling NaN or a refused value raises, yet the types are fine
    try:
        with suppress(ArithmeticError, ValueError):
            _ = item in value
    except TypeError:
        return False
    return True


_DESIGN_NOTES = """
# is_searchable — Membership Type Check

## Purpose
Lets `HasItem`, `HasKey` and `HasKeys` tell "cannot be searched" (`TypeError`)
from "searched and not found" (`ValueError` / `KeyError`) in their cards.
"""
