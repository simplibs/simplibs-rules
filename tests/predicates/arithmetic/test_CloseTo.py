"""Tests for the CloseTo arithmetic rule."""

from simplibs.exception import ParamError
import math
from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.arithmetic import CloseTo
from simplibs.rules.exceptions import SimplibsRulesError


def test_close_to_contract(subtests: Any) -> None:
    """Verify the complete contract of CloseTo rule using master orchestrator."""
    rule = CloseTo(10.0, rel_tol=0.1)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[10.0, 10.5, 9.5, 10],
        invalid_values=[12.0, 8.0, "10.0", None, True],
        expected_description="close to 10.0",
        rule_factory=CloseTo,
        invalid_init_params=[
            (("invalid_target",), {}),             # Non-numeric target raises ParamError
            ((10.0,), {"rel_tol": "invalid"}),     # Non-numeric rel_tol raises ParamError
            ((10.0,), {"abs_tol": None}),          # Non-numeric abs_tol raises ParamError
            ((10.0,), {"rel_tol": True}),          # Bool rel_tol raises ParamError
        ],
        deep_check=True,
        verbose=False,
    )


def test_close_to_value_out_of_tolerance_exception(subtests: Any) -> None:
    """Verify diagnosis upon failure due to exceeding tolerated difference (ValueError)."""
    rule = CloseTo(100.0, rel_tol=0.01)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(105.0, Kwargs(value_name="measurement")),
        exception_type=ValidationError,
        label="measurement",
        value=105.0,
        error_name="RULES_CLOSE_TO_ERROR",
        expected="value close to 100.0",
        problem="Value 105.0 is not close to 100.0 (tolerance: rel=0.01).",
        how_to_fix="Provide a value approximately equal to 100.0.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_close_to_abs_tolerance_exception_formatting(subtests: Any) -> None:
    """Verify correct text formatting of tolerances in exception when abs_tol is also provided."""
    rule = CloseTo(10.0, rel_tol=1e-9, abs_tol=0.5)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(11.0, Kwargs(value_name="weight")),
        exception_type=ValidationError,
        label="weight",
        value=11.0,
        error_name="RULES_CLOSE_TO_ERROR",
        expected="value close to 10.0",
        problem="Value 11.0 is not close to 10.0 (tolerance: rel=1e-09, abs=0.5).",
        how_to_fix="Provide a value approximately equal to 10.0.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_close_to_type_error_exception(subtests: Any) -> None:
    """Verify that passing a non-numeric value raises an exception wrapped in TypeError."""
    rule = CloseTo(3.14)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("3.14", Kwargs(value_name="pi_val")),
        exception_type=ValidationError,
        label="pi_val",
        value="3.14",
        error_name="RULES_CLOSE_TO_ERROR",
        expected="value close to 3.14",
        problem="Value '3.14' of type 'str' is not a primitive number.",
        how_to_fix="Provide a primitive numeric value (int or float).",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_close_to_math_pi_example() -> None:
    """Verify functionality with known constants like math.pi."""
    rule = CloseTo(math.pi, rel_tol=1e-3)

    assert rule.is_valid(3.14159) is True
    assert rule.is_valid(3.14) is True
    assert rule.is_valid(3.1) is False


def test_close_to_absolute_tolerance_only() -> None:
    """Verify functionality when using absolute tolerance boundary exclusively."""
    rule = CloseTo(0.0, rel_tol=0.0, abs_tol=0.01)

    assert rule.is_valid(0.005) is True
    assert rule.is_valid(-0.008) is True
    assert rule.is_valid(0.02) is False


def test_close_to_describe() -> None:
    """Verify the description phrase built from target parameter."""
    assert CloseTo(10.0).describe() == "close to 10.0"
    assert CloseTo(3.14).describe() == "close to 3.14"


@pytest.mark.parametrize("param", ["target", "rel_tol", "abs_tol"])
def test_close_to_nan_parameter_raises(param: str) -> None:
    """A NaN target or tolerance is rejected when the rule is built."""
    params = {"target": 1.0, param: float("nan")}

    with pytest.raises(ParamError) as info:
        CloseTo(**params)

    assert info.value.error_name == "RULES_NAN_BOUND_ERROR"


@pytest.mark.parametrize("param", ["rel_tol", "abs_tol"])
def test_close_to_negative_tolerance_raises(param: str) -> None:
    with pytest.raises(ParamError) as info:
        CloseTo(1.0, **{param: -1})

    assert info.value.error_name == "RULES_NEGATIVE_TOLERANCE_ERROR"


@pytest.mark.parametrize("value", [10**400, -(10**400)])
def test_close_to_huge_int_is_rejected(value: int) -> None:
    """An int too large for a float fails the rule without leaking OverflowError."""
    rule = CloseTo(1.0)

    assert not rule.is_valid(value)
    assert rule.build_exception(value).error_name == "RULES_CLOSE_TO_ERROR"


@pytest.mark.parametrize("param", ["target", "rel_tol", "abs_tol"])
def test_close_to_oversized_parameter_raises(param: str) -> None:
    params = {"target": 1.0, param: 10**400}

    with pytest.raises(ParamError) as info:
        CloseTo(**params)

    assert info.value.error_name == "RULES_PARAM_TOO_LARGE_ERROR"
