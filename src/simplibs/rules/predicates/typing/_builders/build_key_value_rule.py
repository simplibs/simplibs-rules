from typing import Any, get_args, get_origin
# Outers
from ....base_class import Rule
from ....containers import AllOf, ForEachKey, ForEachValue
from ....predicates.introspection import IsInstance
from .._validations import raise_unsupported_annotation_error


def build_key_value_rule(annotation: Any) -> Rule:
    """KEY_VALUE process: mapping type check + rule(key) + rule(value).

    Covers dict[K, V], Mapping[K, V], MutableMapping[K, V], and any other
    mapping-shaped generic registered against this builder in the origin table.
    """
    # Local import of build_typing_rule — circle: build_typing_rule -> build_key_value_rule -> build_typing_rule
    from ..build_typing_rule import build_typing_rule

    # 1. Base mapping check
    origin = get_origin(annotation)
    parts: list[Rule] = [IsInstance(origin)]

    # 2. Key/value rules, if the annotation specifies them
    args = get_args(annotation)
    if args:

        # 2.1 Exactly a key and a value annotation — `dict[str]` is not valid
        if len(args) != 2:
            raise_unsupported_annotation_error(annotation)

        key_type, value_type = args
        key_rule = build_typing_rule(key_type)
        value_rule = build_typing_rule(value_type)

        # 2.2 Every key must satisfy key_rule — a failing key is labelled opts[key 'zz']
        parts.append(ForEachKey(key_rule))

        # 2.3 Every value must satisfy value_rule — a failing value is labelled opts['b']
        parts.append(ForEachValue(value_rule))

    # 3. Collapse to a single Rule
    return (
        AllOf(*parts)
        if len(parts) > 1
        else parts[0]
    )


_DESIGN_NOTES = """
# build_key_value_rule — KEY_VALUE Process

## Purpose
Handles mapping types (`dict[K, V]`, `Mapping[K, V]`, etc.) by combining a type
check with element-wise rules for keys and values.

---

## 1. Composition via `ForEachKey` and `ForEachValue`

The mapping itself is handed to `ForEachKey(rule)` and `ForEachValue(rule)`, so
the key stays available when an exception is built. A failing value is labelled
by its key (`opts['b']`), a failing key is marked as such (`opts[key 'zz']`).
Full `Rule` semantics, error reporting, and exception generation
(`build_exception`) are preserved for failing keys or values.

The earlier composition, `Compose(mapping.values(), ForEach(rule))`, passed a bare
view to `ForEach`, which could only report the position of the item
(`opts[1]`) — and could not tell a failing key from a failing value.

---

## 2. Check Order

`AllOf` checks the mapping type first, then the keys, then the values, so a
wrong key is reported before a wrong value.

---

## 3. Unsubscripted Generic Fallback

Unsubscripted mappings (`dict`, `Mapping`) yield `args == ()`. Step 3 is skipped,
returning a single `IsInstance(mapping)` rule equivalent to `dict[Any, Any]`.

---

## 4. Exactly Two Arguments

`typing` does not check the number of arguments at runtime, so `dict[str]`
is a legal object. Unpacking it into `key_type, value_type` used to leak a
bare `ValueError`; it is now reported as an unsupported annotation
(`ParamError`) like every other malformed annotation.

---

## 5. Local Import

`build_typing_rule` is imported inside the function. The circle is
`build_typing_rule` -> `build_key_value_rule` -> `build_typing_rule`: every nested
annotation is built by the dispatcher again, and the dispatcher imports every
builder (through the origin table) when the module loads. A top-level import
here would be a genuine circular import; inside the function body it resolves
the first time the builder actually runs.
"""
