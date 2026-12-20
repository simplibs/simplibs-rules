"""Tests for the IsNone checker rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.checkers import IsNone
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_none_contract(subtests: Any) -> None:
    """Verify the complete contract of IsNone rule using master orchestrator."""
    rule = IsNone()

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[None],
        invalid_values=[False, 0, "", [], True],
        expected_description="None",
        rule_factory=IsNone,
        deep_check=True,
        verbose=False,
    )


def test_is_none_exception_details(subtests: Any) -> None:
    """Verify exact exception details when passing a non-None value."""
    rule = IsNone()

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("not none", Kwargs(value_name="config")),
        exception_type=ValidationError,
        label="config",
        value="not none",
        error_name="RULES_IS_NONE_ERROR",
        expected="None",
        problem="Value is not None (got 'not none').",
        how_to_fix="Provide None.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_is_none_describe() -> None:
    """Verify the description phrase."""
    assert IsNone().describe() == "None"