"""Tests for the IsLowercase rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.strings import IsLowercase
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_lowercase_contract(subtests: Any) -> None:
    """Verify the complete contract of the IsLowercase rule."""
    rule = IsLowercase()

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["hello", "hello123", "a-b-c!"],
        invalid_values=["", "123", "Hello", "HELLO", "hello World", 123, None, True],
        expected_description="lowercase string",
        rule_factory=IsLowercase,
        deep_check=True,
        verbose=False,
    )


def test_is_lowercase_exception_type_error(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when input value is not a string."""
    rule = IsLowercase()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(None, Kwargs(value_name="username")),
        exception_type=ValidationError,
        label="username",
        value=None,
        error_name="RULES_IS_LOWERCASE_ERROR",
        expected="an entirely lowercase string",
        problem="Value None of type 'NoneType' is not a string.",
        how_to_fix="Provide a string value.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_is_lowercase_exception_value_error(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when string contains uppercase characters or has no cased characters."""
    rule = IsLowercase()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("User", Kwargs(value_name="username")),
        exception_type=ValidationError,
        label="username",
        value="User",
        error_name="RULES_IS_LOWERCASE_ERROR",
        expected="an entirely lowercase string",
        problem="Value 'User' contains an uppercase character or has no cased characters.",
        how_to_fix="Provide a string that is entirely lowercase (with at least one letter).",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_is_lowercase_describe() -> None:
    """Verify the description phrase."""
    assert IsLowercase().describe() == "lowercase string"