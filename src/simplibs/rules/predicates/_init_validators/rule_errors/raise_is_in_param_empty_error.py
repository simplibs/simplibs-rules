from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsRulesError


def raise_is_in_param_empty_error(options: Any) -> NoReturn:
    """Raise a ParamError (ValueError) for an empty collection of options in the IsIn rule."""

    # 1. Build and raise the exception
    raise ParamError(
        error_name="RULES_IS_IN_EMPTY_OPTIONS_ERROR",
        label="IsIn.options",
        expected="a non-empty container",
        value=options,
        problem="There are no options, so no value could ever pass.",
        how_to_fix=(
            "Provide at least one option.",
            "Example: IsIn(['draft', 'published'])",
        ),
        exception=(SimplibsRulesError, ValueError),
    )


_DESIGN_NOTES = """
# raise_is_in_param_empty_error — Empty Options Guard

## Purpose
Raises when `IsIn` is built with an empty collection. The type of the
parameter is right, its content is not, hence `ValueError`.

`NotIn` has no such guard: banning nothing is a meaningful rule that accepts
everything.
"""
