from typing import Any
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.rules.predicates._init_validators.shared_errors import (
    raise_param_nan_error,
)
from simplibs.rules.exceptions import SimplibsRulesError


def test_raise_param_nan_error_contract(subtests: Any) -> None:
    """Verify that raise_param_nan_error raises ParamError wrapping ValueError."""

    assert_exception_function(
        subtests,
        raise_param_nan_error,
        invalid_params=("InRange", "min_val", float("nan")),
        exception_type=ParamError,
        error_name="RULES_NAN_BOUND_ERROR",
        label="InRange.min_val",
        expected="a number other than NaN",
        problem="Parameter 'min_val' cannot be NaN (nan), because nothing can be compared with it.",
        how_to_fix=("Provide a real number for 'min_val'.", "Use float('inf') or float('-inf') for an open side."),
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )
