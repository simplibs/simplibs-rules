from typing import Any, Type, Union

import pytest

from simplibs.exception import ParamError
from simplibs.rules.containers import AllOf, AnyOf
from simplibs.rules.predicates.introspection import IsSubclass, IsType
from simplibs.rules.predicates.typing._builders.build_type_rule import build_type_rule


class Base:
    pass


class Derived(Base):
    pass


class Other:
    pass


def test_build_type_rule_bare() -> None:
    """Verify bare Type/type returns pure IsType rule."""
    rule = build_type_rule(Type)

    assert isinstance(rule, IsType)
    assert rule.is_valid(Base) is True
    assert rule.is_valid(int) is True
    assert rule.is_valid(Base()) is False


def test_build_type_rule_any_base() -> None:
    """Verify type[Any] behaves like bare type/Type and returns pure IsType rule."""
    rule = build_type_rule(type[Any])

    assert isinstance(rule, IsType)
    assert rule.is_valid(Base) is True
    assert rule.is_valid(int) is True
    assert rule.is_valid(Base()) is False


def test_build_type_rule_single_class() -> None:
    """Verify type[Base] creates AllOf(IsType, IsSubclass(Base))."""
    rule = build_type_rule(type[Base])

    assert isinstance(rule, AllOf)
    assert len(rule.rules) == 2
    assert isinstance(rule.rules[0], IsType)
    assert isinstance(rule.rules[1], IsSubclass)

    assert rule.is_valid(Base) is True
    assert rule.is_valid(Derived) is True
    assert rule.is_valid(Other) is False


def test_build_type_rule_union_base() -> None:
    """Verify type[Base | Other] creates AllOf(IsType, AnyOf(IsSubclass(Base), IsSubclass(Other)))."""
    rule = build_type_rule(type[Union[Base, Other]])

    assert isinstance(rule, AllOf)
    assert len(rule.rules) == 2
    assert isinstance(rule.rules[0], IsType)
    assert isinstance(rule.rules[1], AnyOf)

    assert rule.is_valid(Base) is True
    assert rule.is_valid(Other) is True
    assert rule.is_valid(int) is False


def test_build_type_rule_unsupported_base_raises() -> None:
    """Verify unsupported type parameters (like generic list[int]) raise ParamError."""
    with pytest.raises(ParamError):
        build_type_rule(type[list[int]])


def test_build_type_rule_union_with_a_non_class_member_raises() -> None:
    """Verify type[A | B] with a member that is not a class (here a forward reference) raises ParamError."""
    with pytest.raises(ParamError):
        build_type_rule(type[Union[int, "Foo"]])


def test_build_type_rule_none_base_is_the_nonetype_class() -> None:
    """Verify type[None] means the NoneType class itself, as a bare None means NoneType elsewhere."""
    rule = build_type_rule(type[None])

    assert rule.is_valid(type(None)) is True
    assert rule.is_valid(int) is False
    assert rule.is_valid(None) is False  # the value None is an instance, not the class


def test_build_type_rule_union_with_none_member() -> None:
    """Verify type[int | None] accepts int and NoneType classes."""
    rule = build_type_rule(type[int | None])

    assert rule.is_valid(int) is True
    assert rule.is_valid(type(None)) is True
    assert rule.is_valid(str) is False


def test_build_type_rule_wrong_number_of_arguments_is_unsupported() -> None:
    """Verify type[int, str] raises ParamError."""
    with pytest.raises(ParamError):
        build_type_rule(type[int, str])
