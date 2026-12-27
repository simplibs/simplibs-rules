"""Tests for the LessOrEqual comparison rule."""

from simplibs.exception import ParamError
from decimal import Decimal
from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.comparisons import LessOrEqual
from simplibs.rules.exceptions import SimplibsRulesError


def test_less_or_equal_contract(subtests: Any) -> None:
    """Verify the contract of the LessOrEqual rule."""
    rule = LessOrEqual(100)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[100, 99, 0, -10, 100.0],
        invalid_values=[100.1, 101, 150, "50", None, [50]],
        expected_description="<= 100",
        rule_factory=LessOrEqual,
        deep_check=True,
        verbose=False,
    )


def test_less_or_equal_out_of_bounds_exception(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when value is strictly greater than the threshold."""
    rule = LessOrEqual(100)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(150, Kwargs(value_name="speed")),
        exception_type=ValidationError,
        label="speed",
        value=150,
        error_name="RULES_LESS_OR_EQUAL_ERROR",
        expected="value less than or equal to 100",
        problem="Value 150 is greater than 100.",
        how_to_fix="Provide a value less than or equal to 100.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_less_or_equal_incomparable_type_exception(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when input type cannot be compared to the threshold."""
    rule = LessOrEqual(100)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("text", Kwargs(value_name="speed")),
        exception_type=ValidationError,
        label="speed",
        value="text",
        error_name="RULES_LESS_OR_EQUAL_ERROR",
        expected="value less than or equal to 100",
        problem="Cannot compare 'str' ('text') with 'int' (100).",
        how_to_fix="Provide a value of a type comparable with 'int'.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_less_or_equal_describe() -> None:
    """Verify the description phrase."""
    assert LessOrEqual(100).describe() == "<= 100"


@pytest.mark.parametrize("value", [float("nan"), Decimal("NaN"), Decimal("sNaN")])
def test_nan_never_satisfies_the_comparison(value: Any) -> None:
    """NaN is rejected with an ordinary card, also where ordering it would raise."""
    rule = LessOrEqual(0)

    assert not rule.is_valid(value)
    card = rule.build_exception(value)
    assert card.error_name == "RULES_LESS_OR_EQUAL_ERROR"
    assert isinstance(card, ValueError)


@pytest.mark.parametrize("threshold", [float("nan"), Decimal("NaN"), Decimal("sNaN")])
def test_less_or_equal_nan_threshold_raises(threshold: Any) -> None:
    """A NaN threshold is rejected when the rule is built."""
    with pytest.raises(ParamError) as info:
        LessOrEqual(threshold)

    assert info.value.error_name == "RULES_NAN_BOUND_ERROR"
