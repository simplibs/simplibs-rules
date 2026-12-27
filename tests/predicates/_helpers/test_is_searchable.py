"""Tests for the is_searchable helper."""

from decimal import Decimal

from simplibs.rules.predicates._helpers import is_searchable


def test_is_searchable() -> None:
    assert is_searchable("abc", "a") is True
    assert is_searchable([1], 2) is True
    assert is_searchable([Decimal("sNaN")], 1) is True
    assert is_searchable("abc", 1) is False
