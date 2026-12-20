"""Tests for the EndsWith rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.strings import EndsWith
from simplibs.rules.exceptions import SimplibsRulesError


def test_ends_with_contract(subtests: Any) -> None:
    """Verify the complete contract of the EndsWith rule."""
    rule = EndsWith(".py")

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["script.py", "test_file.py", ".py"],
        invalid_values=["script.pyc", "script.py.bak", "script.txt", "", 123, None, True],
        invalid_init_params=[
            ((123,), {}),       # Non-string suffix -> ParamError
            ((None,), {}),      # None suffix -> ParamError
            ((True,), {}),      # Boolean suffix -> ParamError
            (([],), {}),        # List suffix -> ParamError
        ],
        expected_description="string ending with '.py'",
        rule_factory=EndsWith,
        deep_check=True,
        verbose=False,
    )


def test_ends_with_exception_type_error(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when input value is not a string."""
    rule = EndsWith(".py")

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(None, Kwargs(value_name="filename")),
        exception_type=ValidationError,
        label="filename",
        value=None,
        error_name="RULES_ENDS_WITH_ERROR",
        expected="string ending with '.py'",
        problem="Value None of type 'NoneType' is not a string.",
        how_to_fix="Provide a string value.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_ends_with_exception_value_error(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when string does not end with the required suffix."""
    rule = EndsWith(".py")

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("document.txt", Kwargs(value_name="filename")),
        exception_type=ValidationError,
        label="filename",
        value="document.txt",
        error_name="RULES_ENDS_WITH_ERROR",
        expected="string ending with '.py'",
        problem="Value 'document.txt' does not end with '.py'.",
        how_to_fix="Provide a string ending with '.py'.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_ends_with_describe() -> None:
    """Verify the description phrase."""
    assert EndsWith(".py").describe() == "string ending with '.py'"
    assert EndsWith("txt").describe() == "string ending with 'txt'"