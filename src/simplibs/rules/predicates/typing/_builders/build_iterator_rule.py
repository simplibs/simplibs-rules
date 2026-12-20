from typing import Any, get_origin
# Outers
from ....base_class import Rule
from ....predicates.introspection import IsInstance


def build_iterator_rule(annotation: Any) -> Rule:
    """ITERATOR process: only the kind of iterator is checked, never its items.

    Covers `Iterator[T]`, `Generator[Y, S, R]`, `AsyncIterator[T]` and
    `AsyncGenerator[Y, S]`. Their items can only be seen by consuming the
    value (and an async one cannot even be walked synchronously), so the type
    arguments are deliberately not enforced.

    Args:
        annotation: The full generic annotation (e.g. `Generator[int, None, None]`).

    Returns:
        `IsInstance(origin)` — the same rule as for the bare ABC.
    """

    # 1. Only the kind of iterator is checked, never its items
    return IsInstance(get_origin(annotation))


_DESIGN_NOTES = """
# build_iterator_rule — ITERATOR Process

## Purpose
Lets `Iterator[T]`, `Generator[...]`, `AsyncIterator[T]` and
`AsyncGenerator[...]` be used as annotations — most often as the return
annotation of a generator function — without pretending to check what cannot
be checked.

---

## 1. Why the Type Arguments Are Not Enforced

A generator or iterator has no items to look at until it is advanced, and
advancing it changes it (or runs the function behind it). Unlike
`Iterable[T]`, which can be guarded by `IsReiterable`, there is no safe way
to verify the items of a one-shot value. The honest check is "this is an
iterator / generator", the same as the bare ABC; the arguments stay
documentation for the type checker.

---

## 2. Why Not Reject Them As Unsupported

Without this builder a function annotated `-> Iterator[int]` could not be used
with a return check at all, although the annotation is perfectly ordinary.
Checking the kind of iterator is useful and costs nothing.
"""
