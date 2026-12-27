"""Tests for the safe_str helper."""

from simplibs.rules._helpers import safe_str


def test_safe_str_matches_str() -> None:
    assert safe_str("a") == "a"
    assert safe_str(5) == "5"


def test_safe_str_never_raises() -> None:
    assert safe_str(10**5000) == "<str() of int failed: ValueError>"
