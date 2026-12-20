"""Tests for the IsPi rule."""

from typing import Any
from decimal import Decimal
import math
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.numeric import IsPi
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_pi_contract(subtests: Any) -> None:
    """Verify the complete contract of the IsPi rule."""
    # For 2 decimal places, math.pi rounds to 3.14
    rule = IsPi(decimal_places=2)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[3.14, 3.14159, Decimal("3.14")],
        invalid_values=[3.1, 3.15, 3.0, "3.14", True, None, []],
        invalid_init_params=[
            ((-1,), {}),       # Negative decimal places -> ParamError
            ((1.5,), {}),      # Float in init -> ParamError
            (("2",), {}),      # String in init -> ParamError
            ((True,), {}),     # Boolean in init -> ParamError
        ],
        expected_description="pi to 2 decimals",
        rule_factory=IsPi,
        deep_check=True,
        verbose=False,
    )


def test_is_pi_exception_type_error(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when non-numeric type is passed."""
    rule = IsPi(decimal_places=4)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("3.1416", Kwargs(value_name="pi_val")),
        exception_type=ValidationError,
        label="pi_val",
        value="3.1416",
        error_name="RULES_IS_PI_ERROR",
        expected="3.1416 (math.pi to 4 decimals)",
        problem="Value '3.1416' of type 'str' is not a numeric value.",
        how_to_fix="Provide a numeric value that rounds to 3.1416 at 4 decimal places.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_is_pi_exception_value_error(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when value does not match Pi after rounding."""
    rule = IsPi(decimal_places=2)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(3.55, Kwargs(value_name="pi_val")),
        exception_type=ValidationError,
        label="pi_val",
        value=3.55,
        error_name="RULES_IS_PI_ERROR",
        expected="3.14 (math.pi to 2 decimals)",
        problem="Value 3.55 rounds to 3.55, expected 3.14.",
        how_to_fix="Provide a value that rounds to 3.14 at 2 decimal places.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_is_pi_describe() -> None:
    """Verify the description phrase with parameters."""
    assert IsPi(decimal_places=3).describe() == "pi to 3 decimals"
    assert IsPi(decimal_places=5).describe() == "pi to 5 decimals"


@pytest.mark.parametrize(
    "value",
    [10**400, -(10**400)],
    ids=["huge positive int", "huge negative int"],
)
def test_is_pi_huge_int_is_rejected_without_raising(value: Any) -> None:
    """Verify an int too large for a float (OverflowError) is simply not pi."""
    assert IsPi(decimal_places=2).is_valid(value) is False


def test_is_pi_exception_for_a_huge_int_keeps_the_value_as_it_is() -> None:
    """Verify the diagnostic copes with a value that cannot be rounded: it reports the value itself."""
    huge = 10**400

    exc = IsPi(decimal_places=2).build_exception(huge, value_name="number")

    assert isinstance(exc, ValidationError)
    assert exc.value == huge
    assert "rounds to" in str(exc.problem)
