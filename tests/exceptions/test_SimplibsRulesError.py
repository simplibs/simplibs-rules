"""Tests for SimplibsRulesError — the origin marker of simplibs-rules."""

import pytest

from simplibs.exception import ParamError, SimpleError, ValidationError
from simplibs.rules import HasLength, IsInteger, build_typing_rule
from simplibs.rules.exceptions import SimplibsRulesError


def test_simplibs_rules_error_is_a_plain_marker() -> None:
    """Verify it inherits only from Exception — no card machinery."""
    assert SimplibsRulesError.__mro__ == (SimplibsRulesError, Exception, BaseException, object)
    assert not issubclass(SimplibsRulesError, SimpleError)


def test_simplibs_rules_error_is_exported_from_the_package_root() -> None:
    """Verify `from simplibs.rules import SimplibsRulesError` is the same class."""
    from simplibs.rules import SimplibsRulesError as from_root

    assert from_root is SimplibsRulesError


def test_a_failed_validation_is_caught_by_the_marker_and_by_its_other_parents() -> None:
    """Verify one raised card is the marker, the card kind and the wrapped builtin at once."""
    with pytest.raises(SimplibsRulesError) as info:
        IsInteger().validate("x")

    exc = info.value
    assert isinstance(exc, ValidationError)
    assert isinstance(exc, SimpleError)
    assert isinstance(exc, TypeError)
    assert exc.exception == (SimplibsRulesError, TypeError)


def test_an_invalid_rule_parameter_is_caught_by_the_marker() -> None:
    """Verify a ParamError from a rule constructor carries the marker too."""
    with pytest.raises(SimplibsRulesError) as info:
        HasLength(length=-1)

    assert isinstance(info.value, ParamError)


def test_an_unsupported_annotation_is_caught_by_the_marker() -> None:
    """Verify the typing layer's ParamError carries the marker (it had no builtin before)."""
    with pytest.raises(SimplibsRulesError) as info:
        build_typing_rule(list[int, str])

    assert isinstance(info.value, ParamError)
    assert isinstance(info.value, TypeError)


def test_error_names_carry_the_library_prefix() -> None:
    """Verify the card headline tells which library raised it."""
    with pytest.raises(SimplibsRulesError) as info:
        IsInteger().validate("x")

    assert info.value.error_name == "RULES_IS_INTEGER_ERROR"
