from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsRulesError


def raise_param_unhashable_item_error(
    rule_name: str,
    param_name: str,
    value: Any,
) -> NoReturn:
    """Unconditionally raise a ParamError (TypeError) for an unhashable item in a parameter."""

    # 1. Build and raise the exception
    raise ParamError(
        error_name="RULES_PARAM_UNHASHABLE_ITEM_ERROR",
        label=f"{rule_name}.{param_name}",
        expected="a container of hashable items",
        value=value,
        problem=f"Parameter '{param_name}' contains an item that cannot be hashed.",
        how_to_fix=(
            f"Use only hashable items in '{param_name}' (e.g. strings, numbers, tuples).",
            f"Example: {rule_name}([(1, 2), (3, 4)])",
        ),
        exception=(SimplibsRulesError, TypeError),
    )


_DESIGN_NOTES = """
# raise_param_unhashable_item_error — Unhashable Reference Item Guard

## Purpose
Raises a `ParamError` (wrapping `TypeError`) when a reference collection
holds an item that cannot be put into a `set`.

---

## 1. Execution Rationale

`IsSubsetOf` and `IsSupersetOf` store their reference as a `set`. Without this
guard an unhashable item raises a plain `TypeError`.
"""
