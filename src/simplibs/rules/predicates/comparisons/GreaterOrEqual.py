from contextlib import suppress
from typing import Any
from simplibs.exception import ValidationError
# Outers
from ...base_class import Rule
from .._helpers import is_nan_value
from .._init_validators import raise_param_nan_error
from ...exceptions import SimplibsRulesError
from ..._helpers import safe_repr


class GreaterOrEqual(Rule):
    """Value must be greater than or equal to the given threshold.

    Rule:
        value >= threshold

    Example:
        validate(value, GreaterOrEqual(0))
    """

    __slots__ = ("threshold",)

    # ----------------------------------------------------------------------
    # Constructor initialization
    # ----------------------------------------------------------------------
    def __init__(self, threshold: Any) -> None:

        # 1. A NaN threshold would reject every value
        if is_nan_value(threshold):
            raise_param_nan_error("GreaterOrEqual", "threshold", threshold)

        # 2. Store parameters
        self.threshold = threshold

    # ----------------------------------------------------------------------
    # Rule definition
    # ----------------------------------------------------------------------
    def is_valid(self, value: Any) -> bool:

        # 1. Evaluate the comparison relation
        try:
            return value >= self.threshold

        # 2. Fallback for incomparable input
        except (TypeError, ArithmeticError):
            return False

    # ----------------------------------------------------------------------
    # Description definition
    # ----------------------------------------------------------------------
    def describe(self) -> str:

        # 1. Phrase built from the rule's parameters
        return f">= {safe_repr(self.threshold)}"

    # ----------------------------------------------------------------------
    # Exception definition
    # ----------------------------------------------------------------------
    def build_exception(
        self,
        value: Any,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:

        # 1. Prepare data
        try:
            # Test whether the types are comparable
            # (a Decimal NaN raises here, yet its type is fine: it is a wrong value)
            with suppress(ArithmeticError):
                _ = value >= self.threshold

            # 1.1 When the types are comparable, but the value doesn't satisfy the relation
            problem = f"Value {safe_repr(value)} is less than {safe_repr(self.threshold)}."
            how_to_fix = f"Provide a value greater than or equal to {safe_repr(self.threshold)}."
            exception_type = ValueError

        except TypeError:
            # 1.2 When the types cannot be compared with each other
            problem = f"Cannot compare '{type(value).__name__}' ({safe_repr(value)}) with '{type(self.threshold).__name__}' ({safe_repr(self.threshold)})."
            how_to_fix = f"Provide a value of a type comparable with '{type(self.threshold).__name__}'."
            exception_type = TypeError

        # 2. Build the exception
        return ValidationError(
            error_name="RULES_GREATER_OR_EQUAL_ERROR",
            label=value_name,
            expected=f"value greater than or equal to {safe_repr(self.threshold)}",
            value=value,
            problem=problem,
            context=context,
            how_to_fix=how_to_fix,
            exception=(SimplibsRulesError, exception_type),
        )


_DESIGN_NOTES = """
# GreaterOrEqual — Threshold Comparison Rule (Inclusive Minimum)

## Purpose
The `GreaterOrEqual` rule checks if an input value is numerically or
order-wise greater than or equal to (`>=`) a given threshold.

---

## 1. Execution & Exception Safeguards

* **Safe Evaluation (`is_valid`):**
  Uses targeted `try/except TypeError` around `value >= self.threshold` to
  safely return `False` when comparing incompatible types.
* **Dual Diagnostic Path (`build_exception`):**
  Directly tests boundary comparison to differentiate:
  * A `TypeError` when types are not mutually comparable (e.g. comparing
    string to integer).
  * A `ValueError` (`RULES_GREATER_OR_EQUAL_ERROR`) when the value is comparable
    but less than the threshold.

---

## 2. Exception Card Design

* **Type Failures:** Incompatible type comparisons format problem/fix
  strings as `TypeError`.
* **Value Failures:** Out-of-bounds inputs format problem/fix strings as
  `ValueError` (`RULES_GREATER_OR_EQUAL_ERROR`).

---

## 3. Description

`describe()` returns ">= 0" — the operator itself, the shortest faithful spelling. A short fragment that containers and
the typing layer compose into larger texts ("not ...", "... | ..."); the failure
card keeps its own `expected` sentence.

---

## 4. NaN Parameters

A NaN `threshold` is rejected when the rule is built (`RULES_NAN_BOUND_ERROR`).
`inf` and `-inf` stay valid.

---

## Decimal NaN

Ordering a `Decimal("NaN")` raises `decimal.InvalidOperation` (an
`ArithmeticError`) instead of answering `False` as a `float` NaN does.
`is_valid` treats it as not satisfying the rule, and `build_exception` reports
it as a `ValueError`: the type is comparable, the value is not acceptable.
"""
