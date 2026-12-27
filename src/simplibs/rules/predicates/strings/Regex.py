import re
from typing import Any
from simplibs.exception import ValidationError
# Outers
from ...base_class import Rule
from .._init_validators import (
    raise_param_not_string_error,
    raise_regex_param_invalid_pattern_error
)
from ...exceptions import SimplibsRulesError
from ..._helpers import safe_repr


class Regex(Rule):
    """String value must match the given regular expression pattern.

    Rule:
        re.compile(pattern).search(value) is not None
        re.compile(pattern).fullmatch(value) is not None    (full_match=True)

    Example:
        validate(value, Regex(r"^[a-z]+$"))
        validate(value, Regex(r"[a-z]+", full_match=True))
    """

    __slots__ = ("pattern", "compiled", "full_match")

    # ----------------------------------------------------------------------
    # Constructor initialization
    # ----------------------------------------------------------------------
    def __init__(self, pattern: str, full_match: bool = False) -> None:

        # 1. Handle invalid input type error
        if not isinstance(pattern, str):
            raise_param_not_string_error("Regex", "pattern", pattern)

        # 2. Precompile the regex pattern
        try:
            self.compiled = re.compile(pattern)
        except re.error as err:
            raise_regex_param_invalid_pattern_error(pattern, err)

        # 3. Store the parameters
        self.pattern = pattern
        self.full_match = full_match

    # ----------------------------------------------------------------------
    # Rule definition
    # ----------------------------------------------------------------------
    def is_valid(self, value: Any) -> bool:

        # 1. Evaluate the type and apply the pattern
        match = self.compiled.fullmatch if self.full_match else self.compiled.search
        return (

            # 1.1 Check that the value is of type str
            isinstance(value, str)

            # 1.2 Check that the value matches the regular expression
            and match(value) is not None
        )

    # ----------------------------------------------------------------------
    # Description definition
    # ----------------------------------------------------------------------
    def describe(self) -> str:

        # 1. Phrase built from the rule's parameter
        verb = "fully matching" if self.full_match else "matching"
        return f"string {verb} /{self.pattern}/"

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
        verb = "fully match" if self.full_match else "match"

        # 1.1 When value is not a string
        if not isinstance(value, str):
            problem = f"Value {safe_repr(value)} of type '{type(value).__name__}' is not a string."
            how_to_fix = f"Provide a string matching pattern /{self.pattern}/."
            exception_type = TypeError

        # 1.2 When the string does not match the regular expression
        else:
            problem = f"Value {safe_repr(value)} does not {verb} pattern /{self.pattern}/."
            how_to_fix = (
                f"Ensure the whole string matches regex pattern /{self.pattern}/."
                if self.full_match else
                f"Ensure the string format matches regex pattern /{self.pattern}/."
            )
            exception_type = ValueError

        # 2. Build the exception
        return ValidationError(
            error_name="RULES_REGEX_ERROR",
            label=value_name,
            expected=f"string {verb}ing pattern /{self.pattern}/",
            value=value,
            problem=problem,
            context=context,
            how_to_fix=how_to_fix,
            exception=(SimplibsRulesError, exception_type),
        )


_DESIGN_NOTES = """
# Regex — Regular Expression Pattern Match Rule

## Purpose
The `Regex` rule validates that an input value is a string and satisfies a
given regular expression pattern.

---

## 1. Execution Rationale & Safeguards

* **Constructor Fail-Fast:**
  Directly checks that `pattern` is a `str` and uses `re.compile(pattern)`
  to precompile the regex during initialization for optimal performance.
  Raises `ParamError` for type errors or invalid regex syntax (`re.error`).
* **Runtime Type Safety (`is_valid`):**
  Evaluates `isinstance(value, str)` prior to calling
  `self.compiled.search(value)` to avoid type runtime errors.
* **Dual Diagnostic Path (`build_exception`):**
  Uses internal `if/else` branching to assemble:
  * A `TypeError` when the evaluated input is not a string.
  * A `ValueError` (`RULES_REGEX_ERROR`) when the string does not match the
    compiled regex pattern.

* **Search vs. Full Match (`full_match`):**
  The default searches anywhere in the string, and `$` also matches just
  before a trailing newline, so `^[a-z]+$` accepts `"abc\\n"`. With
  `full_match=True` the whole string must match (`re.fullmatch`), no anchors
  needed. The default stays `search`, so existing rules keep their meaning.

---

## 2. Exception Card Design

* **Type Failures:** Non-string inputs format problem/fix strings as
  `TypeError`.
* **Value Failures:** Non-matching strings format problem/fix strings as
  `ValueError` (`RULES_REGEX_ERROR`), enclosing pattern in forward slashes e.g.
  `/pattern/`.

---

## 3. Description

`describe()` returns "string matching /^[a-z]+$/" (with `full_match=True`
"string fully matching /.../") — the same phrase the failure card uses as `expected`. A short fragment that containers and
the typing layer compose into larger texts ("not ...", "... | ..."); the failure
card keeps its own `expected` sentence.
"""
