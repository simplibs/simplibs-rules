def format_type_name(type_: type) -> str:
    """Return the readable name of a class for descriptions and failure cards.

    Args:
        type_: Any class.

    Returns:
        `type_.__name__`, except that `NoneType` reads "None" — the way the
        annotation is written (`x: None`, `int | None`).
    """

    # 1. NoneType reads None, every other class its own name
    return "None" if type_ is type(None) else type_.__name__


_DESIGN_NOTES = """
# format_type_name — Readable Class Name

## Purpose
Names a class the way an annotation spells it: `__name__`, except that
`NoneType` reads "None".

---

## 1. Why a Shared Helper

`IsInstance` and `IsSubclass` both put class names into two places — the
short `describe()` fragment and the longer failure card. `IsInstance` used to
map `NoneType` to "None" only in `describe()`, so a `None` annotation
described itself as "None" but failed with "instance of (NoneType)". One
helper keeps the description and the card in step, in both rules.
"""
