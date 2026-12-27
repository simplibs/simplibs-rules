"""Tests for the Equals equality rule."""

from decimal import Decimal
from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.comparisons import Equals
from simplibs.rules.exceptions import SimplibsRulesError


def test_equals_contract(subtests: Any) -> None:
    """Verify the contract of the Equals rule."""
    rule = Equals("active")

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["active"],
        invalid_values=["inactive", "ACTIVE", 123, None, False, ["active"]],
        expected_description="equal to 'active'",
        rule_factory=Equals,
        deep_check=True,
        verbose=False,
    )


def test_equals_exception(subtests: Any) -> None:
    """Verify the exception card diagnosis upon value inequality."""
    rule = Equals("active")

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("pending", Kwargs(value_name="status")),
        exception_type=ValidationError,
        label="status",
        value="pending",
        error_name="RULES_EQUALS_ERROR",
        expected="'active'",
        problem="Value 'pending' is not equal to expected 'active'.",
        how_to_fix="Provide a value equal to 'active'.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_equals_describe() -> None:
    """Verify the description phrase."""
    assert Equals("active").describe() == "equal to 'active'"


def test_equals_signaling_nan_value_is_rejected() -> None:
    """A signaling NaN fails the rule without leaking InvalidOperation."""
    rule = Equals(5)

    assert not rule.is_valid(Decimal("sNaN"))
    assert rule.build_exception(Decimal("sNaN")).error_name == "RULES_EQUALS_ERROR"
