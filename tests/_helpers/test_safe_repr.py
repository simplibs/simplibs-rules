"""Tests for the safe_repr helper."""

from typing import Any
import pytest

import simplibs.rules as rules
from simplibs.rules._helpers import safe_repr


class Broken:
    def __repr__(self) -> str:
        raise AttributeError("not ready")


def test_safe_repr_matches_repr() -> None:
    assert safe_repr("a") == "'a'"
    assert safe_repr([1, None]) == "[1, None]"


def test_safe_repr_never_raises() -> None:
    assert safe_repr(Broken()) == "<repr() of Broken failed: AttributeError>"
    assert safe_repr(10**5000) == "<repr() of int failed: ValueError>"


@pytest.mark.parametrize("rule", [
    rules.gt(0), rules.equals(1), rules.is_in((1, 2)), rules.has_item(1), rules.is_string,
    rules.for_each(rules.gt(0)), rules.all_of(rules.is_string, rules.not_empty),
])
@pytest.mark.parametrize("value", [Broken(), [Broken()], -(10**5000)], ids=["broken", "nested", "huge"])
def test_failure_card_survives_a_failing_repr(rule: Any, value: Any) -> None:
    """A value that cannot be printed still gets an ordinary failure card."""
    assert not rule.is_valid(value)
    assert str(rule.build_exception(value, "x"))


@pytest.mark.parametrize("factory", [rules.gt, rules.equals, rules.has_item, rules.divisible_by])
def test_description_survives_a_huge_parameter(factory: Any) -> None:
    assert "failed" in factory(10**5000).describe()
