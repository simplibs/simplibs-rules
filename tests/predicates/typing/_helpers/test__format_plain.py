"""Tests for the origin-less annotation formatter."""

from typing import NewType

from simplibs.rules.predicates.comparisons import GreaterThan
from simplibs.rules.predicates.typing._helpers._format_plain import _format_plain


class Custom:
    pass


def test_format_plain_names_classes_rules_and_newtypes() -> None:
    """Verify a class, a Rule instance and a NewType are spelled by name or description."""
    assert _format_plain(int) == "int"
    assert _format_plain(Custom) == "Custom"
    assert _format_plain(GreaterThan(0)) == GreaterThan(0).describe()
    assert _format_plain(NewType("UserId", int)) == "UserId"


def test_format_plain_falls_back_to_repr() -> None:
    """Verify an unrecognized object is spelled by repr(), never an error."""
    assert _format_plain(42) == "42"
