from typing import Any
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.rules.predicates._init_validators.rule_errors import (
    raise_close_to_param_too_large_error,
)
from simplibs.rules.exceptions import SimplibsRulesError


def test_raise_close_to_param_too_large_error_contract(subtests: Any) -> None:
    """Verify that raise_close_to_param_too_large_error raises ParamError wrapping ValueError."""

    assert_exception_function(
        subtests,
        raise_close_to_param_too_large_error,
        invalid_params=("abs_tol", 10**400),
        exception_type=ParamError,
        error_name="RULES_PARAM_TOO_LARGE_ERROR",
        label="CloseTo.abs_tol",
        expected="a number that fits into a float",
        problem="Parameter 'abs_tol' is too large to be converted to a float.",
        how_to_fix=("Provide a smaller number for 'abs_tol'.", "Example: CloseTo(10.0, abs_tol=0.5)"),
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )
