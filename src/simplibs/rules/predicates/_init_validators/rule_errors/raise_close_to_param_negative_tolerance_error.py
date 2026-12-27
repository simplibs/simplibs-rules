from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsRulesError
from ...._helpers import safe_repr


def raise_close_to_param_negative_tolerance_error(
    param_name: str,
    value: Any,
) -> NoReturn:
    """Unconditionally raise a ParamError (ValueError) for a negative CloseTo tolerance."""

    # 1. Build and raise the exception
    raise ParamError(
        error_name="RULES_NEGATIVE_TOLERANCE_ERROR",
        label=f"CloseTo.{param_name}",
        expected="a tolerance that is zero or greater",
        value=value,
        problem=f"Parameter '{param_name}' cannot be negative ({safe_repr(value)}).",
        how_to_fix=(
            f"Provide zero or a positive number for '{param_name}'.",
            "Example: CloseTo(10.0, abs_tol=0.5)",
        ),
        exception=(SimplibsRulesError, ValueError),
    )


_DESIGN_NOTES = """
# raise_close_to_param_negative_tolerance_error — Negative Tolerance Guard

## Purpose
Raises a `ParamError` (wrapping `ValueError`) when `rel_tol` or `abs_tol` of
`CloseTo` is negative.

---

## 1. Execution Rationale

`math.isclose` rejects a negative tolerance only when it is called, so without
this guard the rule would be built and fail later with a plain `ValueError`.
"""
