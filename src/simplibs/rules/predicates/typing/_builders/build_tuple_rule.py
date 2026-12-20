from typing import Any, Tuple, get_args
# Outers
from ....base_class import Rule
from ....containers import AllOf
from ....predicates.introspection import HasLength, IsInstance
# Inners
from ._build_positional_rule import _build_positional_rule
from .build_elements_rule import build_elements_rule


def build_tuple_rule(annotation: Any) -> Rule:
    """TUPLE process: handle both homogeneous and positional tuple annotations.

    Inspects `get_args(annotation)` to route between:
    1. Homogeneous / unbounded tuples (`tuple`, `tuple[T, ...]`) -> elements rule
    2. The empty tuple (`tuple[()]`) -> exactly zero items
    3. Fixed-length heterogeneous tuples (`tuple[A, B, C]`) -> positional rule

    Args:
        annotation: A tuple typing construct (e.g., `tuple`, `tuple[int, ...]`,
            `tuple[()]`, or `tuple[str, int, bool]`).

    Returns:
        A composed Rule validating the specific tuple structure.
    """

    # 1. Getting arguments
    args = get_args(annotation)

    # 2. Unsubscripted `tuple` / `typing.Tuple` — any tuple at all
    if annotation is tuple or annotation is Tuple:
        return build_elements_rule(annotation, container_type=tuple)

    # 3. Empty tuple `tuple[()]` — its args are empty too, but it means "no items"
    if not args:
        return AllOf(IsInstance(tuple), HasLength(length=0))

    # 4. Homogeneous `tuple[T, ...]` — the (T, Ellipsis) shape
    if len(args) == 2 and args[1] is Ellipsis:
        return build_elements_rule(annotation, container_type=tuple)

    # 5. Fixed-length heterogeneous `tuple[A, B, C]`
    return _build_positional_rule(args)


_DESIGN_NOTES = """
# build_tuple_rule — Homogeneous & Positional Tuple Processing

## Purpose
Handles all `tuple` origin validations. Because Python tuples can represent
both unbounded homogeneous containers (`tuple[int, ...]`) and fixed-length
heterogeneous structures (`tuple[str, int]`), this builder inspects `get_args()`
to delegate between the shared `build_elements_rule` and `_build_positional_rule`.

---

## 1. Homogeneous vs. Positional Routing

- Unsubscripted `tuple` / `typing.Tuple` is equivalent to `tuple[Any, ...]`.
- `tuple[T, ...]` uses Ellipsis as the second argument.
Both shapes delegate to `build_elements_rule(annotation, container_type=tuple)`.
- `tuple[()]` is the empty tuple. `get_args` returns `()` for it just as for a
  bare `typing.Tuple`, so empty `args` alone cannot tell them apart. The bare
  form is recognized by identity (`annotation is tuple` / `typing.Tuple`; a
  bare builtin `tuple` has no origin and normally never gets here), and what
  remains with empty `args` is `tuple[()]`: `IsInstance(tuple)` and
  `HasLength(length=0)`. Before, it was read as a bare tuple and accepted any
  tuple.
All other subscripted tuple shapes represent fixed-length structures and
are processed positionally by `_build_positional_rule`, which keeps the
explanation of the per-position rules in its own notes.
"""
