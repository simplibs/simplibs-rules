"""Tests for the GreaterThan comparison rule."""

from simplibs.exception import ParamError
from decimal import Decimal
from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.comparisons import GreaterThan
from simplibs.rules.exceptions import SimplibsRulesError


def test_greater_than_contract(subtests: Any) -> None:
    """Verify the contract of the GreaterThan rule."""
    rule = GreaterThan(10)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[11, 15, 10.1, 100],
        invalid_values=[10, 5, 0, -5, "15", None, [10]],
        expected_description="> 10",
        rule_factory=GreaterThan,
        deep_check=True,
        verbose=False,
    )


def test_greater_than_out_of_bounds_exception(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when value is less than or equal to the threshold."""
    rule = GreaterThan(10)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(5, Kwargs(value_name="score")),
        exception_type=ValidationError,
        label="score",
        value=5,
        error_name="RULES_GREATER_THAN_ERROR",
        expected="value greater than 10",
        problem="Value 5 is not greater than 10.",
        how_to_fix="Provide a value strictly greater than 10.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_greater_than_incomparable_type_exception(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when input type cannot be compared to the threshold."""
    rule = GreaterThan(10)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("text", Kwargs(value_name="count")),
        exception_type=ValidationError,
        label="count",
        value="text",
        error_name="RULES_GREATER_THAN_ERROR",
        expected="value greater than 10",
        problem="Cannot compare 'str' ('text') with 'int' (10).",
        how_to_fix="Provide a value of a type comparable with 'int'.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_greater_than_describe() -> None:
    """Verify the description phrase."""
    assert GreaterThan(10).describe() == "> 10"


@pytest.mark.parametrize("value", [float("nan"), Decimal("NaN"), Decimal("sNaN")])
def test_nan_never_satisfies_the_comparison(value: Any) -> None:
    """NaN is rejected with an ordinary card, also where ordering it would raise."""
    rule = GreaterThan(0)

    assert not rule.is_valid(value)
    card = rule.build_exception(value)
    assert card.error_name == "RULES_GREATER_THAN_ERROR"
    assert isinstance(card, ValueError)


@pytest.mark.parametrize("threshold", [float("nan"), Decimal("NaN"), Decimal("sNaN")])
def test_greater_than_nan_threshold_raises(threshold: Any) -> None:
    """A NaN threshold is rejected when the rule is built."""
    with pytest.raises(ParamError) as info:
        GreaterThan(threshold)

    assert info.value.error_name == "RULES_NAN_BOUND_ERROR"
