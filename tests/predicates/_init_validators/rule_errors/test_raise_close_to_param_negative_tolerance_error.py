from typing import Any
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.rules.predicates._init_validators.rule_errors import (
    raise_close_to_param_negative_tolerance_error,
)
from simplibs.rules.exceptions import SimplibsRulesError


def test_raise_close_to_param_negative_tolerance_error_contract(subtests: Any) -> None:
    """Verify that raise_close_to_param_negative_tolerance_error raises ParamError wrapping ValueError."""

    assert_exception_function(
        subtests,
        raise_close_to_param_negative_tolerance_error,
        invalid_params=("abs_tol", -1),
        exception_type=ParamError,
        error_name="RULES_NEGATIVE_TOLERANCE_ERROR",
        label="CloseTo.abs_tol",
        expected="a tolerance that is zero or greater",
        problem="Parameter 'abs_tol' cannot be negative (-1).",
        how_to_fix=("Provide zero or a positive number for 'abs_tol'.", "Example: CloseTo(10.0, abs_tol=0.5)"),
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )
