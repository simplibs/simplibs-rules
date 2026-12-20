"""Tests for the is_validating_metadata helper."""

from simplibs.rules.predicates.comparisons import GreaterThan
from simplibs.rules.predicates.typing._helpers import is_validating_metadata


def test_is_validating_metadata_accepts_rules_and_one_argument_callables() -> None:
    """Verify a Rule and a callable taking the value are validation metadata."""
    assert is_validating_metadata(GreaterThan(0)) is True
    assert is_validating_metadata(lambda value: value > 0) is True
    assert is_validating_metadata(bool) is True


def test_is_validating_metadata_ignores_everything_else() -> None:
    """Verify strings, plain objects and callables with another signature are not validation."""

    class TwoArguments:
        def __call__(self, first, second) -> bool:
            return True

    assert is_validating_metadata("docstring") is False
    assert is_validating_metadata(42) is False
    assert is_validating_metadata(object()) is False
    assert is_validating_metadata(lambda: True) is False
    assert is_validating_metadata(lambda first, second: True) is False
    assert is_validating_metadata(TwoArguments()) is False
