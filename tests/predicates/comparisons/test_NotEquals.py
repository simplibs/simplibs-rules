"""Tests for the NotEquals equality rule."""

from decimal import Decimal
from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.comparisons import NotEquals
from simplibs.rules.exceptions import SimplibsRulesError


def test_not_equals_contract(subtests: Any) -> None:
    """Verify the contract of the NotEquals rule."""
    rule = NotEquals(0)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[1, -1, "0", None, [0]],
        invalid_values=[0, 0.0, False],
        expected_description="not equal to 0",
        rule_factory=NotEquals,
        deep_check=True,
        verbose=False,
    )


def test_not_equals_exception(subtests: Any) -> None:
    """Verify exception card diagnosis upon forbidden match."""
    rule = NotEquals(0)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(0, Kwargs(value_name="divisor")),
        exception_type=ValidationError,
        label="divisor",
        value=0,
        error_name="RULES_NOT_EQUALS_ERROR",
        expected="value not equal to 0",
        problem="Value 0 is equal to forbidden value 0.",
        how_to_fix="Provide a value other than 0.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_not_equals_describe() -> None:
    """Verify the description phrase."""
    assert NotEquals(0).describe() == "not equal to 0"


def test_not_equals_signaling_nan_value_is_rejected() -> None:
    """A signaling NaN fails the rule without leaking InvalidOperation."""
    rule = NotEquals(5)

    assert not rule.is_valid(Decimal("sNaN"))
    assert rule.build_exception(Decimal("sNaN")).error_name == "RULES_NOT_EQUALS_ERROR"
