"""Tests for the LessThan comparison rule."""

from simplibs.exception import ParamError
from decimal import Decimal
from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.comparisons import LessThan
from simplibs.rules.exceptions import SimplibsRulesError


def test_less_than_contract(subtests: Any) -> None:
    """Verify the contract of the LessThan rule."""
    rule = LessThan(100)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[99, 0, -10, 99.9],
        invalid_values=[100, 101, 150, "50", None, [50]],
        expected_description="< 100",
        rule_factory=LessThan,
        deep_check=True,
        verbose=False,
    )


def test_less_than_out_of_bounds_exception(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when value is greater than or equal to threshold."""
    rule = LessThan(100)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(150, Kwargs(value_name="percentage")),
        exception_type=ValidationError,
        label="percentage",
        value=150,
        error_name="RULES_LESS_THAN_ERROR",
        expected="value less than 100",
        problem="Value 150 is not less than 100.",
        how_to_fix="Provide a value strictly less than 100.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_less_than_incomparable_type_exception(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when input type cannot be compared to the threshold."""
    rule = LessThan(100)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("text", Kwargs(value_name="percentage")),
        exception_type=ValidationError,
        label="percentage",
        value="text",
        error_name="RULES_LESS_THAN_ERROR",
        expected="value less than 100",
        problem="Cannot compare 'str' ('text') with 'int' (100).",
        how_to_fix="Provide a value of a type comparable with 'int'.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_less_than_describe() -> None:
    """Verify the description phrase."""
    assert LessThan(100).describe() == "< 100"


@pytest.mark.parametrize("value", [float("nan"), Decimal("NaN"), Decimal("sNaN")])
def test_nan_never_satisfies_the_comparison(value: Any) -> None:
    """NaN is rejected with an ordinary card, also where ordering it would raise."""
    rule = LessThan(0)

    assert not rule.is_valid(value)
    card = rule.build_exception(value)
    assert card.error_name == "RULES_LESS_THAN_ERROR"
    assert isinstance(card, ValueError)


@pytest.mark.parametrize("threshold", [float("nan"), Decimal("NaN"), Decimal("sNaN")])
def test_less_than_nan_threshold_raises(threshold: Any) -> None:
    """A NaN threshold is rejected when the rule is built."""
    with pytest.raises(ParamError) as info:
        LessThan(threshold)

    assert info.value.error_name == "RULES_NAN_BOUND_ERROR"
