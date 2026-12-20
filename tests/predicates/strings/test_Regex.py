"""Tests for the Regex rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.strings import Regex
from simplibs.rules.exceptions import SimplibsRulesError


def test_regex_contract(subtests: Any) -> None:
    """Verify the complete contract of the Regex rule."""
    rule = Regex(r"^[a-z]+$")

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["hello", "abc", "z"],
        invalid_values=["Hello", "abc123", "", " ", 123, None, True],
        invalid_init_params=[
            ((123,), {}),
            ((None,), {}),
            (("[a-z",), {}),
        ],
        rule_factory=Regex,
        expected_description="string matching /^[a-z]+$/",
        deep_check=True,
        verbose=False,
    )


def test_regex_describe() -> None:
    """Verify the description returned by Regex."""
    rule = Regex(r"^\d+$")
    assert rule.describe() == "string matching /^\\d+$/"


def test_regex_exception_type_error(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when input value is not a string."""
    rule = Regex(r"^\d+$")

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(123, Kwargs(value_name="zip_code")),
        exception_type=ValidationError,
        label="zip_code",
        value=123,
        error_name="RULES_REGEX_ERROR",
        expected="string matching pattern /^\\d+$/",
        problem="Value 123 of type 'int' is not a string.",
        how_to_fix="Provide a string matching pattern /^\\d+$/.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_regex_exception_value_error(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when string does not match the regular expression."""
    rule = Regex(r"^\d+$")

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("abc", Kwargs(value_name="zip_code")),
        exception_type=ValidationError,
        label="zip_code",
        value="abc",
        error_name="RULES_REGEX_ERROR",
        expected="string matching pattern /^\\d+$/",
        problem="Value 'abc' does not match pattern /^\\d+$/.",
        how_to_fix="Ensure the string format matches regex pattern /^\\d+$/.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )