from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsRulesError
from ...._helpers import safe_repr


def raise_param_nan_error(
    rule_name: str,
    param_name: str,
    value: Any,
) -> NoReturn:
    """Unconditionally raise a ParamError (ValueError) for a NaN rule parameter."""

    # 1. Build and raise the exception
    raise ParamError(
        error_name="RULES_NAN_BOUND_ERROR",
        label=f"{rule_name}.{param_name}",
        expected="a number other than NaN",
        value=value,
        problem=f"Parameter '{param_name}' cannot be NaN ({safe_repr(value)}), because nothing can be compared with it.",
        how_to_fix=(
            f"Provide a real number for '{param_name}'.",
            "Use float('inf') or float('-inf') for an open side.",
        ),
        exception=(SimplibsRulesError, ValueError),
    )


_DESIGN_NOTES = """
# raise_param_nan_error — NaN Parameter Guard

## Purpose
Raises a `ParamError` (wrapping `ValueError`) when a boundary, threshold,
target or tolerance is NaN.

---

## 1. Execution Rationale

* **Silent Failure Otherwise:**
  A NaN bound switches off that side of a range, and a NaN threshold or target
  builds a rule that accepts nothing.
* **Infinity Stays Valid:**
  `inf` and `-inf` compare normally and describe an open side.
"""
