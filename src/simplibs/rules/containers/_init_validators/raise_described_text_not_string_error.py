from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ...exceptions import SimplibsRulesError


def raise_described_text_not_string_error(value: Any) -> NoReturn:
    """Raise a ParamError (TypeError) when the description text of `Described` is not a string."""

    # 1. Build and raise the exception
    raise ParamError(
        error_name="RULES_PARAM_NOT_TYPE_ERROR",
        label="Described.text",
        expected="string",
        value=value,
        problem=f"Parameter 'text' must be a str, got '{type(value).__name__}'.",
        how_to_fix=(
            "Provide the description as a string.",
            "Example: Described(IsInteger(), 'whole number')",
        ),
        exception=(SimplibsRulesError, TypeError),
    )


_DESIGN_NOTES = """
# raise_described_text_not_string_error — Description Text Guard

## Purpose
Raises a `ParamError` (a `TypeError`) when `Described` is created with a
`text` that is not a `str`.

---

## 1. Execution Rationale

* **Fail-Fast Initialization:**
  `describe()` must return a string that other containers join into their own
  text; a wrong `text` would otherwise surface later, inside the description of
  an unrelated rule.
* **Specific to `Described`:**
  Takes only the offending value — `Described` is the one container with a
  text parameter, so the label and the example are fixed.
"""
