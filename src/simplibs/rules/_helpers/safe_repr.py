from typing import Any


def safe_repr(value: Any) -> str:
    """Return repr(value), or a short marker when repr() itself fails."""

    # 1. The normal case
    try:
        return repr(value)

    # 2. The marker has the same wording as the one in simplibs-exception cards
    except Exception as error:
        return f"<repr() of {type(value).__name__} failed: {type(error).__name__}>"


_DESIGN_NOTES = """
# safe_repr — repr() That Never Raises

## Purpose
Rules put values and parameters into descriptions and failure cards. A failing
`repr()` there would replace the validation error with an unrelated one.

---

## 1. When repr() Fails

* A class with a broken `__repr__`.
* An int with more digits than Python converts to text (4300 by default).
* A structure nested too deeply (`RecursionError`).

`BaseException` subclasses such as `KeyboardInterrupt` are not caught.
"""
