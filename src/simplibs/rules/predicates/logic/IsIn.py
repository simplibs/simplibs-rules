from contextlib import suppress
from typing import Any, Container
from simplibs.exception import ValidationError
# Outers
from ...base_class import Rule
from ..collections import is_container
from .._init_validators import raise_is_in_param_empty_error, raise_param_not_container_error
from .._helpers import format_container
from ...exceptions import SimplibsRulesError
from ..._helpers import safe_repr


class IsIn(Rule):
    """Value must be a member of the given collection.

    Rule:
        value in options

    Example:
        validate(value, IsIn(("draft", "published", "archived")))
        validate(value, IsIn([1, 2], strict=True))
    """

    __slots__ = ("options", "strict")

    # ----------------------------------------------------------------------
    # Constructor initialization
    # ----------------------------------------------------------------------
    def __init__(self, options: Container[Any], strict: bool = False) -> None:

        # 1. Handle invalid input type error
        if not is_container(options):
            raise_param_not_container_error("IsIn", "options", options)

        # 2. A rule with no options could never pass
        if not options:
            raise_is_in_param_empty_error(options)

        # 3. Store parameters
        self.options = options
        self.strict = strict

    # ----------------------------------------------------------------------
    # Rule definition
    # ----------------------------------------------------------------------
    def is_valid(self, value: Any) -> bool:

        # 1. Evaluate membership in the collection
        try:
            if not self.strict:
                return value in self.options

            # 2. Strict type check (exact type matching alongside value equality)
            target_type = type(value)
            return any(
                type(opt) is target_type and opt == value
                for opt in self.options
            )

        # 3. Fallback for incomparable input
        except TypeError:
            return False

        # 4. The container refuses the value (e.g. -1 in a bytearray): it is not in it
        except ValueError:
            return False

        # 5. A signaling Decimal NaN raises instead of answering
        except ArithmeticError:
            return False

    # ----------------------------------------------------------------------
    # Description definition
    # ----------------------------------------------------------------------
    def describe(self) -> str:

        # 1. Membership in the (deterministically formatted) collection
        return f"one of {self._format_options()}"

    def _format_options(self) -> str:

        # 1. Format the collection representation deterministically
        opts_repr = format_container(self.options)

        # 2. Abbreviate long collections to their type and size
        if len(opts_repr) > 60:
            opts_repr = f"{type(self.options).__name__}(size={len(self.options)})"
        return opts_repr

    # ----------------------------------------------------------------------
    # Exception definition
    # ----------------------------------------------------------------------
    def build_exception(
        self,
        value: Any,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:

        # 1. Format the collection representation deterministically
        opts_repr = self._format_options()

        # 2. Prepare data
        try:
            # Test whether the value can even be looked up in the collection
            # (a signaling NaN or a refused value raises here, yet the type is fine)
            with suppress(ArithmeticError, ValueError):
                _ = value in self.options

            # 2.1 When the value is lookup-able, but missing (or failing strict type comparison)
            problem = f"Value {safe_repr(value)} is not one of {opts_repr}."
            how_to_fix = f"Provide a value contained in {opts_repr}."
            exception_type = ValueError

        except TypeError:
            # 2.2 When the value is unhashable (e.g. a list in a set/dict)
            problem = (
                f"Value {safe_repr(value)} of type '{type(value).__name__}' cannot be looked up "
                f"in container '{type(self.options).__name__}'."
            )
            how_to_fix = "Provide a hashable value (e.g. tuple instead of list) or a compatible container."
            exception_type = TypeError

        # 3. Build the exception
        return ValidationError(
            error_name="RULES_IS_IN_ERROR",
            label=value_name,
            expected=f"one of {opts_repr}",
            value=value,
            problem=problem,
            context=context,
            how_to_fix=how_to_fix,
            exception=(SimplibsRulesError, exception_type),
        )


_DESIGN_NOTES = """
# IsIn — Collection Membership Rule

## Purpose
The `IsIn` rule checks whether a given input value is contained within a
specific set or sequence of allowed options.

---

## 1. Execution Rationale & Safeguards

* **Constructor Fail-Fast:**
  Restricts `options` to standard collection data structures (`list`,
  `tuple`, `set`, `frozenset`, `dict`), throwing `ParamError` for
  non-container types (like strings or single integers) to prevent logic
  errors. An empty collection is rejected too: such a rule would accept
  nothing, which is almost always a mistake made where the options were
  collected, and it should be reported there.
* **Strict Type Enforcement (`strict=True`):**
  When `strict=False` (default), standard Python membership semantics apply
  (`True == 1`). When `strict=True`, membership requires both value equality
  (`==`) and exact type identity (`type(opt) is type(value)`), preventing cross-type
  matches like `True` matching `1` in `Literal` type validation.
* **TypeError Safety (`is_valid`):**
  Uses a `try/except TypeError` block to cleanly handle cases where
  unhashable objects are searched inside sets/dicts or incomparable
  elements are checked.
* **Deterministic Set Representation:**
  Uses a helper `format_container` function during exception building to sort
  set elements before string formatting. This eliminates non-deterministic hash
  ordering when `set` or `frozenset` options are provided.
* **Representation Truncation:**
  If the container has a large string representation (> 60 characters),
  `build_exception()` abbreviates it to its container type and element
  size for clean output readability.

---

## 2. Exception Card Design

* **Error Classification:** Uses `RULES_IS_IN_ERROR` wrapping a `ValueError`.
* **Fix Guidance:** Displays expected member collection options clearly.

---

## 3. Description

`describe()` returns "one of (...)", the same phrase the failure card uses as
`expected`. The collection text comes from `_format_options()`, which
`build_exception` shares: deterministic ordering for sets, and abbreviation to
"type(size=N)" past 60 characters, so long option lists never make a composed
description unreadable.

---

## Signaling Decimal NaN

Comparing `Decimal("sNaN")` raises `decimal.InvalidOperation`. `is_valid`
answers `False`: a value that cannot be compared does not satisfy the rule.
"""
