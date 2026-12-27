from .raise_close_to_param_negative_tolerance_error import raise_close_to_param_negative_tolerance_error
from .raise_close_to_param_too_large_error import raise_close_to_param_too_large_error
from .raise_has_length_param_conflict_error import raise_has_length_param_conflict_error
from .raise_is_in_param_empty_error import raise_is_in_param_empty_error
from .raise_regex_param_invalid_pattern_error import raise_regex_param_invalid_pattern_error
from .raise_user_rule_param_wrong_arity import raise_user_rule_param_wrong_arity


_DESIGN_NOTES = """
# Rule-Specific Constructor Error Guards Sub-Package

## Purpose
Guard functions that raise tailored `ParamError` diagnostics for
constructor problems specific to a single predicate rule, as opposed to
generic, reusable guards shared across many rules.

## Internal Components Registry

| Component                                  | Type     | Description                                                              |
| :----------------------------------------- | :------- | :----------------------------------------------------------------------- |
| `raise_close_to_param_negative_tolerance_error` | Function | Raises when `CloseTo` receives a negative tolerance. |
| `raise_close_to_param_too_large_error`     | Function | Raises when a `CloseTo` parameter does not fit into a float.             |
| `raise_has_length_param_conflict_error`    | Function | Raises when `HasLength` receives both `length` and `min_length`/`max_length`. |
| `raise_is_in_param_empty_error`            | Function | Raises when `IsIn` receives an empty collection of options. |
| `raise_regex_param_invalid_pattern_error`  | Function | Raises when `Regex` receives a syntactically invalid pattern string.     |
| `raise_user_rule_param_wrong_arity`        | Function | Raises when `UserRule` receives a callable incompatible with `rule(value)`. |
"""