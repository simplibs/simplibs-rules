from typing import Any


def is_non_negative_integer(value: Any) -> bool:
    """Return True if the value is an int (not a bool) that is zero or greater."""

    # 1. bool is an int subclass in Python, but never a valid count or length
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


_DESIGN_NOTES = """
# is_non_negative_integer — Count / Length Check

## Purpose
Answers "is this a usable count": an `int` that is zero or greater, with
booleans excluded.

---

## 1. Why a Shared Helper

`HasLength` (`length`, `min_length`, `max_length`) and `IsPi`
(`decimal_places`) validate the same kind of constructor parameter, and both
live in different domains. The check sits in `predicates/_helpers` so neither
domain reaches into the files of the other.
"""
