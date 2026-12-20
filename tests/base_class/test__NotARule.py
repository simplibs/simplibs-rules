from typing import Any, Protocol

from simplibs.rules import IsInteger
from simplibs.rules.base_class._NotARule import _NotARule


class FakeAction:
    __not_rule__ = True

    def __call__(self, data: Any) -> Any:
        return data


def test_the_protocol_declares_the_marker_and_the_call() -> None:
    assert Protocol in _NotARule.__mro__
    assert "__not_rule__" in _NotARule.__annotations__
    assert callable(_NotARule.__call__)


def test_an_object_with_the_marker_fits_the_protocol_members() -> None:
    action = FakeAction()

    assert hasattr(action, "__not_rule__")
    assert callable(action)


def test_a_rule_declines_to_combine_with_an_object_carrying_the_marker() -> None:
    rule = IsInteger()
    action = FakeAction()

    assert rule.__or__(action) is NotImplemented
    assert rule.__and__(action) is NotImplemented
    assert rule.__ror__(action) is NotImplemented
    assert rule.__rand__(action) is NotImplemented


def test_a_rule_still_combines_with_a_plain_predicate() -> None:
    combined = IsInteger() | (lambda value: value == "x")

    assert combined.is_valid(1) is True
    assert combined.is_valid("x") is True
    assert combined.is_valid(2.5) is False
