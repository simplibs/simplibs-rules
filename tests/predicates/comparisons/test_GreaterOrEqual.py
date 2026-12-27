"""Tests for the GreaterOrEqual comparison rule."""

from simplibs.exception import ParamError
from decimal import Decimal
from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.comparisons import GreaterOrEqual
from simplibs.rules.exceptions import SimplibsRulesError


def test_greater_or_equal_contract(subtests: Any) -> None:
    """Verify the contract of the GreaterOrEqual rule."""
    rule = GreaterOrEqual(10)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[10, 11, 10.0, 100],
        invalid_values=[9.9, 9, 0, -5, "10", None, [10]],
        expected_description=">= 10",
        rule_factory=GreaterOrEqual,
        deep_check=True,
        verbose=False,
    )


def test_greater_or_equal_out_of_bounds_exception(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when value is strictly less than the threshold."""
    rule = GreaterOrEqual(10)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(5, Kwargs(value_name="age")),
        exception_type=ValidationError,
        label="age",
        value=5,
        error_name="RULES_GREATER_OR_EQUAL_ERROR",
        expected="value greater than or equal to 10",
        problem="Value 5 is less than 10.",
        how_to_fix="Provide a value greater than or equal to 10.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_greater_or_equal_incomparable_type_exception(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when input type cannot be compared to the threshold."""
    rule = GreaterOrEqual(10)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("text", Kwargs(value_name="age")),
        exception_type=ValidationError,
        label="age",
        value="text",
        error_name="RULES_GREATER_OR_EQUAL_ERROR",
        expected="value greater than or equal to 10",
        problem="Cannot compare 'str' ('text') with 'int' (10).",
        how_to_fix="Provide a value of a type comparable with 'int'.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_greater_or_equal_describe() -> None:
    """Verify the description phrase."""
    assert GreaterOrEqual(10).describe() == ">= 10"


@pytest.mark.parametrize("value", [float("nan"), Decimal("NaN"), Decimal("sNaN")])
def test_nan_never_satisfies_the_comparison(value: Any) -> None:
    """NaN is rejected with an ordinary card, also where ordering it would raise."""
    rule = GreaterOrEqual(0)

    assert not rule.is_valid(value)
    card = rule.build_exception(value)
    assert card.error_name == "RULES_GREATER_OR_EQUAL_ERROR"
    assert isinstance(card, ValueError)


@pytest.mark.parametrize("threshold", [float("nan"), Decimal("NaN"), Decimal("sNaN")])
def test_greater_or_equal_nan_threshold_raises(threshold: Any) -> None:
    """A NaN threshold is rejected when the rule is built."""
    with pytest.raises(ParamError) as info:
        GreaterOrEqual(threshold)

    assert info.value.error_name == "RULES_NAN_BOUND_ERROR"
