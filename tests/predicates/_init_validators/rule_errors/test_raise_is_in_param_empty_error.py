from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.rules.predicates._init_validators.rule_errors import (
    raise_is_in_param_empty_error,
)
from simplibs.rules.exceptions import SimplibsRulesError


@pytest.mark.parametrize("options", [[], (), set(), frozenset(), {}])
def test_raise_is_in_param_empty_error_contract(subtests: Any, options: Any) -> None:
    """Verify that raise_is_in_param_empty_error raises ParamError wrapping ValueError."""

    assert_exception_function(
        subtests,
        raise_is_in_param_empty_error,
        invalid_params=(options,),
        exception_type=ParamError,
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
        verbose=False,
    )
