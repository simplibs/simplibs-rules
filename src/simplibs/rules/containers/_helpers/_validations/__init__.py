from .raise_invalid_predicate import raise_invalid_predicate


_DESIGN_NOTES = """
# Container Helper Validations Sub-Package

## Purpose
Guard functions used by the internal helpers of container rules, raising a
structured `ParamError` when an object cannot be used as a rule.

## Internal Components Registry

| Component                 | Type     | Description                                                              |
| :------------------------ | :------- | :----------------------------------------------------------------------- |
| `raise_invalid_predicate` | Function | Raises when an object is neither a `Rule` nor a callable.                |
"""
