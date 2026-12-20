class SimplibsRulesError(Exception):
    """Marks every exception raised by simplibs-rules.

    It is mixed into each error card the library raises, so a caller can catch
    everything that came from this library with one `except SimplibsRulesError`,
    next to the card's own class (`ParamError` / `ValidationError`) and the
    builtin it wraps (`TypeError` / `ValueError`).
    """


_DESIGN_NOTES = """
# SimplibsRulesError — Origin Marker of simplibs-rules

## Purpose
A tag that says "this exception came from simplibs-rules". It lets a caller
tell the library's exceptions from any other and catch them in one place.

---

## 1. A Marker, Not a Card

It inherits only from `Exception` and has no body. The cards
(`ParamError`, `ValidationError`) already carry all the logic of
`simplibs-exception`, and every one of them is a `SimpleError`, so
`except SimpleError` already catches the whole ecosystem. Inheriting the
card machinery here would pull `__init__`, `__new__`, `__reduce__` and
`__str__` into a class whose only job is to be a label.

---

## 2. Composed Into Every Card

Each card is raised with `exception=(SimplibsRulesError, <builtin>)`, for
example `exception=(SimplibsRulesError, TypeError)`. `simplibs-exception`
composes one class from the card, the marker and the builtin, so one raised
object is at the same time:

* `ParamError` / `ValidationError` — the kind of problem,
* `TypeError` / `ValueError` — Python compatibility for existing `except`,
* `SimplibsRulesError` — the library it came from.

The marker is always the first element of the tuple. A pre-upload check
relies on that rule to find a card that was written without it.
"""
