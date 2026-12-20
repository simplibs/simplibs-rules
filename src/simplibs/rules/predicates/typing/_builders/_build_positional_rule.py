from operator import itemgetter
from typing import Any
# Outers
from ....base_class import Rule
from ....containers import AllOf, Compose
from ....predicates.introspection import HasLength, IsInstance


def _build_positional_rule(args: tuple[Any, ...]) -> Rule:
    """Build a positional rule for fixed-length heterogeneous tuples.

    Combines an IsInstance(tuple) check, an exact length check, and one
    independent validation rule per tuple index.

    Args:
        args: The item annotations of the tuple (e.g. `(str, int, bool)`).

    Returns:
        An AllOf rule: tuple type, exact length, then every position.
    """

    # Local import of build_typing_rule — circle: build_typing_rule ->
    # build_tuple_rule -> _build_positional_rule -> build_typing_rule
    from ..build_typing_rule import build_typing_rule

    # 1. Base type and exact arity checks
    parts: list[Rule] = [
        IsInstance(tuple),
        HasLength(length=len(args)),
    ]

    # 2. One independent rule per position: take the item at `index`, then
    #    apply the position's own rule to it
    for index, item_annotation in enumerate(args):
        parts.append(Compose(itemgetter(index), build_typing_rule(item_annotation)))

    # 3. Collapse into AllOf rule
    return AllOf(*parts)


_DESIGN_NOTES = """
# _build_positional_rule — Fixed-Length Tuple Positions

## Purpose
Builds the rule for `tuple[A, B, C]`: it is a tuple, it has exactly three
items, and each item satisfies its own annotation.

---

## 1. Per-Position Rules via Compose

Each position check ("the item at `index` satisfies `rule`") is
`Compose(itemgetter(index), rule)`: the transformer extracts the item, the
validator is the position's own rule. A dedicated `Rule` subclass is not
needed, and the failure card is exactly what the position's rule would report
for that item — with the item as the reported value. An earlier revision used
a bare closure, which `build_child_exception` could only describe as
"callable 'check'", hiding which position failed and why.

---

## 2. Explicit Arity Validation (`HasLength`)

Position checks assume the tuple has sufficient elements. Including
`HasLength(length=len(args))` before them guarantees that arity mismatches
fail with a validation error rather than an unhandled `IndexError`; if
`itemgetter` ever did meet a short tuple, `Compose` treats the `IndexError`
as a failed transformation.

---

## 3. Local Import

`build_typing_rule` is imported inside the function. The circle is
`build_typing_rule` -> `build_tuple_rule` -> `_build_positional_rule` ->
`build_typing_rule`: every position annotation is built by the dispatcher
again, so the dependency is inherent and cannot be cut by moving code. The
import runs once per built tuple rule, never per validation.
"""
