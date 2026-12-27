from typing import Any
from simplibs.exception import ValidationError
# Outers
from ...base_class import Rule
from .._helpers import get_length
from ...exceptions import SimplibsRulesError
from ..._helpers import safe_repr


class NotEmpty(Rule):
    """Value must not be empty (truthy length via len()).

    Rule:
        len(value) > 0

    Example:
        validate(value, NotEmpty())
    """

    __slots__ = ()

    # ----------------------------------------------------------------------
    # Rule definition
    # ----------------------------------------------------------------------
    def is_valid(self, value: Any) -> bool:

        # 1. Evaluate whether the value supports the len() interface and its length is greater than 0
        return (

            # 1.1 Check that the value supports the __len__ method
            hasattr(value, "__len__")

            # 1.2 Check that the object's length is greater than 0
            and get_length(value) > 0
        )

    # ----------------------------------------------------------------------
    # Description definition
    # ----------------------------------------------------------------------
    def describe(self) -> str:

        # 1. Fixed phrase
        return "non-empty"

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
        # 1.1 When value does not support len()
        if not hasattr(value, "__len__"):
            problem = f"Value {safe_repr(value)} of type '{type(value).__name__}' does not support len()."
            how_to_fix = "Provide a sized container or collection (e.g., list, dict, str, set)."
            exception_type = TypeError

        # 1.2 When value is empty (len == 0)
        else:
            problem = f"Value {safe_repr(value)} is empty (length is 0)."
            how_to_fix = "Provide a container or collection with at least one element."
            exception_type = ValueError

        # 2. Build the exception
        return ValidationError(
            error_name="RULES_NOT_EMPTY_ERROR",
            label=value_name,
            expected="non-empty container/collection",
            value=value,
            problem=problem,
            context=context,
            how_to_fix=how_to_fix,
            exception=(SimplibsRulesError, exception_type),
        )


_DESIGN_NOTES = """
# NotEmpty — Non-Empty Container Validation Rule

## Purpose
The `NotEmpty` rule validates that a container/collection supports `len()`
and contains at least one item (`len(value) > 0`).

---

## 1. Execution Rationale & Safeguards

* **Explicit Interface Guard (`is_valid`):**
  Uses explicit `hasattr(value, "__len__")` check to safely reject
  non-sized objects without catching unrelated runtime errors inside
  custom `__len__` implementations.
* **Dual Diagnostic Path (`build_exception`):**
  Uses identical internal `if/else` branching on `hasattr(value, "__len__")`
  to assemble:
  * A `TypeError` when the input lacks `__len__`.
  * A `ValueError` (`RULES_NOT_EMPTY_ERROR`) when the input is a valid sized
    container with `len == 0`.

---

## 2. Exception Card Design

* **Type Failures:** Evaluated inputs without `__len__` support format
  problem/fix strings as `TypeError`.
* **Empty Failures:** Evaluated containers that are empty format
  problem/fix strings as `ValueError` (`RULES_NOT_EMPTY_ERROR`).

---

## 3. Description

`describe()` returns "non-empty" — deliberately not "not empty", so `Not(NotEmpty())` never reads "not not empty". A short fragment that containers and
the typing layer compose into larger texts ("not non-empty", "non-empty | ..."); the
longer sentence form stays in `expected` of the failure card.
"""
