from .accepts_one_positional_argument import accepts_one_positional_argument
from .format_container import format_container
from .format_type_name import format_type_name
from .get_length import get_length
from .is_found import is_found
from .is_nan_value import is_nan_value
from .is_non_negative_integer import is_non_negative_integer
from .is_searchable import is_searchable

_DESIGN_NOTES = """
# Predicate Rules Internal Helpers Sub-Package

## Purpose
Shared runtime helpers used internally by predicate validation rules
(`IsSubsetOf`, `IsSupersetOf`, `IsIn`, `NotIn`, `UserRule`, etc.) to provide
consistent formatting and signature validation ahead of rule execution.

## Internal Components Registry

| Component                        | Type     | Description                                                                     |
| :------------------------------- | :------- | :------------------------------------------------------------------------------ |
| `accepts_one_positional_argument` | Function | Best-effort arity guard checking if a callable can accept `rule(value)`.        |
| `format_container`               | Function | Formats containers deterministically (sorting sets/frozensets when possible).   |
| `format_type_name`               | Function | Names a class for descriptions and cards; `NoneType` reads "None".              |
| `get_length`                      | Function | `len()` that answers `math.inf` instead of raising `OverflowError`.             |
| `is_found`                        | Function | `item in value` that answers False when the comparison raises.                  |
| `is_searchable`                   | Function | False when `item in value` raises `TypeError`.                                  |
| `is_nan_value`                    | Function | True for a `float` or `Decimal` NaN, signaling included.                        |
| `is_non_negative_integer`        | Function | True for an `int` (not `bool`) that is zero or greater.                         |
"""