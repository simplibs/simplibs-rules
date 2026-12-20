"""Tests for the DivisibleBy arithmetic rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.arithmetic import DivisibleBy
from simplibs.rules.exceptions import SimplibsRulesError


def test_divisible_by_contract(subtests: Any) -> None:
    """Verify the complete contract of DivisibleBy rule using master orchestrator."""
    rule = DivisibleBy(3)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[3, 6, 9, 0, -3, -6],
        invalid_values=[1, 2, 4, 3.0, "3", None, True, False],
        expected_description="multiple of 3",
        rule_factory=DivisibleBy,
        invalid_init_params=[
            ((0,), {}),           # Divisor 0 raises ParamError
            (("3",), {}),         # Non-integer divisor raises ParamError
            ((3.0,), {}),         # Float divisor raises ParamError
            ((True,), {}),        # Bool divisor raises ParamError
            ((None,), {}),        # None divisor raises ParamError
        ],
        deep_check=True,
        verbose=False,
    )


def test_divisible_by_not_divisible_exception(subtests: Any) -> None:
    """Verify diagnosis upon divisibility failure for an integer (ValueError)."""
    rule = DivisibleBy(5)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(12, Kwargs(value_name="amount")),
        exception_type=ValidationError,
        label="amount",
        value=12,
        error_name="RULES_DIVISIBLE_BY_ERROR",
        expected="multiple of 5",
        problem="Value 12 is not divisible by 5.",
        how_to_fix="Provide a multiple of 5 (e.g., 5, 10).",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_divisible_by_type_error_exception(subtests: Any) -> None:
    """Verify that passing a non-integer value raises an exception wrapped in TypeError."""
    rule = DivisibleBy(2)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("4", Kwargs(value_name="code")),
        exception_type=ValidationError,
        label="code",
        value="4",
        error_name="RULES_DIVISIBLE_BY_ERROR",
        expected="multiple of 2",
        problem="Value '4' of type 'str' is not an integer.",
        how_to_fix="Provide an integer value.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_divisible_by_negative_divisor_and_values() -> None:
    """Verify divisibility functionality with a negative divisor and negative values."""
    rule = DivisibleBy(-4)

    assert rule.is_valid(8) is True
    assert rule.is_valid(-12) is True
    assert rule.is_valid(0) is True
    assert rule.is_valid(5) is False


def test_divisible_by_rejects_booleans() -> None:
    """Verify that True/False are strictly rejected even though they inherit from int in Python."""
    rule = DivisibleBy(1)

    assert rule.is_valid(True) is False
    assert rule.is_valid(False) is False


def test_divisible_by_describe() -> None:
    """Verify the description phrase built from divisor parameter."""
    assert DivisibleBy(3).describe() == "multiple of 3"
    assert DivisibleBy(-4).describe() == "multiple of -4"