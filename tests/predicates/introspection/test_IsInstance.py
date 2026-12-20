"""Tests for the IsInstance rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.introspection import IsInstance
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_instance_contract(subtests: Any) -> None:
    """Verify the complete contract of the IsInstance rule."""
    rule = IsInstance(int, str)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[123, "text", True],
        invalid_values=[3.14, [1, 2], None, {"a": 1}],
        expected_description="int | str",
        rule_factory=IsInstance,
        invalid_init_params=[
            ((), {}),             # No type in constructor -> ParamError
            ((123,), {}),         # Passed parameter is not a type -> ParamError
            ((int, "str"), {}),   # One parameter is not a type -> ParamError
        ],
        deep_check=True,
        verbose=False,
    )


def test_is_instance_exception(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when value is not an instance of expected type."""
    rule = IsInstance(int, float)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("text", Kwargs(value_name="amount")),
        exception_type=ValidationError,
        label="amount",
        value="text",
        error_name="RULES_IS_INSTANCE_ERROR",
        expected="instance of (int, float)",
        problem="Value 'text' is of type 'str', expected instance of (int, float).",
        how_to_fix="Provide an instance of (int, float).",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_is_instance_describe() -> None:
    """Verify the description phrase including NoneType formatting."""
    assert IsInstance(int, str).describe() == "int | str"
    assert IsInstance(int, type(None)).describe() == "int | None"


def test_is_instance_names_none_the_same_in_the_failure_card() -> None:
    """Verify NoneType reads None in the failure card too, as in describe()."""
    rule = IsInstance(type(None))

    exc = rule.build_exception(5, "value")

    assert isinstance(exc, ValidationError)
    assert exc.expected == "instance of (None)"
    assert "NoneType" not in str(exc.problem)
    assert "expected instance of (None)" in str(exc.problem)

    mixed = IsInstance(int, type(None)).build_exception("x", "value")
    assert mixed.expected == "instance of (int, None)"
