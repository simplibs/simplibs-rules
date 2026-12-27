"""Tests for the is_found helper."""

from decimal import Decimal

from simplibs.rules.predicates._helpers import is_found


def test_is_found() -> None:
    assert is_found([1], 1) is True
    assert is_found([1], 2) is False
    assert is_found([Decimal("sNaN")], 1) is False
