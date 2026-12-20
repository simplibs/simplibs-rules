"""Tests for the positional tuple builder."""

from simplibs.rules.predicates.typing._builders._build_positional_rule import (
    _build_positional_rule,
)


def test_build_positional_rule_checks_type_length_and_every_position() -> None:
    """Verify tuple type, exact length and each position's own rule."""
    rule = _build_positional_rule((str, int))

    assert rule.is_valid(("a", 1)) is True
    assert rule.is_valid(("a", "b")) is False  # wrong item type at position 1
    assert rule.is_valid((1, 1)) is False      # wrong item type at position 0
    assert rule.is_valid(("a",)) is False      # too short
    assert rule.is_valid(("a", 1, 2)) is False # too long
    assert rule.is_valid(["a", 1]) is False    # not a tuple


def test_build_positional_rule_failure_card_names_the_failing_position() -> None:
    """Verify the card points at the failing item with the item as the value."""
    rule = _build_positional_rule((str, int))

    exc = rule.build_exception(("a", "b"), "pair")

    assert exc.value == "b"
