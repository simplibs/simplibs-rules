"""Tests for the ForEach container rule."""

from typing import Any
import pytest

# Testing tools
from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract

# Exceptions
from simplibs.exception import ValidationError

# Rules
from simplibs.rules.containers import AllOf, AnyOf, Compose, ForEach
from simplibs.rules.predicates.numeric import IsInteger
from simplibs.rules.predicates.comparisons import GreaterThan
from simplibs.rules.predicates.introspection import IsReiterable
from simplibs.rules.exceptions import SimplibsRulesError


# ==============================================================================
# 1. MASTER CONTRACT TEST
# ==============================================================================

def test_for_each_contract(subtests: Any) -> None:
    """Verify the complete contract of ForEach using the master orchestrator."""
    # All elements in collections must be integers > 0
    rule = ForEach(GreaterThan(0))

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[
            [1, 2, 3],
            (10, 20),
            {5},
            range(1, 5),
            [],  # Empty collection is trivially valid (all() returns True)
        ],
        invalid_values=[
            [1, -2, 3],      # Second element violates rule (<= 0)
            [1, "text", 3],  # Second element violates comparison
            123,             # Non-iterable value
            None,            # Non-iterable value
        ],
        rule_factory=ForEach,
        invalid_init_params=[
            (("not_callable",), {}),  # Non-callable rule raises ParamError
            ((None,), {}),            # None instead of rule raises ParamError
        ],
        deep_check=True,
        check_value=False,  # ForEach delegates to collection elements -> exc.value is failed item, not whole collection
        verbose=False,
    )


# ==============================================================================
# 2. DIAGNOSTIC CARD TEST & INDEXING
# ==============================================================================

def test_for_each_delegates_to_child_exception_with_index(subtests: Any) -> None:
    """Verify that ForEach propagates exception from failed item with proper index in label."""
    rule = ForEach(IsInteger())

    # Element at index 2 ("bad") fails on IsInteger
    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=([10, 20, "bad", 40], Kwargs(value_name="items")),
        exception_type=ValidationError,
        label="items[2]",
        value="bad",
        expected="integer",
        verbose=False,
    )


def test_for_each_non_iterable_value_delegates_to_is_iterable(subtests: Any) -> None:
    """Verify that non-iterable values delegate exception construction to IsIterable()."""
    rule = ForEach(IsInteger())

    # Number 123 is non-iterable -> fails on IsIterable contract
    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(123, Kwargs(value_name="payload")),
        exception_type=ValidationError,
        label="payload",
        value=123,
        error_name="RULES_IS_ITERABLE_ERROR",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


# ==============================================================================
# 3. EDGE CASES & BEHAVIOR
# ==============================================================================

def test_for_each_with_plain_callable_predicate() -> None:
    """Verify functionality with a plain function / lambda expression instead of a Rule instance."""
    rule = ForEach(lambda x: isinstance(x, str) and x.startswith("a"))

    assert rule.is_valid(["apple", "avocado"]) is True
    assert rule.is_valid(["apple", "banana"]) is False


def test_for_each_unreachable_fallback() -> None:
    """Verify fallback exception (RULES_FOR_EACH_UNREACHABLE_ERROR) when build_exception is called directly unexpectedly."""
    rule = ForEach(IsInteger())

    # Manually calling build_exception with a valid collection where no item fails:
    exc = rule.build_exception([1, 2, 3], value_name="valid_list")

    assert isinstance(exc, ValidationError)
    assert exc.error_name == "RULES_FOR_EACH_UNREACHABLE_ERROR"
    assert exc.exception == (SimplibsRulesError, RuntimeError)


# ==============================================================================
# 4. DESCRIPTION TEST
# ==============================================================================

def is_a(value: Any) -> bool:
    return True


def is_b(value: Any) -> bool:
    return True


def is_c(value: Any) -> bool:
    return True


def test_for_each_describe(subtests: Any) -> None:
    """Verify that ForEach describes itself as 'each <rule>', parenthesizing compound operands."""

    with subtests.test("simple operand"):
        assert ForEach(is_a).describe() == "each is_a"

    with subtests.test("AnyOf operand is parenthesized"):
        assert ForEach(AnyOf(is_a, is_b)).describe() == "each (is_a | is_b)"

    with subtests.test("AllOf operand is parenthesized"):
        assert ForEach(AllOf(is_a, is_b)).describe() == "each (is_a & is_b)"

    with subtests.test("Compose operand is parenthesized"):
        assert ForEach(Compose(str.strip, is_a)).describe() == "each (after strip: is_a)"


def test_for_each_consumes_a_one_shot_iterator() -> None:
    """Document the behavior: ForEach walks the value, so a generator is exhausted afterwards.

    This is why Iterable[T] puts IsReiterable in front of ForEach (see build_elements_rule).
    """
    rule = ForEach(IsInteger())
    generator = (x for x in range(3))

    assert rule.is_valid(generator) is True
    assert list(generator) == []


def test_for_each_behind_is_reiterable_guard_leaves_iterators_untouched() -> None:
    """Verify the guard pattern: IsReiterable & ForEach rejects an iterator before it is walked."""
    rule = AllOf(IsReiterable(), ForEach(IsInteger()))
    generator = (x for x in range(3))

    assert rule.is_valid(generator) is False
    assert list(generator) == [0, 1, 2]

    assert rule.is_valid([1, 2, 3]) is True
    assert rule.is_valid([1, "2"]) is False


def test_for_each_consumed_iterator_reports_what_happened() -> None:
    """Verify a failing one-shot iterator gets a clear card, not the 'unreachable' one.

    is_valid consumes the iterator, so build_exception cannot find the failing item.
    """
    rule = ForEach(IsInteger())
    iterator = iter([1, "a", 3])

    assert rule.is_valid(iterator) is False

    exc = rule.build_exception(iterator, value_name="values")

    assert isinstance(exc, ValidationError)
    assert exc.error_name == "RULES_FOR_EACH_CONSUMED_ITERATOR_ERROR"
    assert exc.exception == (SimplibsRulesError, TypeError)
    assert exc.label == "values"
    assert "one-shot iterator" in str(exc.problem)


def test_for_each_reiterable_value_still_names_the_failing_item() -> None:
    """Verify containers (not iterators) keep the exact index-labelled card."""
    rule = ForEach(IsInteger())

    exc = rule.build_exception([1, "a", 3], value_name="values")

    assert exc.error_name != "RULES_FOR_EACH_CONSUMED_ITERATOR_ERROR"
    assert exc.label == "values[1]"
    assert exc.value == "a"
