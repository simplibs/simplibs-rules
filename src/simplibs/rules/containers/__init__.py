from .AllOf import AllOf
from .AnyOf import AnyOf
from .Compose import Compose
from .Described import Described
from .ForEach import ForEach
from .ForEachKey import ForEachKey
from .ForEachValue import ForEachValue
from .NoneOf import NoneOf
from .Not import Not


_DESIGN_NOTES = """
# Container Validation Rules Sub-Package

## Purpose
Composite rules that combine, transform, or otherwise operate on other
rules or callables rather than validating a value directly. These form the
logical/structural layer of the rule system, built on top of the individual
predicate rules.

## Internal Components Registry

| Component | Type  | Description                                                                     |
| :-------- | :---- | :--------------------------------------------------------------------------------|
| `AllOf`    | Class | Value must satisfy every given rule (logical AND).                              |
| `AnyOf`    | Class | Value must satisfy at least one given rule (logical OR).                        |
| `NoneOf`   | Class | Value must satisfy none of the given rules.                                     |
| `Not`      | Class | Inverts the result of a single wrapped rule or predicate.                       |
| `ForEach`  | Class | Applies a rule to every item in an iterable value.                              |
| `ForEachKey` | Class | Applies a rule to every key of a mapping value.                               |
| `ForEachValue` | Class | Applies a rule to every value of a mapping; a failure is named by its key.  |
| `Compose`  | Class | Transforms the value, then validates the transformed result.                    |
| `Described` | Class | Behaves like the wrapped rule, but describes itself with a fixed text.         |
| `_helpers` | Sub-Package | Internal helpers shared by the containers (predicate normalization, labels, descriptions). |
| `_init_validators` | Sub-Package | Internal constructor guards of the containers. |
"""
