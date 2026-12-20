"""Tests for the IsAlpha rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.strings import IsAlpha
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_alpha_contract(subtests: Any) -> None:
    """Verify the complete contract of the IsAlpha rule."""
    rule = IsAlpha()

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["abc", "Hello", "Příliš"],
        invalid_values=["", "abc1", "hello world", "a-b", 123, None, True],
        expected_description="alphabetic string",
        rule_factory=IsAlpha,
        deep_check=True,
        verbose=False,
    )


def test_is_alpha_exception_type_error(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when input value is not a string."""
    rule = IsAlpha()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(None, Kwargs(value_name="name")),
        exception_type=ValidationError,
        label="name",
        value=None,
        error_name="RULES_IS_ALPHA_ERROR",
        expected="a non-empty, purely alphabetic string",
        problem="Value None of type 'NoneType' is not a string.",
        how_to_fix="Provide a string value.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_is_alpha_exception_value_error(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when string contains non-alphabetic characters or is empty."""
    rule = IsAlpha()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("abc123", Kwargs(value_name="name")),
        exception_type=ValidationError,
        label="name",
        value="abc123",
        error_name="RULES_IS_ALPHA_ERROR",
        expected="a non-empty, purely alphabetic string",
        problem="Value 'abc123' contains non-alphabetic characters or is empty.",
        how_to_fix="Provide a non-empty string containing only alphabetic characters.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_is_alpha_describe() -> None:
    """Verify the description phrase."""
    assert IsAlpha().describe() == "alphabetic string"