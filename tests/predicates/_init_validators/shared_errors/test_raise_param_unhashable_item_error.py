from typing import Any
# Test tools
from simplibs.exception.testing import assert_exception_function
# Tested function and exception
from simplibs.exception import ParamError
from simplibs.rules.predicates._init_validators.shared_errors import (
    raise_param_unhashable_item_error,
)
from simplibs.rules.exceptions import SimplibsRulesError


def test_raise_param_unhashable_item_error_contract(subtests: Any) -> None:
    """Verify that raise_param_unhashable_item_error raises ParamError wrapping TypeError."""

    assert_exception_function(
        subtests,
        raise_param_unhashable_item_error,
        invalid_params=("IsSubsetOf", "reference", [[1]]),
        exception_type=ParamError,
        error_name="RULES_PARAM_UNHASHABLE_ITEM_ERROR",
        label="IsSubsetOf.reference",
        expected="a container of hashable items",
        problem="Parameter 'reference' contains an item that cannot be hashed.",
        how_to_fix=(
            "Use only hashable items in 'reference' (e.g. strings, numbers, tuples).",
            "Example: IsSubsetOf([(1, 2), (3, 4)])",
        ),
        exception=(SimplibsRulesError, TypeError),
        verbose=False,
    )
