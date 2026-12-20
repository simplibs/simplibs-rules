from collections.abc import Iterable
from typing import Any, get_args, get_origin
# Outers
from ....base_class import Rule
from ....containers import AllOf, ForEach
from ....predicates.introspection import IsInstance, IsReiterable
from .._validations import raise_unsupported_annotation_error


def build_elements_rule(
    annotation: Any,
    *,
    container_type: type | None = None,
) -> Rule:
    """ELEMENTS process: container type check + one rule applied to every item.

    Covers any generic where "is this the right container, and does every
    item satisfy one shared item rule" fully describes the annotation:
    list[T], set[T], frozenset[T], Iterable[T], Sequence[T], Collection[T],
    and homogeneous tuple[T, ...] (via the explicit container_type override
    — see section 2 of the design notes below).

    Args:
        annotation: The full generic annotation (e.g. `list[int]`).
        container_type: Overrides the container type used for the
            IsInstance check. Needed for `tuple[T, ...]`, where the real
            runtime container is `tuple` but the annotation's own origin
            handling in the dispatcher already branched on `args` before
            reaching here — see IsTyping's design notes.

    Returns:
        A single Rule — IsInstance(container) alone if the annotation has
        no type arguments (e.g. bare `list`), otherwise an AllOf adding
        ForEach(item_rule). For `Iterable[T]` an IsReiterable check sits
        between the two, so a one-shot iterator is rejected before ForEach
        could consume it (see section 5 of the design notes).
    """

    # Local import of build_typing_rule — circle: build_typing_rule -> build_elements_rule -> build_typing_rule
    from ..build_typing_rule import build_typing_rule

    # 1. Determine the concrete container type for the IsInstance check
    origin = container_type or get_origin(annotation)

    # 2. Base container check
    parts: list[Rule] = [IsInstance(origin)]

    # 3. Per-item rule, if the annotation specifies an item type
    args = get_args(annotation)
    if args:

        # 3.1 Exactly one item annotation — `list[int, str]` is not valid
        #     (`tuple[T, ...]` arrives with container_type and was checked by its builder)
        if container_type is None and len(args) != 1:
            raise_unsupported_annotation_error(annotation)

        # 3.2 Iterable[T] also accepts one-shot iterators, which ForEach would
        #     consume — reject them first, while they are still untouched
        if origin is Iterable:
            parts.append(IsReiterable())

        # 3.3 Every item must satisfy the item rule
        item_rule = build_typing_rule(args[0])
        parts.append(ForEach(item_rule))

    # 4. Collapse to a single Rule
    return (
        AllOf(*parts)
        if len(parts) > 1
        else parts[0]
    )


_DESIGN_NOTES = """
# build_elements_rule — ELEMENTS Process

## Purpose
The "container + rule per item" process — the single largest group of
typing constructs this library needs to support, precisely because
`list[T]`, `set[T]`, `Iterable[T]`, `Sequence[T]`, and `Collection[T]` all
reduce to the exact same two checks: is this the right kind of container,
and does every item satisfy one shared item rule.

---

## 1. One Function for Every ELEMENTS-Shaped Origin

No branching on which specific origin triggered this call — `IsInstance`
already handles `list`, `set`, `frozenset`, or any ABC (`Iterable`,
`Sequence`, `Collection`) identically via `isinstance(value, origin)`.
The origin table maps every one of these keys to this same function; the
"which ABC" distinction only matters for building the correct
`IsInstance` argument, which the dispatcher already provides via
`get_origin(annotation)`. The single exception is `Iterable[T]`, see
section 5.

---

## 2. `container_type` Override — Why It Exists

Homogeneous `tuple[int, ...]` also fits the ELEMENTS shape exactly (a
tuple of unbounded length, every element the same type) — but the
dispatcher inspects `get_args()` on `tuple` *before* reaching the origin
table (see IsTyping's design notes on why tuple can't be a table entry),
and by that point it already knows the concrete container is `tuple`. The
`container_type` parameter lets the dispatcher pass that down explicitly,
rather than this function re-deriving it from `get_origin(annotation)` —
which would still correctly return `tuple` here, but re-deriving
something the caller already computed is unnecessary indirection.

---

## 3. Bare Generic (No Type Argument) Falls Back to a Pure Container Check

`get_args(list)` (no subscript) returns `()`. In that case, step 4 is
skipped entirely and `build_elements_rule` returns just
`IsInstance(list)` — equivalent to writing `list[Any]`, which is exactly
the right behavior: no item type was specified, so nothing about item
content should be constrained. This also holds for bare `Iterable`: no
item is ever inspected, so a one-shot iterator passes through untouched.

---

## 4. Local Import

`build_typing_rule` is imported inside the function. The circle is
`build_typing_rule` -> `build_elements_rule` -> `build_typing_rule`: the
dispatcher imports every builder (through the origin table) when the module
loads, so a top-level import of `build_typing_rule` here would be a genuine
circular import. Importing it inside the function body breaks the cycle while
still resolving correctly the first time this function actually runs.

---

## 5. `Iterable[T]` Rejects One-Shot Iterators

`ForEach` has to walk the value to check its items, and walking a generator
(or any other iterator) consumes it. Without a guard, `Iterable[int]` would
check a generator, exhaust it, and hand the function an empty one — no
error, just silently missing data. When a check fails, the diagnostics
would re-evaluate the rules against the already-consumed value and report
an internal "unreachable" error instead of the real failing item.

So for `Iterable[T]` (and only there) an `IsReiterable` check is placed
between `IsInstance` and `ForEach`. `AllOf` stops at the first failing part,
both when validating and when building the exception, so a one-shot
iterator is rejected by `IsReiterable` while still untouched, with a clear
card, and `ForEach` never runs on it.

* **Why Only `Iterable`:** `list`, `set`, `frozenset`, `Sequence`,
  `Collection` and `tuple` can never be iterators, so a guard there would
  be dead weight; `IsInstance` already rejects an iterator for them.
* **Why Not Bare `Iterable`:** it checks no items, so nothing is consumed;
  it stays the way to accept a generator.
* **Escape Hatches for the User:** pass a list/tuple/set, or annotate plain
  `Iterable` and let the function consume the iterator itself.

---

## 6. Exactly One Item Annotation

`typing` does not check the number of arguments at runtime, so
`list[int, str]` is a legal object. Taking `args[0]` and ignoring the rest
would silently validate something other than what was written; it is now an
unsupported annotation (`ParamError`). The homogeneous `tuple[T, ...]` has
two arguments by design and is exempt — its builder has already checked the
shape and passes `container_type`.
"""