"""Tests for the HasKey collection rule."""

from decimal import Decimal
from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ValidationError
from simplibs.rules.predicates.collections import HasKey
from simplibs.rules.exceptions import SimplibsRulesError


# ==============================================================================
# 1. CONTRACT TEST (Master Contract)
# ==============================================================================

def test_has_key_contract(subtests: Any) -> None:
    """Verify the complete contract of HasKey rule using master orchestrator."""
    rule = HasKey("id")

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[
            {"id": 123, "name": "Alice"},
            {"id": None},
            ["id", "other"],
            "identity",
        ],
        invalid_values=[
            {"username": "bob"},
            {},
            ["name", "other"],
            123,
            None,
        ],
        expected_description="mapping with key 'id'",
        rule_factory=HasKey,
        deep_check=True,
        verbose=False,
    )


# ==============================================================================
# 2. DETAILED DIAGNOSTIC CARD TEST
# ==============================================================================

def test_has_key_missing_key_exception(subtests: Any) -> None:
    """Verify diagnosis (KeyError) when dictionary/collection is missing the required key."""
    rule = HasKey("email")

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=({"username": "john_doe"}, Kwargs(value_name="user")),
        exception_type=ValidationError,
        label="user",
        value={"username": "john_doe"},
        error_name="RULES_HAS_KEY_ERROR",
        expected="mapping with key 'email'",
        problem="Value does not have key 'email'.",
        how_to_fix="Provide a mapping containing key 'email'.",
        exception=(SimplibsRulesError, KeyError),
        verbose=False,
    )


def test_has_key_unsupported_lookup_exception(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when object does not support the membership operator ('in')."""
    rule = HasKey("id")

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(100, Kwargs(value_name="data")),
        exception_type=ValidationError,
        label="data",
        value=100,
        error_name="RULES_HAS_KEY_ERROR",
        expected="mapping with key 'id'",
        problem="Value 100 of type 'int' does not support key lookup.",
        how_to_fix="Provide a mapping or container that supports the 'in' operator.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


# ==============================================================================
# 3. SPECIFIC EDGE CASES & NORMAL CLUSTERING
# ==============================================================================

def test_has_key_with_non_string_keys() -> None:
    """Verify functionality for non-string keys (int, tuple, etc.)."""
    rule_int = HasKey(42)
    assert rule_int.is_valid({42: "answer"}) is True
    assert rule_int.is_valid({1: "one"}) is False

    rule_tuple = HasKey((1, 2))
    assert rule_tuple.is_valid({(1, 2): "coordinates"}) is True


def test_has_key_describe() -> None:
    """Verify the description phrase."""
    assert HasKey("id").describe() == "mapping with key 'id'"


@pytest.mark.parametrize("value", ["abc", b"abc", [Decimal("sNaN")]])
def test_has_key_unsearchable_value_is_rejected(value: object) -> None:
    """A value that cannot be searched fails the rule without leaking an error."""
    rule = HasKey(1)

    assert not rule.is_valid(value)
    assert rule.build_exception(value).error_name == "RULES_HAS_KEY_ERROR"


def test_has_key_item_refused_by_bytes() -> None:
    rule = HasKey(300)

    assert not rule.is_valid(b"abc")
    assert rule.build_exception(b"abc").error_name == "RULES_HAS_KEY_ERROR"
