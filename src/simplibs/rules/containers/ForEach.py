from typing import Any, Callable
from simplibs.exception import ValidationError
# Outers
from ..base_class import Rule
from ..predicates.introspection import IsIterable
from ..exceptions import SimplibsRulesError
# Inners
from ._helpers import as_predicate, build_child_exception, describe_rule
from .AllOf import AllOf
from .AnyOf import AnyOf
from .Compose import Compose
from ._init_validators import raise_rule_param_not_callable


class ForEach(Rule):
    """Every item in an iterable value must satisfy the given rule.

    Rule:
        all(rule(item) for item in value)

    Example:
        validate(values, ForEach(IsInteger()))
    """

    __slots__ = ("rule",)

    # ----------------------------------------------------------------------
    # Constructor initialization
    # ----------------------------------------------------------------------
    def __init__(self, rule: Rule | Callable[[Any], bool]) -> None:

        # 1. Parameter validation
        if not callable(rule):
            raise_rule_param_not_callable("ForEach", rule)

        # 2. Parameter assignment
        self.rule = rule

    # ----------------------------------------------------------------------
    # Rule definition
    # ----------------------------------------------------------------------
    def is_valid(self, value: Any) -> bool:

        # 1. Obtain an iterator from the value
        try:
            items = iter(value)
        except TypeError:
            return False

        # 2. Evaluate the rule for every item
        predicate = as_predicate(self.rule)
        return all(predicate(item) for item in items)

    # ----------------------------------------------------------------------
    # Description definition
    # ----------------------------------------------------------------------
    def describe(self) -> str:

        # 1. Compound operands need parentheses: each (a | b)
        return f"each {describe_rule(self.rule, parenthesize=(AllOf, AnyOf, Compose))}"

    # ----------------------------------------------------------------------
    # Exception definition
    # ----------------------------------------------------------------------
    def build_exception(
        self,
        value: Any,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:

        # 1. Check whether the value is iterable
        try:
            iterator = iter(value)
        except TypeError:
            return IsIterable().build_exception(value, value_name, context)

        # 2. A one-shot iterator was already consumed by is_valid — the failing
        #    item cannot be found any more, so say that instead of "unreachable"
        if iterator is value:
            return ValidationError(
                error_name="RULES_FOR_EACH_CONSUMED_ITERATOR_ERROR",
                label=value_name,
                expected="re-iterable collection with all items passing the rule",
                value=value,
                problem=(
                    f"Value of type '{type(value).__name__}' is a one-shot iterator that "
                    "validation has already consumed, so the failing item can no longer be located."
                ),
                context=context,
                how_to_fix=(
                    "Pass a list, tuple or set instead of an iterator.",
                    "Put IsReiterable() in front: IsReiterable() & ForEach(rule).",
                ),
                exception=(SimplibsRulesError, TypeError),
            )

        # 3. Find the first item that fails the rule and build a child exception
        predicate = as_predicate(self.rule)
        for index, item in enumerate(list(iterator)):
            if not predicate(item):
                item_name = (
                    f"{value_name}[{index}]" if value_name else f"[{index}]"
                )
                return build_child_exception(self.rule, item, item_name, context)

        # 4. Fallback (build exception if all items unexpectedly passed)
        return ValidationError(
            error_name="RULES_FOR_EACH_UNREACHABLE_ERROR",
            label=value_name,
            expected="iterable with all items passing the rule",
            value=value,
            problem="All items unexpectedly passed during error construction.",
            context=context,
            how_to_fix=("Check collection items state.",),
            exception=(SimplibsRulesError, RuntimeError),
        )


_DESIGN_NOTES = """
# ForEach — Collection Element Validation Container Rule

## Purpose
The `ForEach` rule applies a target validation rule or callable predicate to
every individual element within an input iterable container.

---

## 1. Execution Rationale & Delegated Non-Iterable Handling

* **Constructor Safety Guard:**
  Ensures the inner `rule` is either an instance of `Rule` or a callable
  object.
* **Iterator Inspection:**
  Attempts `iter(value)` during `is_valid`. Safely catches `TypeError` for
  non-iterable inputs and returns `False`.
* **Non-iterable Exception Delegation:**
  If `value` is non-iterable when `build_exception` is called, delegates
  exception creation to `IsIterable().build_exception(value, value_name,
  context)` (`TypeError`).
* **Index Path Propagation:**
  Constructs child item labels using indexed syntax (e.g., `user_ids[3]`),
  passing precise item location down to the child exception builder.

---

## 2. Exception Card Design

* **Transparent Sub-rule Delegation:**
  Directly vends the exact exception card generated by the failing sub-rule
  for the failing element.

---

## 3. Description

* **Prefix Form:**
  `describe()` returns "each <rule>" ("each int").
* **Precedence:**
  A compound operand (`AllOf`, `AnyOf`, `Compose`) is wrapped in parentheses
  so the quantifier clearly applies to the whole of it ("each (a | b)").
* **Failure Cards Unchanged:**
  `build_exception` still points at the exact failing item; only the summary
  text used by other containers comes from `describe()`.
  
---

## 4. One-Shot Iterators Are Consumed

`ForEach` walks the value with `iter(value)`, so a generator or any other iterator is
exhausted by validation. This is inherent to checking items. Callers that must keep such
a value intact put `IsReiterable` in front (`IsReiterable() & ForEach(rule)`);
`Iterable[T]` does this automatically in the typing layer.

`build_exception` cannot find the failing item of an iterator that `is_valid` already
consumed (`iter(value) is value`). It used to find nothing and report the misleading
`RULES_FOR_EACH_UNREACHABLE_ERROR` (a `RuntimeError`, as if the library were broken); it now
returns `RULES_FOR_EACH_CONSUMED_ITERATOR_ERROR` (`TypeError`), which says what happened and
how to avoid it.

---

## 5. Mappings

Over a mapping `ForEach` walks its keys, by the iteration contract of Python, and
labels a failing item by its position (`opts[1]`), not by its key. To check the keys
or the values of a mapping, and to have a failing entry named by its key, use
`ForEachKey` (`opts[key 'zz']`) and `ForEachValue` (`opts['b']`).
"""
