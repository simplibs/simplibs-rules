from typing import Any


def safe_str(value: Any) -> str:
    """Return str(value), or a short marker when str() itself fails."""

    # 1. The normal case
    try:
        return str(value)

    # 2. The marker has the same wording as the one in simplibs-exception cards
    except Exception as error:
        return f"<str() of {type(value).__name__} failed: {type(error).__name__}>"


_DESIGN_NOTES = """
# safe_str — str() That Never Raises

## Purpose
The `str()` companion of `safe_repr`, for texts that show a number or an
exception message without quotes.
"""
