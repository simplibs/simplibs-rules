"""Tests for the IsFalse checker rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.checkers import IsFalse
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_false_contract(subtests: Any) -> None:
    """Verify the complete contract of IsFalse rule using master orchestrator."""
    rule = IsFalse()

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[False],
        invalid_values=[True, 0, "", [], None],
        expected_description="False",
        rule_factory=IsFalse,
        deep_check=True,
        verbose=False,
    )


def test_is_false_exception_details(subtests: Any) -> None:
    """Verify exact exception details when passing a non-False value."""
    rule = IsFalse()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(True, Kwargs(value_name="flag")),
        exception_type=ValidationError,
        label="flag",
        value=True,
        error_name="RULES_IS_FALSE_ERROR",
        expected="False",
        problem="Value is not False (got True).",
        how_to_fix="Provide the literal boolean value False.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_is_false_describe() -> None:
    """Verify the description phrase."""
    assert IsFalse().describe() == "False"