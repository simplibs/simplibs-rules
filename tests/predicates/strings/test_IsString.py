"""Tests for the IsString rule and its helper functions."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.strings.IsString import (
    IsString,
    is_string,
)
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_string_contract(subtests: Any) -> None:
    """Verify the complete contract of the IsString rule."""
    rule = IsString()

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["", "hello", "123", "   "],
        invalid_values=[123, 10.5, True, None, [], {}],
        expected_description="str",
        deep_check=True,
        verbose=False,
    )


def test_is_string_describe() -> None:
    """Verify the description returned by IsString."""
    rule = IsString()
    assert rule.describe() == "str"


def test_is_string_exception(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when non-string value is passed."""
    rule = IsString()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(100, Kwargs(value_name="username")),
        exception_type=ValidationError,
        label="username",
        value=100,
        error_name="RULES_IS_STRING_ERROR",
        expected="a string",
        problem="Value 100 of type 'int' is not a string.",
        how_to_fix="Provide a str value.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_is_string_helpers(subtests: Any) -> None:
    """Verify the helper function is_string."""
    with subtests.test("is_string_helper"):
        assert is_string("text") is True
        assert is_string("") is True
        assert is_string(123) is False