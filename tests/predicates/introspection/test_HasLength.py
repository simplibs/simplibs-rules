"""Tests for the HasLength rule."""

from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.introspection import HasLength
from simplibs.rules.exceptions import SimplibsRulesError


def test_has_length_exact_contract(subtests: Any) -> None:
    """Verify the complete contract of HasLength rule for exact length."""
    rule = HasLength(length=3)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["abc", [1, 2, 3], (1, 2, 3), {"a": 1, "b": 2, "c": 3}],
        invalid_values=["ab", "abcd", [], 123, None],
        expected_description="length 3",
        rule_factory=HasLength,
        invalid_init_params=[
            ((), {}),                               # No parameters -> ParamError
            ((3,), {"min_length": 1}),             # Conflict length + min_length -> ParamError
            ((-1,), {}),                            # Negative length -> ParamError
            (("3",), {}),                           # String length -> ParamError
        ],
        deep_check=True,
        verbose=False,
    )


def test_has_length_range_contract(subtests: Any) -> None:
    """Verify the complete contract of HasLength rule for length range."""
    rule = HasLength(min_length=2, max_length=4)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["ab", "abc", "abcd", [1, 2], [1, 2, 3, 4]],
        invalid_values=["a", "abcde", "", 456, None],
        expected_description="length between 2 and 4",
        rule_factory=HasLength,
        invalid_init_params=[
            ((), {"min_length": 5, "max_length": 2}),  # Swapped bounds (min > max) -> ParamError
            ((), {"min_length": -1}),                  # Negative min_length -> ParamError
            ((), {"max_length": 1.5}),                 # Non-integer max_length -> ParamError
        ],
        deep_check=True,
        verbose=False,
    )


def test_has_length_value_out_of_bounds_exception(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when value has invalid length."""
    rule = HasLength(min_length=3, max_length=5)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("hi", Kwargs(value_name="username")),
        exception_type=ValidationError,
        label="username",
        value="hi",
        error_name="RULES_HAS_LENGTH_ERROR",
        expected="length between 3 and 5",
        problem="Value has length 2, expected length between 3 and 5.",
        how_to_fix="Provide a value with length between 3 and 5.",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_has_length_non_sized_type_exception(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when passed object lacks len()."""
    rule = HasLength(length=10)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(12345, Kwargs(value_name="user_id")),
        exception_type=ValidationError,
        label="user_id",
        value=12345,
        error_name="RULES_HAS_LENGTH_ERROR",
        expected="length 10",
        problem="Value 12345 of type 'int' has no len().",
        how_to_fix="Provide a sized collection (e.g. list, str, tuple) with length 10.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_has_length_boundary_variations() -> None:
    """Verify behavior when using min_length only or max_length only."""
    rule_min = HasLength(min_length=2)
    assert rule_min.is_valid("a") is False
    assert rule_min.is_valid("ab") is True

    rule_max = HasLength(max_length=2)
    assert rule_max.is_valid("ab") is True
    assert rule_max.is_valid("abc") is False


def test_has_length_describe() -> None:
    """Verify the description phrases for various length setups."""
    assert HasLength(length=5).describe() == "length 5"
    assert HasLength(min_length=2, max_length=4).describe() == "length between 2 and 4"
    assert HasLength(min_length=3).describe() == "length at least 3"
    assert HasLength(max_length=10).describe() == "length at most 10"


def test_has_length_huge_range() -> None:
    value = range(10**400)

    assert HasLength(min_length=1).is_valid(value)
    assert not HasLength(max_length=5).is_valid(value)
    assert not HasLength(3).is_valid(value)
    assert HasLength(3).build_exception(value).error_name == "RULES_HAS_LENGTH_ERROR"
