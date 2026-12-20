"""Tests for the IsNan rule."""

from typing import Any
import math
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.exception import ValidationError
from simplibs.rules.predicates.numeric import IsNan
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_nan_contract(subtests: Any) -> None:
    """Verify contract for IsNan without relying on generic assert_rule_contract (handles IEEE 754 nan != nan)."""
    rule = IsNan()

    # 1. Valid input test (float NaN)
    with subtests.test("valid_input_nan"):
        val = float("nan")
        assert rule.is_valid(val) is True
        assert rule.validate(val) is True

        returned_val = rule.validate(val, return_value=True)
        assert isinstance(returned_val, float)
        assert math.isnan(returned_val)  # Used instead of `== val`, which fails

    # 2. Invalid inputs test
    invalid_values = [0.0, 10.5, float("inf"), 10, "nan", True, None]
    for invalid_val in invalid_values:
        with subtests.test(f"invalid_input_{invalid_val!r}"):
            assert rule.is_valid(invalid_val) is False
            with pytest.raises(ValidationError):
                rule.validate(invalid_val)


def test_is_nan_exception_type_error(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when value is not a float."""
    rule = IsNan()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("nan", Kwargs(value_name="val")),
        exception_type=ValidationError,
        label="val",
        value="nan",
        error_name="RULES_IS_NAN_ERROR",
        expected="float('nan')",
        problem="Value 'nan' is of type 'str', expected float.",
        how_to_fix="Provide float('nan').",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_is_nan_exception_value_error(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when value is a non-NaN float."""
    rule = IsNan()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(1.23, Kwargs(value_name="val")),
        exception_type=ValidationError,
        label="val",
        value=1.23,
        error_name="RULES_IS_NAN_ERROR",
        expected="float('nan')",
        problem="Value 1.23 is a regular (non-NaN) float.",
        how_to_fix="Provide float('nan').",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_is_nan_describe() -> None:
    """Verify the description phrase."""
    assert IsNan().describe() == "NaN"