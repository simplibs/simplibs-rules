import types
from typing import Annotated, Any, Literal, Tuple, Union, get_args, get_origin
# Inners
from ._describe_metadata import _describe_metadata
from ._format_plain import _format_plain
from .is_validating_metadata import is_validating_metadata
from ...._helpers import safe_repr


def format_annotation(annotation: Any) -> str:
    """Return a compact, readable spelling of a typing annotation.

    Used to describe a composed rule tree by the annotation it was built
    from ("list[int]") instead of by its internal structure
    ("list & each int").

    Args:
        annotation: Any annotation or annotation fragment build_typing_rule
            accepts — a plain class, a Rule instance, a NewType, or a typing
            construct.

    Returns:
        A short text such as "int", "list[int]", "int | None",
        "Literal['a', 'b']" or "dict[str, int]". Anything unrecognized
        falls back to repr(), so supported annotations never raise.
    """

    # 1. Constants and special forms
    if annotation is Any:
        return "Any"
    if annotation is None or annotation is type(None):
        return "None"
    if annotation is Ellipsis:
        return "..."

    # 2. Callable's argument list — Callable[[int, str], bool]
    if isinstance(annotation, list):
        return "[" + ", ".join(format_annotation(item) for item in annotation) + "]"

    # 3. Constructs without an origin — classes, Rule instances, NewType, ...
    origin = get_origin(annotation)
    if origin is None:
        return _format_plain(annotation)

    # 4. Union — Union[A, B], Optional[A], A | B
    if origin in (Union, types.UnionType):
        return " | ".join(format_annotation(member) for member in get_args(annotation))

    # 5. Literal — values, not nested annotations
    if origin is Literal:
        return "Literal[" + ", ".join(safe_repr(value) for value in get_args(annotation)) + "]"

    # 6. Annotated — the underlying type plus only the metadata that acts as a rule
    if origin is Annotated:

        # 6.1 get_args(Annotated[X, *meta]) == (X, *meta)
        underlying, *metadata = get_args(annotation)

        # 6.2 Keep only metadata build_annotated_rule also treats as validation
        #     (a Rule or a callable taking the value) — everything else is ignored there too
        parts = [
            _describe_metadata(item)
            for item in metadata
            if is_validating_metadata(item)
        ]

        # 6.3 Without validating metadata, Annotated[X, ...] reads as plain X
        base = format_annotation(underlying)
        return f"Annotated[{base}, {', '.join(parts)}]" if parts else base

    # 7. Any other generic — list[int], dict[str, int], Callable[[int], str], ...
    name = getattr(origin, "__name__", None) or safe_repr(origin)
    args = get_args(annotation)
    if not args:
        # 7.1 `tuple[()]` has no args either, but it is not the bare `typing.Tuple`
        return "tuple[()]" if origin is tuple and annotation is not Tuple else name
    return f"{name}[{', '.join(format_annotation(arg) for arg in args)}]"

_DESIGN_NOTES = """
# format_annotation — Readable Annotation Spelling

## Purpose
Turns a typing annotation into the short text a developer would write
("list[int]", "int | None", "dict[str, int]"). `build_typing_rule` attaches
this text to every composed rule it builds (via `Described`), so error
messages can name the annotation instead of its decomposed internals.

---

## 1. Why Not Just `repr(annotation)`

`repr()` gives "<class 'int'>" for a plain class, a "typing." prefix for
many constructs, and module-qualified names ("__main__.User") inside
generics. Recursing by hand keeps every level in the same short style and
lets `Callable[[int], str]`'s argument list and `Literal`'s raw values
format correctly.

---

## 2. Mirrors build_annotated_rule's Metadata Filter

Annotated metadata appears in the text only if `build_annotated_rule`
would also treat it as validation (`is_validating_metadata`: a Rule, or a
callable taking the value). Other metadata (strings, framework objects, a
callable with another signature) is invisible to both, so the text never
mentions something that does not take part in validation.

---

## 3. The Empty Tuple

`get_args` returns `()` both for the bare `typing.Tuple` and for `tuple[()]`
(the empty tuple), so empty args alone would print the empty tuple as plain
"tuple". The bare form is recognized by identity (`annotation is Tuple`) and
everything else with origin `tuple` and no args is spelled "tuple[()]",
matching what `build_tuple_rule` validates.

---

## 4. Leaf Helpers in Their Own Files

`_format_plain` (annotations without an origin) and `_describe_metadata` (one
metadata item) never call back into `format_annotation`, so they sit in their
own files without a cycle. The `Annotated` branch stays inline because it
recurses into `format_annotation` for the underlying type.

---

## 5. Falls Back Instead of Failing

Anything unrecognized falls back to `repr()`. This runs while a rule tree is
built, and an exotic annotation must not break construction just because
its text could not be prettified. (A user `Rule` used as an annotation is
described through its own `describe()`, which is contractually non-raising.)
"""
