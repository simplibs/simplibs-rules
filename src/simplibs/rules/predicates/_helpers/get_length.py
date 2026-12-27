import math
from typing import Any


def get_length(value: Any) -> int | float:
    """Return len(value), or math.inf when the length does not fit into sys.maxsize.

    Raises:
        TypeError: The value has no len().
    """

    # 1. len() raises OverflowError for e.g. range(10**400)
    try:
        return len(value)
    except OverflowError:
        return math.inf


_DESIGN_NOTES = """
# get_length — Length That Never Overflows

## Purpose
Gives length-based rules an answer for objects longer than `sys.maxsize`.

---

## 1. Why `math.inf`

It is greater than every boundary and equal to none, so "empty", "non-empty",
"at least" and "at most" come out right. A boundary that is itself above
`sys.maxsize` is not distinguished from the real length.
"""
