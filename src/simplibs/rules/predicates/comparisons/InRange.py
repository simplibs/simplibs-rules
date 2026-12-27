from contextlib import suppress
from typing import Any
from simplibs.exception import ValidationError
# Outers
from ...base_class import Rule
from .._helpers import is_nan_value
from .._init_validators import (
    raise_param_nan_error,
    raise_param_min_max_bounds_inverted_error,
    raise_param_min_max_incomparable_error
)
from ...exceptions import SimplibsRulesError
from ..._helpers import safe_repr


class InRange(Rule):
    """Value must fall within the specified numerical or ordinal range.

    Rule:
        min_val <= value <= max_val
        min_val < value < max_val    (exclusive boundaries)

    Example:
        validate(value, InRange(1, 10))
        validate(value, InRange(0.0, 1.0, include_min=True, include_max=False))
    """

    __slots__ = ("min_val", "max_val", "include_min", "include_max")

    # ----------------------------------------------------------------------
    # Constructor initialization
    # ----------------------------------------------------------------------
    def __init__(
        self,
        min_val: Any,
        max_val: Any,
        include_min: bool = True,
        include_max: bool = True,
    ) -> None:

        # 1. A NaN boundary would silently switch off its side of the range.
        #    Checked first, because ordering a Decimal NaN raises
        if is_nan_value(min_val):
            raise_param_nan_error("InRange", "min_val", min_val)
        if is_nan_value(max_val):
            raise_param_nan_error("InRange", "max_val", max_val)

        # 2. Handle inverted-order and incomparable-boundary errors
        try:
            if min_val > max_val:
                raise_param_min_max_bounds_inverted_error("InRange", min_val, max_val)
        except TypeError:
            raise_param_min_max_incomparable_error("InRange", min_val, max_val)

        # 3. Store parameters
        self.min_val = min_val
        self.max_val = max_val
        self.include_min = include_min
        self.include_max = include_max

    # ----------------------------------------------------------------------
    # Rule definition
    # ----------------------------------------------------------------------
    def is_valid(self, value: Any) -> bool:

        # 1. Evaluate the comparison relation
        try:

            # 1.0 NaN is in no range: every comparison with it is False, so the
            #     "is it outside?" tests below would never reject it
            if value != value:
                return False

            # 1.1 Check the lower boundary
            # 1.1.1 Check including the lower value
            if self.include_min:
                if value < self.min_val:
                    return False

            # 1.1.2 Check excluding the lower value
            else:
                if value <= self.min_val:
                    return False

            # 1.2 Check the upper boundary
            # 1.2.1 Check including the upper value
            if self.include_max:
                if value > self.max_val:
                    return False

            # 1.2.2 Check excluding the upper value
            else:
                if value >= self.max_val:
                    return False

            # 1.3 Report successful validation
            return True

        # 2. Fallback for incomparable input
        except (TypeError, ArithmeticError):
            return False

    # ----------------------------------------------------------------------
    # Description definition
    # ----------------------------------------------------------------------
    def describe(self) -> str:

        # 1. Interval in standard bracket notation
        return f"in {self._format_range()}"

    def _format_range(self) -> str:

        # 1. Brackets follow the inclusivity of each boundary
        left_bracket = "[" if self.include_min else "("
        right_bracket = "]" if self.include_max else ")"

        # 2. Interval notation: [1, 10], [0.0, 1.0)
        return f"{left_bracket}{safe_repr(self.min_val)}, {safe_repr(self.max_val)}{right_bracket}"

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
            # Test comparability of types against both the lower and upper boundary
            # (a Decimal NaN raises here, yet its type is fine: it is a wrong value)
            with suppress(ArithmeticError):
                _ = self.min_val <= value <= self.max_val

            # 1.1 When the types are comparable, but the value lies outside the range
            expected_range = self._format_range()

            problem = f"Value {safe_repr(value)} falls outside the expected range {expected_range}."
            how_to_fix = f"Provide a value within the range {expected_range}."
            exception_type = ValueError

        except TypeError:
            # 1.2 When the value's type cannot be compared with the range boundaries
            problem = (
                f"Cannot compare '{type(value).__name__}' ({safe_repr(value)}) with range bounds "
                f"'{type(self.min_val).__name__}' ({safe_repr(self.min_val)}) and '{type(self.max_val).__name__}' ({safe_repr(self.max_val)})."
            )
            how_to_fix = f"Provide a value of a type comparable with '{type(self.min_val).__name__}'."
            exception_type = TypeError

        # 2. Build the exception
        return ValidationError(
            error_name="RULES_IN_RANGE_ERROR",
            label=value_name,
            expected=f"value in range {safe_repr(self.min_val)} to {safe_repr(self.max_val)}",
            value=value,
            problem=problem,
            context=context,
            how_to_fix=how_to_fix,
            exception=(SimplibsRulesError, exception_type),
        )


_DESIGN_NOTES = """
# InRange — Range Bounds Comparison Validation Rule

## Purpose
The `InRange` rule validates that an input value falls within specified
lower (`min_val`) and upper (`max_val`) bounds, supporting configurable
inclusivity via `include_min` and `include_max`.

---

## 1. Execution Rationale & Boundary Validation

* **Constructor Fail-Fast:**
  Directly checks that `min_val <= max_val` during instantiation, raising a
  `ParamError` if boundaries are inverted or mutually incompatible.
* **Safe Evaluation (`is_valid`):**
  Uses targeted `try/except TypeError` around boundary comparisons to
  safely return `False` when comparing incompatible types.
* **Dual Diagnostic Path (`build_exception`):**
  Directly tests boundary comparisons to differentiate:
  * A `TypeError` when the input type cannot be compared with the boundary
    types.
  * A `ValueError` (`RULES_IN_RANGE_ERROR`) when the value is comparable but
    falls outside the inclusive/exclusive mathematical bounds.

* **NaN Is Rejected:**
  `value != value` is true only for NaN (`float`, `Decimal`, and the like).
  Without this check NaN would pass, because both boundary tests are written
  as "is the value outside?" and every comparison with NaN is `False`.

---

## 2. Exception Card Design

* **Type Failures:** Incompatible type comparisons format problem/fix
  strings as `TypeError`.
* **Value Failures:** Out-of-bounds inputs format problem/fix strings as
  `ValueError` (`RULES_IN_RANGE_ERROR`), clearly indicating boundary mathematical
  notation e.g., `[min, max]`.

---

## 3. Description

`describe()` returns "in [1, 10]" (or "in [0.0, 1.0)"), using interval
notation that honors `include_min` / `include_max`. `_format_range()` is
shared with `build_exception`, so the bracketed range in the failure card and
the summary used by containers can never drift apart.

---

## 4. NaN Parameters

A NaN `min_val` or `max_val` is rejected when the rule is built (`RULES_NAN_BOUND_ERROR`).
`inf` and `-inf` stay valid.

---

## Decimal NaN

Ordering a `Decimal("NaN")` raises `decimal.InvalidOperation` (an
`ArithmeticError`) instead of answering `False` as a `float` NaN does.
`is_valid` treats it as not satisfying the rule, and `build_exception` reports
it as a `ValueError`: the type is comparable, the value is not acceptable.
"""
