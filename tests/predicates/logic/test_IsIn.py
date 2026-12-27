"""Tests for the IsIn rule."""

from decimal import Decimal
from typing import Any
import pytest

from simplibs.exception.testing import assert_exception_function, Kwargs
from simplibs.rules.testing import assert_rule_contract
from simplibs.exception import ParamError, ValidationError
from simplibs.rules.predicates.logic import IsIn
from simplibs.rules.exceptions import SimplibsRulesError


def test_is_in_contract(subtests: Any) -> None:
    """Verify the complete contract of the IsIn rule (non-strict mode)."""
    options = [1, 2, "admin", None]
    rule = IsIn(options)

    assert_rule_contract(
        subtests,
        rule=rule,
        valid_values=[1, 2, "admin", None],
        invalid_values=[3, "user", [1]],  # [1] triggers unhashable fallback/invalid test
        expected_description="one of [1, 2, 'admin', None]",
        rule_factory=IsIn,
        invalid_init_params=[
            ((123,), {}),       # Scalar is not a container -> ParamError
            (("string",), {}),  # String is not an allowed container -> ParamError
            ((None,), {}),      # None is not a container -> ParamError
        ],
        deep_check=True,
        verbose=False,
    )


def test_is_in_strict_mode(subtests: Any) -> None:
    """Verify strict type enforcement for bool vs int distinction."""
    options = [1, 0]

    non_strict_rule = IsIn(options, strict=False)
    strict_rule = IsIn(options, strict=True)

    with subtests.test("Non-strict allows True for 1 and False for 0"):
        assert non_strict_rule.is_valid(1) is True
        assert non_strict_rule.is_valid(True) is True
        assert non_strict_rule.is_valid(0) is True
        assert non_strict_rule.is_valid(False) is True

    with subtests.test("Strict mode rejects True for 1 and False for 0"):
        assert strict_rule.is_valid(1) is True
        assert strict_rule.is_valid(0) is True
        assert strict_rule.is_valid(True) is False
        assert strict_rule.is_valid(False) is False

    with subtests.test("Strict mode works for bool option containers"):
        bool_strict_rule = IsIn([True], strict=True)
        assert bool_strict_rule.is_valid(True) is True
        assert bool_strict_rule.is_valid(1) is False


def test_is_in_exception_value_missing(subtests: Any) -> None:
    """Verify diagnosis (ValueError) when value is missing from collection."""
    options = ["draft", "published"]
    rule = IsIn(options)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=("archived", Kwargs(value_name="status")),
        exception_type=ValidationError,
        label="status",
        value="archived",
        error_name="RULES_IS_IN_ERROR",
        expected="one of ['draft', 'published']",
        problem="Value 'archived' is not one of ['draft', 'published'].",
        how_to_fix="Provide a value contained in ['draft', 'published'].",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_is_in_exception_unhashable_value(subtests: Any) -> None:
    """Verify diagnosis (TypeError) when value is unhashable against a set."""
    options = {1, 2, 3}
    rule = IsIn(options)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=([1, 2], Kwargs(value_name="payload")),
        exception_type=ValidationError,
        label="payload",
        value=[1, 2],
        error_name="RULES_IS_IN_ERROR",
        expected="one of {1, 2, 3}",
        problem="Value [1, 2] of type 'list' cannot be looked up in container 'set'.",
        how_to_fix="Provide a hashable value (e.g. tuple instead of list) or a compatible container.",
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )


def test_is_in_large_container_truncation(subtests: Any) -> None:
    """Verify representation truncation for large containers (>60 characters)."""
    large_list = list(range(100))
    rule = IsIn(large_list)

    assert_exception_function(
        subtests,
        func=rule.validate,
        invalid_params=(999, Kwargs(value_name="id")),
        exception_type=ValidationError,
        label="id",
        value=999,
        error_name="RULES_IS_IN_ERROR",
        expected="one of list(size=100)",
        problem="Value 999 is not one of list(size=100).",
        how_to_fix="Provide a value contained in list(size=100).",
        exception=(SimplibsRulesError, ValueError),
        verbose=False,
    )


def test_is_in_describe() -> None:
    """Verify the description phrase for collection memberships."""
    assert IsIn(["a", "b"]).describe() == "one of ['a', 'b']"
    assert IsIn(list(range(100))).describe() == "one of list(size=100)"

@pytest.mark.parametrize("options", [[], (), set(), frozenset(), {}])
def test_is_in_rejects_empty_options(options: Any) -> None:
    """A rule that could accept nothing is refused when it is built."""
    with pytest.raises(ParamError) as info:
        IsIn(options)

    assert info.value.error_name == "RULES_IS_IN_EMPTY_OPTIONS_ERROR"


def test_is_in_signaling_nan_value_is_rejected() -> None:
    """A signaling NaN fails the rule without leaking InvalidOperation."""
    rule = IsIn((1, 2))

    assert not rule.is_valid(Decimal("sNaN"))
    assert rule.build_exception(Decimal("sNaN")).error_name == "RULES_IS_IN_ERROR"


def test_is_in_value_refused_by_container() -> None:
    """-1 in a bytearray raises ValueError; it is simply not contained."""
    assert IsIn(bytearray(b"ab")).is_valid(-1) is False
