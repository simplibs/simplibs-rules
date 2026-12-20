"""Tests for the format_type_name helper."""

from typing import Any
import pytest

from simplibs.rules.predicates._helpers import format_type_name


class CustomClass:
    pass


@pytest.mark.parametrize(
    "type_, expected",
    [
        (int, "int"),
        (str, "str"),
        (CustomClass, "CustomClass"),
        (type(None), "None"),
    ],
)
def test_format_type_name(type_: Any, expected: Any) -> None:
    """Verify a class is named by `__name__`, except NoneType which reads None."""
    assert format_type_name(type_) == expected
