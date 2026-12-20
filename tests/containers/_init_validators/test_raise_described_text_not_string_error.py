from typing import Any
import pytest
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.rules.containers._init_validators import (
    raise_described_text_not_string_error,
)
from simplibs.rules.exceptions import SimplibsRulesError


@pytest.mark.parametrize("value", [5, None, ["list"], b"bytes"], ids=["int", "None", "list", "bytes"])
def test_raise_described_text_not_string_error_contract(subtests: Any, value: Any) -> None:
    """Verify that raise_described_text_not_string_error raises ParamError naming the parameter."""

    assert_exception_function(
        subtests,
        raise_described_text_not_string_error,
        invalid_params=(value,),
        exception_type=ParamError,
        error_name="RULES_PARAM_NOT_TYPE_ERROR",
        label="Described.text",
        expected="string",
        value=value,
        problem=f"Parameter 'text' must be a str, got '{type(value).__name__}'.",
        how_to_fix=(
            "Provide the description as a string.",
            "Example: Described(IsInteger(), 'whole number')",
        ),
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )
