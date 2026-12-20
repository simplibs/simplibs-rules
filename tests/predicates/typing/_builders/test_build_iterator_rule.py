"""Tests for the ITERATOR builder."""

import collections.abc
from typing import Any, AsyncGenerator, AsyncIterator, Generator, Iterator

import pytest

from simplibs.rules.predicates.introspection import IsInstance
from simplibs.rules.predicates.typing._builders.build_iterator_rule import (
    build_iterator_rule,
)


def numbers():
    yield 1
    yield "not an int"


async def async_numbers():
    yield 1


@pytest.mark.parametrize(
    "annotation, origin",
    [
        (Iterator[int], collections.abc.Iterator),
        (Generator[int, None, None], collections.abc.Generator),
        (AsyncIterator[int], collections.abc.AsyncIterator),
        (AsyncGenerator[int, None], collections.abc.AsyncGenerator),
    ],
)
def test_build_iterator_rule_is_an_instance_check_of_the_origin(annotation: Any, origin: Any) -> None:
    """Verify the builder returns IsInstance(origin) and nothing about the items."""
    rule = build_iterator_rule(annotation)

    assert isinstance(rule, IsInstance)
    assert rule.types == (origin,)


def test_build_iterator_rule_checks_the_kind_but_never_consumes_the_value() -> None:
    """Verify a generator passes untouched, and the type argument is not enforced."""
    rule = build_iterator_rule(Generator[int, None, None])
    generator = numbers()

    assert rule.is_valid(generator) is True
    assert next(generator) == 1  # nothing was consumed by the check
    assert rule.is_valid([1, 2]) is False
    assert rule.is_valid(5) is False


def test_build_iterator_rule_async_variants() -> None:
    """Verify async iterators and generators are recognized, sync ones are not."""
    assert build_iterator_rule(AsyncGenerator[int, None]).is_valid(async_numbers()) is True
    assert build_iterator_rule(AsyncIterator[int]).is_valid(iter([1])) is False
