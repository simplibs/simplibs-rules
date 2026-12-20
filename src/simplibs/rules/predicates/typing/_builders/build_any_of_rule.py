from typing import Any, get_args
# Outers
from ....base_class import Rule
from ....containers import AnyOf


def build_any_of_rule(annotation: Any) -> Rule:
    """ANY_OF process: value must satisfy at least one of the given member rules.

    Covers `Union[A, B, ...]`, `A | B` (types.UnionType), and therefore
    `Optional[T]` for free (`Optional[T]` is exactly `Union[T, None]` —
    no dedicated handling is needed; `NoneType` is a plain class, so it
    resolves through IsInstance(NoneType) like any other Union member).

    Args:
        annotation: The full Union annotation (e.g. `int | str | None`).

    Returns:
        An AnyOf combining one recursively-built Rule per union member.
    """

    # Local import of build_typing_rule — circle: build_typing_rule -> build_any_of_rule -> build_typing_rule
    from ..build_typing_rule import build_typing_rule

    # 1. Build one rule per member and combine
    members = get_args(annotation)
    return AnyOf(*(build_typing_rule(member) for member in members))


_DESIGN_NOTES = """
# build_any_of_rule — ANY_OF Process

## Purpose
The "value must match at least one alternative" process, covering both
spellings Python offers for the same concept: `typing.Union[A, B]` and
the `A | B` syntax (`types.UnionType`), which the origin table maps to
this same function under two different keys.

---

## 1. `Optional[T]` Needs No Special Case

`Optional[T]` is not a distinct typing construct — `get_origin` resolves
it identically to `Union[T, None]`, so `get_args` returns `(T, NoneType)`.
`NoneType` is an ordinary class (`type(None)`), so `build_typing_rule(NoneType)`
falls through to the plain `IsInstance(NoneType)` path in the dispatcher
just like any other member — `isinstance(None, NoneType)` is `True`, so
this correctly accepts `None`. No branch anywhere needs to know
`Optional` exists as a name.

---

## 2. `AnyOf` Already Flattens Nested Instances

If a Union itself contains a nested Union as a member (rare in practice,
since Python's typing machinery generally flattens `Union[Union[A, B], C]`
to `Union[A, B, C]` before this code ever sees it), `AnyOf`'s own
constructor already flattens same-type nested instances — see `AllOf`'s
design notes for the identical mechanism on the `&`/`AllOf` side. Nothing
extra is needed here to handle that case correctly.

---

## 3. Member Order Is Preserved, Not Sorted

`get_args()` returns union members in the order they were written in the
annotation, and `AnyOf(*members)` preserves that order. This matters for
diagnostics: `AnyOf.describe()` and `AnyOf.build_exception` list the
members in that order, so `int | str` and `str | int` read differently
even though both accept the same values. This is a cosmetic ordering
difference, not a correctness issue.

---

## 4. Description Is Composed, Not Attached

`build_typing_rule` does not wrap a Union in `Described`: `AnyOf` already
describes itself from its members ("int | None"), and every member that is a
generic is itself described by its own annotation ("list[int] | set[int] | str").

---

## 5. Local Import

`build_typing_rule` is imported inside the function. The circle is
`build_typing_rule` -> `build_any_of_rule` -> `build_typing_rule`: every nested
annotation is built by the dispatcher again, and the dispatcher imports every
builder (through the origin table) when the module loads. A top-level import
here would be a genuine circular import; inside the function body it resolves
the first time the builder actually runs.
"""