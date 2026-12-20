"""Tests for the IsDigitString rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.strings import IsDigitString
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_digit_string_contract(subtests: Any) -> None:
    """Verify the complete contract of the IsDigitString rule."""
    rule = IsDigitString()

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["123", "007", "0"],
        invalid_values=["", "12.3", "-5", "123a", "abc", 123, None, True],
        expected_description="digit string",
        rule_factory=IsDigitString,
        deep_check=True,
        verbose=False,
    )


def test_is_digit_string_exception_type_error(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when input value is not a string."""
    rule = IsDigitString()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(123, Kwargs(value_name="pin")),
        exception_type=ValidationError,
        label="pin",
        value=123,
        error_name="RULES_IS_DIGIT_STRING_ERROR",
        expected="a non-empty, purely numeric-digit string",
        problem="Value 123 of type 'int' is not a string.",
        how_to_fix="Provide a string value.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_is_digit_string_exception_value_error(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when string contains non-digit characters or is empty."""
    rule = IsDigitString()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("12a3", Kwargs(value_name="pin")),
        exception_type=ValidationError,
        label="pin",
        value="12a3",
        error_name="RULES_IS_DIGIT_STRING_ERROR",
        expected="a non-empty, purely numeric-digit string",
        problem="Value '12a3' contains non-digit characters or is empty.",
        how_to_fix="Provide a non-empty string containing only digit characters.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_is_digit_string_describe() -> None:
    """Verify the description phrase."""
    assert IsDigitString().describe() == "digit string"