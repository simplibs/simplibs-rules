"""Tests for the is_nan_value helper."""

from decimal import Decimal
from typing import Any
import pytest

from simplibs.rules.predicates._helpers import is_nan_value


@pytest.mark.parametrize("value", [float("nan"), Decimal("NaN"), Decimal("-NaN"), Decimal("sNaN")])
def test_is_nan_value_true(value: Any) -> None:
    assert is_nan_value(value) is True


@pytest.mark.parametrize("value", [0, 1.5, float("inf"), Decimal("-Infinity"), "nan", None, [1]])
def test_is_nan_value_false(value: Any) -> None:
    assert is_nan_value(value) is False


def test_is_nan_value_ambiguous_comparison_is_false() -> None:
    class Ambiguous:
        def __ne__(self, other: object) -> Any:
            raise ValueError("no single truth value")

    assert is_nan_value(Ambiguous()) is False
