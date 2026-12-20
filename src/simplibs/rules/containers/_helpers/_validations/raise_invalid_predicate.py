from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsRulesError


def raise_invalid_predicate(rule: Any) -> NoReturn:
    """Raise a ParamError when an object is neither a Rule nor a callable."""

    # 1. Build and raise the exception
    raise ParamError(
        error_name="RULES_INVALID_PREDICATE_TARGET_ERROR",
        label="rule / predicate",
        value=type(rule).__name__,
        problem=(
            f"Expected a Rule instance or a callable, got '{type(rule).__name__}'.",
            "The given object cannot be evaluated as a validation rule.",
        ),
        expected="a Rule instance or a function returning bool",
        how_to_fix=(
            "Pass a Rule instance or a plain function / lambda as the rule.",
            "Example: GreaterThan(0) or lambda x: x > 0",
        ),
        exception=(SimplibsRulesError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_predicate — Invalid Rule Object Guard

## Purpose
Raises a `ParamError` (a `TypeError`) when an object that should act as a
rule is neither a `Rule` instance nor a callable.

---

## 1. Execution Rationale

* **Last-Resort Safeguard:**
  Container constructors already check their rules up front, so
  `as_predicate` only reaches this for an object that slipped past them. The
  card names the offending type so the cause is visible immediately.
"""
