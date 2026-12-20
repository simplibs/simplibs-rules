from .format_annotation import format_annotation
from .is_validating_metadata import is_validating_metadata


_DESIGN_NOTES = """
# Typing Helpers Sub-Package

## Purpose
Shared helpers used internally by the typing package. They are not part of
the public surface (the folder starts with an underscore, so nothing here is
re-exported by `predicates/typing/__init__.py`).

## Internal Components Registry

| Component           | Type     | Description                                                                          |
| :------------------ | :------- | :----------------------------------------------------------------------------------- |
| `format_annotation` | Function | Returns a compact, readable spelling of an annotation ("list[int]", "int | None"). |
| `is_validating_metadata` | Function | Tells whether an `Annotated` metadata item takes part in validation (Rule or one-argument callable). |
| `_format_plain`     | Function | Spells an annotation without a typing origin (private, used by `format_annotation`). |
| `_describe_metadata` | Function | Gives the short text of one validating `Annotated` metadata item (private). |
"""
