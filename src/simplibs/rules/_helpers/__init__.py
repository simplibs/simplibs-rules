from .safe_repr import safe_repr
from .safe_str import safe_str


_DESIGN_NOTES = """
# Library-Wide Internal Helpers Sub-Package

## Purpose
Helpers shared by both `containers` and `predicates`.

## Internal Components Registry

| Component   | Type     | Description                                              |
| :---------- | :------- | :------------------------------------------------------- |
| `safe_repr` | Function | `repr()` that answers with a marker instead of raising.  |
| `safe_str`  | Function | `str()` that answers with a marker instead of raising.   |
"""
