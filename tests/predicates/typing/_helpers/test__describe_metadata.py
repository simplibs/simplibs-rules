"""Tests for the Annotated metadata formatter."""

import functools

from simplibs.rules.predicates.comparisons import GreaterThan
from simplibs.rules.predicates.typing._helpers._describe_metadata import _describe_metadata


def named(value) -> bool:
    return True


def test_describe_metadata_rule_and_callable() -> None:
    """Verify a Rule describes itself and a function is named."""
    assert _describe_metadata(GreaterThan(0)) == GreaterThan(0).describe()
    assert _describe_metadata(named) == "named"
    assert _describe_metadata(lambda value: True) == "<lambda>"


def test_describe_metadata_callable_without_a_name_falls_back_to_repr() -> None:
    """Verify a callable without __name__ (a partial) is still described."""
    text = _describe_metadata(functools.partial(named))

    assert "partial" in text
