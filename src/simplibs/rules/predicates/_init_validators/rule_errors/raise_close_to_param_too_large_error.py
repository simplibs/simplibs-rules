from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsRulesError


def raise_close_to_param_too_large_error(
    param_name: str,
    value: Any,
) -> NoReturn:
    """Unconditionally raise a ParamError (ValueError) for a CloseTo int too large for a float."""

    # 1. Build and raise the exception
    raise ParamError(
        error_name="RULES_PARAM_TOO_LARGE_ERROR",
        label=f"CloseTo.{param_name}",
        expected="a number that fits into a float",
        value=value,
        problem=f"Parameter '{param_name}' is too large to be converted to a float.",
        how_to_fix=(
            f"Provide a smaller number for '{param_name}'.",
            "Example: CloseTo(10.0, abs_tol=0.5)",
        ),
        exception=(SimplibsRulesError, ValueError),
    )


_DESIGN_NOTES = """
# raise_close_to_param_too_large_error — Oversized Parameter Guard

## Purpose
Raises a `ParamError` (wrapping `ValueError`) when `target`, `rel_tol` or
`abs_tol` of `CloseTo` is an int too large for a `float`.

---

## 1. Execution Rationale

`CloseTo` stores its parameters as `float`. Without this guard the conversion
raises a plain `OverflowError`.
"""
