"""Tests for the Compose container rule."""

from typing import Any
import pytest

# Testing tools and Kwargs wrapper
from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract

# Exceptions
from simplibs.exception import ValidationError

# Rules
from simplibs.rules.containers import AnyOf, Compose
from simplibs.rules.predicates.comparisons import GreaterThan
from simplibs.rules.exceptions import SimplibsRulesError


# ==============================================================================
# 1. MASTER CONTRACT TEST
# ==============================================================================

def test_compose_contract(subtests: Any) -> None:
    """Verify the complete contract of Compose using the master orchestrator."""
    # Transforms string to int (int("10")) and then verifies that int is > 0
    rule = Compose(int, GreaterThan(0))

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=["10", "42", 5],               # Transformation succeeds and value is > 0
        invalid_values=["-5", "invalid", None],     # Either int() fails or value is <= 0
        rule_factory=Compose,
        invalid_init_params=[
            (("not_callable", GreaterThan(0)), {}),  # Non-callable transformer raises ParamError
            ((int, "not_callable"), {}),             # Non-callable validator raises ParamError
        ],
        deep_check=True,
        check_value=False,  # Compose passes transformed value to exception (int -5 instead of str "-5")
        verbose=False,
    )


# ==============================================================================
# 2. DIAGNOSTIC CARD TEST (Transformation vs Validation)
# ==============================================================================

def test_compose_transformation_failure_exception(subtests: Any) -> None:
    """Verify diagnostic card details when the transformer itself fails (e.g., int('abc'))."""
    rule = Compose(int, GreaterThan(0))

    # Transformer failure int("abc") raises ValueError, wrapped in TypeError by Compose
    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("abc", Kwargs(value_name="raw_input")),
        exception_type=ValidationError,
        error_name="RULES_COMPOSE_TRANSFORM_FAILED_ERROR",
        label="raw_input",
        expected="value compatible with transformer",
        problem="Transformation by",
        how_to_fix="Provide a value that can be transformed",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_compose_delegates_validator_exception(subtests: Any) -> None:
    """Verify that Compose delegates diagnostics to validator after successful transformation."""
    rule = Compose(int, GreaterThan(0))

    # "0" successfully converts to int 0, but GreaterThan(0) fails
    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("0", Kwargs(value_name="score")),
        exception_type=ValidationError,
        label="score",
        expected="greater than 0",
        verbose=False,
    )


# ==============================================================================
# 3. EDGE CASES & TRANSFORMATION BEHAVIOR
# ==============================================================================

def test_compose_custom_lambda_transformer() -> None:
    """Verify functionality with anonymous lambda transformer and data extraction."""
    rule = Compose(len, GreaterThan(2))

    assert rule.is_valid("hello") is True   # len = 5 > 2
    assert rule.is_valid("hi") is False      # len = 2, not > 2
    assert rule.is_valid(12345) is False     # len(12345) raises TypeError -> returns False


# ==============================================================================
# 4. DESCRIPTION TEST
# ==============================================================================

def is_a(value: Any) -> bool:
    return True


def is_b(value: Any) -> bool:
    return True


def is_c(value: Any) -> bool:
    return True


def test_compose_describe(subtests: Any) -> None:
    """Verify that Compose describes itself as 'after <transformer>: <validator>'."""

    with subtests.test("named function transformer"):
        assert Compose(str.strip, is_a).describe() == "after strip: is_a"

    with subtests.test("class transformer"):
        assert Compose(int, is_a).describe() == "after int: is_a"

    with subtests.test("lambda transformer"):
        assert Compose(lambda v: v, is_a).describe() == "after <lambda>: is_a"

    with subtests.test("compound validator needs no parentheses"):
        assert Compose(len, AnyOf(is_a, is_b)).describe() == "after len: is_a | is_b"


# ==============================================================================
# Unreachable fallback
# ==============================================================================

def test_compose_unreachable_fallback() -> None:
    """Verify fallback exception (RULES_COMPOSE_UNREACHABLE_ERROR) when transformation and validation both pass."""
    rule = Compose(len, GreaterThan(0))

    # Manually calling build_exception with a value that passes both steps:
    exc = rule.build_exception("abc", value_name="valid_value", context="checking")

    assert isinstance(exc, ValidationError)
    assert exc.error_name == "RULES_COMPOSE_UNREACHABLE_ERROR"
    assert exc.label == "valid_value"
    assert exc.value == "abc"
    assert exc.context == "checking"
    assert exc.exception == (SimplibsRulesError, RuntimeError)
