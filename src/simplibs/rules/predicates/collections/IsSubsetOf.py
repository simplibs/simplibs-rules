from collections.abc import Iterable, Iterator
from typing import Any, Collection
from simplibs.exception import ValidationError
# Outers
from ...base_class import Rule
from ..collections.IsContainer import is_container
from .._init_validators import raise_param_not_container_error, raise_param_unhashable_item_error
from .._helpers import format_container
from ...exceptions import SimplibsRulesError
from ..._helpers import safe_repr


class IsSubsetOf(Rule):
    """Value (as a set) must be a subset of the given reference collection.

    Rule:
        set(value) <= reference

    Example:
        validate(value, IsSubsetOf({"admin", "editor", "viewer"}))
    """

    __slots__ = ("reference",)

    # ----------------------------------------------------------------------
    # Constructor initialization
    # ----------------------------------------------------------------------
    def __init__(self, reference: Collection[Any]) -> None:

        # 1. Parameter validation (must be a valid container)
        if not is_container(reference):
            raise_param_not_container_error("IsSubsetOf", "reference", reference)

        # 2. Store a precomputed set for O(1) lookups
        try:
            self.reference = set(reference)
        except TypeError:
            raise_param_unhashable_item_error("IsSubsetOf", "reference", reference)

    # ----------------------------------------------------------------------
    # Rule definition
    # ----------------------------------------------------------------------
    def is_valid(self, value: Any) -> bool:

        # 1. Handling for when value is not iterable
        if not isinstance(value, Iterable):
            return False

        # 2. A one-shot iterator would be consumed by this check — reject it untouched
        if isinstance(value, Iterator):
            return False

        # 3. Evaluate whether the input is a subset of the reference collection
        try:
            return set(value) <= self.reference

        # 4. Fallback for unhashable items
        except TypeError:
            return False

    # ----------------------------------------------------------------------
    # Description definition
    # ----------------------------------------------------------------------
    def describe(self) -> str:

        # 1. Deterministic reference text
        reference = format_container(self.reference)

        # 2. Abbreviate long references so a composed description stays readable
        if len(reference) > 60:
            reference = f"set(size={len(self.reference)})"
        return f"subset of {reference}"

    # ----------------------------------------------------------------------
    # Exception definition
    # ----------------------------------------------------------------------
    def build_exception(
        self,
        value: Any,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:

        # Deterministic representation for stable logs and tests
        ref_str = format_container(self.reference)

        # 1. Prepare data
        # 1.1 When value is not iterable
        if not isinstance(value, Iterable):
            problem = f"Value {safe_repr(value)} of type '{type(value).__name__}' is not iterable."
            how_to_fix = "Provide an iterable container (e.g., list, tuple, set)."
            exception_type = TypeError

        # 1.2 When value is a one-shot iterator (validating it would have consumed it)
        elif isinstance(value, Iterator):
            problem = (
                f"Value of type '{type(value).__name__}' is a one-shot iterator: "
                "checking its items would consume it."
            )
            how_to_fix = "Pass a list, tuple or set (e.g. list(value)) instead of the iterator."
            exception_type = TypeError

        # 1.3 When value contains elements outside the reference (or unhashable elements)
        else:
            try:
                extra = set(value) - self.reference
                extra_str = format_container(extra)
                problem = f"Value contains element(s) not in reference: {extra_str}."
                how_to_fix = f"Remove element(s) not in {ref_str}: {extra_str}."
            except TypeError:
                problem = f"Value {safe_repr(value)} contains unhashable elements that cannot be compared as a set."
                how_to_fix = "Ensure all elements in the container are hashable (e.g., strings, numbers, tuples)."

            exception_type = ValueError

        # 2. Build the exception
        return ValidationError(
            error_name="RULES_IS_SUBSET_OF_ERROR",
            label=value_name,
            expected=f"subset of {ref_str}",
            value=value,
            problem=problem,
            context=context,
            how_to_fix=how_to_fix,
            exception=(SimplibsRulesError, exception_type),
        )


_DESIGN_NOTES = """
# IsSubsetOf — Subset Relationship Validation Rule

## Purpose
The `IsSubsetOf` rule validates that all elements of an input iterable are
contained within a reference collection (i.e., input is a subset of
reference).

---

## 1. Execution Rationale & Safeguards

* **Constructor Fail-Fast:**
  Raises a `ParamError` directly if `reference` is not a standard container
  type (list, tuple, set, frozenset).
* **Precomputed Set (O(1) Lookup):**
  Converts the reference collection into a `set` during initialization for
  optimal lookups.
* **Deterministic Set Representation:**
  Uses a helper `format_container` function during exception building to sort set
  elements before string formatting. This eliminates non-deterministic hash
  ordering in Python's native `set.__repr__`, guaranteeing stable exception
  messages for assertions, unit testing, and logging aggregation.
* **Explicit Interface Guard (`is_valid`):**
  Uses an explicit `isinstance(value, Iterable)` check to safely reject
  non-iterable objects, and rejects one-shot iterators (see section 4).
  Catches `TypeError` only for unhashable elements.
* **Dual Diagnostic Path (`build_exception`):**
  Uses internal `if/else` branching to assemble:
  * A `TypeError` when the input is not iterable.
  * A `TypeError` when the input is a one-shot iterator (the check would consume it).
  * A `ValueError` (`RULES_IS_SUBSET_OF_ERROR`) when the input contains
    disallowed items, explicitly displaying extraneous elements
    (`set(value) - self.reference`).

---

## 2. Exception Card Design

* **Type Failures:** Evaluated inputs without `__iter__` support format
  problem/fix strings as `TypeError`.
* **Subset Failures:** Evaluated iterables with extra items format
  problem/fix strings as `ValueError` (`RULES_IS_SUBSET_OF_ERROR`), showing the
  exact excess items in deterministic sorted order.

---

## 3. Description

`describe()` returns "subset of {'a', 'b'}", with the reference rendered by
`format_container` (deterministic ordering). References longer than 60
characters are abbreviated to "set(size=N)" in the description only, so a
large reference never makes a composed text unreadable; the failure card keeps
the full list in `expected`, where it is the useful detail.

---

## 4. One-Shot Iterators Are Rejected, Not Consumed

This rule has to walk the whole value, and walking a generator (or any other
iterator) consumes it: the caller would get an exhausted iterator back, and
when the check fails, the diagnostics would re-read the already consumed value
and report nothing useful (an empty list of items). An iterator therefore
never reaches the check — `is_valid` returns `False` for it, and
`build_exception` explains why (`TypeError`, same `error_name` as the other
failures of this rule). Re-iterable containers (list, tuple, set, dict, range,
...) are unaffected.

The iterable test is `isinstance(value, Iterable)` rather than
`hasattr(value, "__iter__")`: `hasattr` is also true for a class object such as
`list` itself, which `list(value)` then rejects with a `TypeError` raised out of
`is_valid`. Same reasoning as `IsReiterable` and `Iterable[T]`.
"""
