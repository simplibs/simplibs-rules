"""Tests for the get_length helper."""

import math
import pytest

from simplibs.rules.predicates._helpers import get_length


def test_get_length() -> None:
    assert get_length([1, 2]) == 2
    assert get_length(range(10**400)) == math.inf


def test_get_length_unsized_raises_type_error() -> None:
    with pytest.raises(TypeError):
        get_length(1)
