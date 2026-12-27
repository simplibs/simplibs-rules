from typing import Any


def is_nan_value(value: Any) -> bool:
    """Return True if the value is NaN (float or Decimal, quiet or signaling)."""

    # 1. NaN is the only number that is not equal to itself
    try:
        return bool(value != value)

    # 2. A signaling Decimal NaN raises instead of answering
    except ArithmeticError:
        return True

    # 3. The comparison has no single truth value, so this is not a NaN number
    except (TypeError, ValueError):
        return False


_DESIGN_NOTES = """
# is_nan_value — NaN Parameter Check

## Purpose
Tells whether a rule parameter is NaN, so constructors can reject it.

---

## 1. Why `value != value`

It holds for `float` and `Decimal` NaN without importing either type.
`Decimal("sNaN")` raises `InvalidOperation` on any comparison, which also
identifies it. Objects whose comparison has no single truth value (arrays and
the like) are answered with `False` and left to the rule's own checks.
"""
