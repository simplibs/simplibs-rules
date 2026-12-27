from typing import Any
from simplibs.exception import ValidationError
# Outers
from ...base_class import Rule
from ...exceptions import SimplibsRulesError
from ..._helpers import safe_repr


class NotEquals(Rule):
    """Value must not be equal (!=) to a specific object.

    Rule:
        value != forbidden

    Example:
        validate(value, NotEquals(0))
    """

    __slots__ = ("forbidden",)

    # ----------------------------------------------------------------------
    # Constructor initialization
    # ----------------------------------------------------------------------
    def __init__(self, forbidden: Any) -> None:
        self.forbidden = forbidden

    # ----------------------------------------------------------------------
    # Rule definition
    # ----------------------------------------------------------------------
    def is_valid(self, value: Any) -> bool:

        # 1. Evaluate inequality
        try:
            return value != self.forbidden

        # 2. A signaling Decimal NaN raises instead of answering
        except ArithmeticError:
            return False

    # ----------------------------------------------------------------------
    # Description definition
    # ----------------------------------------------------------------------
    def describe(self) -> str:

        # 1. Phrase built from the rule's parameters
        return f"not equal to {safe_repr(self.forbidden)}"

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
        problem = f"Value {safe_repr(value)} is equal to forbidden value {safe_repr(self.forbidden)}."
        how_to_fix = f"Provide a value other than {safe_repr(self.forbidden)}."
        exception_type = ValueError

        # 2. Build the exception
        return ValidationError(
            error_name="RULES_NOT_EQUALS_ERROR",
            label=value_name,
            expected=f"value not equal to {safe_repr(self.forbidden)}",
            value=value,
            problem=problem,
            context=context,
            how_to_fix=how_to_fix,
            exception=(SimplibsRulesError, exception_type),
        )


_DESIGN_NOTES = """
# NotEquals — Inequality Exclusion Rule

## Purpose
The `NotEquals` rule validates that an input value is not equal (`!=`) to a
specific forbidden object or value.

---

## 1. Execution & Type Safety

* **Universal Comparison:**
  Accepts any value types. In Python, inequality checks (`!=`) safely
  return `True` for non-matching or incompatible types without throwing
  `TypeError`.
* **Zero Exception Overhead:**
  Requires no exception handling in `is_valid` as inequality checks are
  natively safe across Python types.

---

## 2. Exception Card Design

* **Error Classification:** Uses `RULES_NOT_EQUALS_ERROR` wrapping a
  `ValueError`.
* **Fix Guidance:** Provides immediate actionable advice to substitute the
  forbidden value.

---

## 3. Description

`describe()` returns "not equal to 0" — the relation and the forbidden value. A short fragment that containers and
the typing layer compose into larger texts ("not ...", "... | ..."); the failure
card keeps its own `expected` sentence.

---

## Signaling Decimal NaN

Comparing `Decimal("sNaN")` raises `decimal.InvalidOperation`. `is_valid`
answers `False`: a value that cannot be compared does not satisfy the rule.
"""
