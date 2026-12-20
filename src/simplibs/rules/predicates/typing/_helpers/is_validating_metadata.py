from typing import Any
# Outers
from ....base_class import Rule
from ..._helpers import accepts_one_positional_argument


def is_validating_metadata(item: Any) -> bool:
    """True if an `Annotated` metadata item takes part in validation.

    Args:
        item: One metadata item of `Annotated[X, ...]`.

    Returns:
        True for a `Rule` instance, or for a callable that can be called with
        the single value (`item(value)`). Everything else — strings, framework
        objects, a callable with another signature — carries no validation
        meaning for this library and is ignored.
    """

    # 1. A Rule always counts; a callable counts only if it can take the one value
    return isinstance(item, Rule) or (
        callable(item) and accepts_one_positional_argument(item)
    )


_DESIGN_NOTES = """
# is_validating_metadata — Which Annotated Metadata Counts

## Purpose
The single answer to "does this `Annotated` metadata item take part in
validation?", shared by `build_annotated_rule` (which builds the rule) and
`format_annotation` (which writes the text), so the two can never disagree.

---

## 1. The Rule

A `Rule` instance always counts. A callable counts only if it can be called
with the one value (`accepts_one_positional_argument`, the same soft arity
check `UserRule` applies). A callable that cannot — a zero-argument lambda, an
object whose `__call__` needs two arguments — is treated like any other
foreign metadata and ignored, instead of failing the whole annotation.

---

## 2. Uninspectable Callables Count

`accepts_one_positional_argument` answers True when the signature cannot be
read (some builtins), so those callables are used as predicates, as before.
"""
