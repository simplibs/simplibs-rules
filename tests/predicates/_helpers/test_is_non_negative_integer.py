"""Tests for the is_non_negative_integer helper."""

from typing import Any
import pytest

from simplibs.rules.predicates._helpers import is_non_negative_integer


@pytest.mark.parametrize("value", [0, 1, 5, 10**9])
def test_is_non_negative_integer_accepts_zero_and_up(value: Any) -> None:
    """Verify zero and positive ints are accepted."""
    assert is_non_negative_integer(value) is True


@pytest.mark.parametrize("value", [-1, True, False, 1.0, "1", None, [1]])
def test_is_non_negative_integer_rejects_everything_else(value: Any) -> None:
    """Verify negatives, bools, floats and non-numbers are rejected."""
    assert is_non_negative_integer(value) is False
