from .SimplibsRulesError import SimplibsRulesError


_DESIGN_NOTES = """
# Exceptions Sub-Package

## Purpose
The exception classes owned by simplibs-rules itself. Today that is the
origin marker mixed into every error card the library raises.

## Internal Components Registry

| Component            | Type  | Description                                                                 |
| :------------------- | :---- | :-------------------------------------------------------------------------- |
| `SimplibsRulesError` | Class | Marker of every exception raised by simplibs-rules (inherits `Exception`).  |
"""
