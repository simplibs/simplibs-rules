# 📏 `simplibs-rules`

[![PyPI](https://img.shields.io/pypi/v/simplibs-rules)](https://pypi.org/project/simplibs-rules/)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](https://github.com/simplibs/simplibs-rules/blob/main/LICENSE)
[![tests](https://github.com/simplibs/simplibs-rules/actions/workflows/tests.yml/badge.svg)](https://github.com/simplibs/simplibs-rules/actions)

**Composable, explicit validation rules — pure predicates, zero transformation.**

A lightweight, high-performance Python library defining atomic, composable validation
rules built on a clean `Rule` abstraction. Rules combine naturally with plain
Python operators (`|`, `&`, `~`), carry structured, human-readable diagnostics
on failure via [`simplibs-exception`](https://pypi.org/project/simplibs-exception/), and — through integrated type
decomposition — understand Python's typing annotations natively.

```python
from simplibs.rules import is_integer, greater_than, IsTyping

# Operator composition
positive_int = is_integer & greater_than(0)

positive_int.is_valid(5)       # -> True
positive_int.is_valid(-5)      # -> False

# Type annotation decomposition
rule = IsTyping(list[int] | None)
rule.is_valid([1, 2, 3])       # -> True
rule.is_valid(["1", "2"])      # -> False
```

> `simplibs-rules` is the foundational rule engine of the ecosystem. If you just want
> to validate values in your own code without composing rules by hand, see
> [`simplibs-validate`](https://pypi.org/project/simplibs-validate/), which builds
> `validate()`, ready-made `validate_*` wrappers, and self-validating decorators on
> top of this library.

---

## 🧭 The Core Philosophy

Most validation approaches force a choice: write ad-hoc `if`/`raise` checks scattered
through your codebase, or adopt heavy data-transformation frameworks.
`simplibs-rules` is a **pure predicate engine**. A `Rule` never transforms or coerces
a value; it only ever answers *"does this value satisfy me?"* and, on failure,
provides structured, precise diagnostic exceptions.

Every rule is a small, composable object. You combine them with plain Python
operators instead of writing nested configuration or custom functions:

```python
is_string & has_length(min_length=3) & not_blank
```

By decoupling rule definitions and evaluation logic from validation
invocation wrappers, `simplibs-rules` serves as the foundational rule engine
for higher-level validation tools — such as [`simplibs-validate`](https://pypi.org/project/simplibs-validate/)
(the `validate()` entry point, ready-made wrappers, self-validating decorators) and the
upcoming `simplibs-types` (reusable, named validated types built on `Rule`).

---

## 📦 Installation

```bash
pip install simplibs-rules
```

Requires Python 3.11+. The only dependency is [`simplibs-exception`](https://pypi.org/project/simplibs-exception/)
(version 1.5.0 or newer), which provides the structured error cards every rule raises.

---

## 🚀 Quick Start in 60 Seconds

### Level 1: Evaluating rules directly

```python
from simplibs.rules import is_integer, greater_than

rule = is_integer & greater_than(0)

rule.is_valid(5)      # -> True
rule.is_valid(-5)     # -> False

# Raising structured exceptions
if not rule.is_valid(-5):
    raise rule.build_exception(-5, value_name="age")
```

### Level 2: Rule execution with return options

```python
rule = is_integer & greater_than(0)

rule.validate(5)                          # -> True
rule.validate(5, return_value=True)       # -> 5
rule.validate(-5, return_bool=True)       # -> False
rule.validate(-5)                         # -> raises ValidationError
```

### Level 3: Annotation-driven rules

```python
from simplibs.rules import IsTyping, build_typing_rule

# Converts complex typing constructs directly into rule trees:
typing_rule = IsTyping(dict[str, int])

typing_rule.is_valid({"apples": 5, "oranges": 10})   # -> True
typing_rule.is_valid({"apples": "5"})                # -> False

# A failing entry is named by its key, not by its position:
typing_rule.validate({"apples": "5"}, value_name="stock")   # fails at stock['apples']
```

### Level 4: Readable descriptions

Every rule can say what it requires in a few words, and containers and annotations
compose those texts — so a failure names what was expected instead of class names:

```python
rule = IsTyping(list[int] | set[int] | str)

rule.describe()                              # -> "list[int] | set[int] | str"
(is_integer & greater_than(0)).describe()    # -> "int & > 0"

rule.validate(["a"], value_name="payload")
# Expected: value satisfying at least one of: list[int], set[int], str
```

---

## 🛠️ Architecture & Package Structure

```
src/simplibs/rules/
├── base_class/           ◄── Abstract base class Rule & internal helpers (_NotARule)
│   ├── Rule.py
│   └── _NotARule.py
├── exceptions/           ◄── SimplibsRulesError, the origin marker of every raised error
├── containers/           ◄── Rule combinators (AllOf, AnyOf, Not, NoneOf, ForEach, ForEachKey, ForEachValue, Compose, Described)
├── predicates/           ◄── Single-purpose predicate rules
│   ├── arithmetic/       ◄── CloseTo, DivisibleBy, HasRemainder
│   ├── checkers/         ◄── IsEmpty, NotEmpty, IsNone, IsTrue, IsFalse
│   ├── collections/      ◄── IsContainer, HasItem, HasKey, HasKeys, AllUnique, IsSubsetOf, IsSupersetOf
│   ├── comparisons/      ◄── Equals, NotEquals, GreaterThan, GreaterOrEqual, LessThan, LessOrEqual, InRange
│   ├── introspection/    ◄── IsInstance, IsType, IsSubclass, IsDataclass, IsCallable, IsHashable, IsIterable, IsReiterable, HasAttribute, HasLength
│   ├── logic/            ◄── Is, IsNot, IsIn, NotIn, UserRule
│   ├── numeric/          ◄── IsBool, IsInteger, IsFloat, IsDecimal, IsNumber, IsPrimitiveNumber, IsZero, IsNan, IsInfinity, IsPi, IsEven, IsOdd, IsFinite
│   ├── strings/          ◄── IsString, Contains, IsSubstringOf, StartsWith, EndsWith, Regex, IsBlank, NotBlank, IsAlnum, IsAlpha, IsAscii, IsDigitString, IsLowercase, IsTitlecase, IsUppercase, IsIdentifier, IsPrintable, IsWhitespace
│   └── typing/           ◄── Annotation-driven evaluation (IsAny, IsTyping, build_typing_rule, tools)
├── testing/              ◄── Testing contracts for Rule implementations
│   ├── assert_rule_contract.py
│   └── asserts/          ◄── The granular assertions the contract is built from
└── py.typed              ◄── The package ships its type information
```

---

## 🧩 The `Rule` Class

Every rule in this library inherits from `Rule`. It defines the mandatory
contract (`is_valid`, `build_exception`) and provides full composition
capabilities out of the box.

```python
class Rule(ABC):
    __slots__ = ()

    @abstractmethod
    def is_valid(self, value: Any) -> bool:
        """Return True if the tested value satisfies the rule, otherwise False."""
        raise NotImplementedError

    @abstractmethod
    def build_exception(
        self,
        value: Any,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:
        """Create and return a structured exception describing the validation failure."""
        raise NotImplementedError

    def __call__(self, value: Any) -> bool:
        """Allow using the rule instance directly as a predicate function."""
        return self.is_valid(value)

    def validate(
        self,
        value: Any,
        *,
        value_name: str | None = None,
        context: str | None = None,
        return_bool: bool = False,
        return_value: bool = False,
    ) -> Any:
        """Validate a value against this rule."""
        if self.is_valid(value):
            return value if return_value else True

        if return_bool:
            return False

        raise self.build_exception(value, value_name=value_name, context=context)

    def describe(self) -> str:
        """Return a short, human-readable description of what this rule requires."""
        return type(self).__name__

    def annotated(self, type_: type) -> Any:
        """Wrap this rule as `typing.Annotated[type_, self]` for type hints."""
        return Annotated[type_, self]

    # Operators for logical composition with @overload support for non-rule callables
    @overload
    def __or__(self, other: _NotARule) -> Any: ...
    @overload
    def __or__(self, other: Rule | Callable[[Any], bool]) -> Rule: ...

    @overload
    def __and__(self, other: _NotARule) -> Any: ...
    @overload
    def __and__(self, other: Rule | Callable[[Any], bool]) -> Rule: ...

    def __invert__(self) -> Rule: ...
```

➡️ Full method-by-method reference: [README_RULE_CLASS](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_CLASS.md)

---

## 📖 Rule Quick Reference

Every built-in `Rule` is exposed in two ways: as its **class** (`IsInteger`),
and as a **snake_case shortcut** (`is_integer`) — a pre-instantiated object
for zero-parameter rules, or the class itself for parameterized ones.
Both are fully interchangeable.

### `containers/` — Composing other rules

| Class          | Shortcut         | Description / Parameters                                                              |
|----------------|------------------|---------------------------------------------------------------------------------------|
| `AllOf`        | `all_of`         | Logical AND across multiple rules (`*rules`). Behind `&`.                             |
| `AnyOf`        | `any_of`         | Logical OR across multiple rules (`*rules`). Behind `\|`.                             |
| `Compose`      | `compose`        | Transforms value before checking (`transformer, validator`).                          |
| `ForEach`      | `for_each`       | Validates every item in an iterable (`rule`).                                         |
| `ForEachKey`   | `for_each_key`   | Validates every key of a mapping (`rule`).                                            |
| `ForEachValue` | `for_each_value` | Validates every value of a mapping; a failing one is named by its key (`rule`).       |
| `NoneOf`       | `none_of`        | Value must satisfy none of the given rules (`*rules`).                                |
| `Not`          | `negate`         | Logical NOT for a single rule (`rule`). Behind `~`.                                   |
| `Described`    | -                | Behaves like the wrapped rule, but describes itself with a fixed text (`rule, text`). |

➡️ [README_RULE_CONTAINERS](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_CONTAINERS.md)

### `predicates/` — Atomic predicates

* **`arithmetic/`**: `CloseTo`, `DivisibleBy`, `HasRemainder`  
[README_RULE_PREDICATE_ARITHMETIC](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_PREDICATE_ARITHMETIC.md)

* **`checkers/`**: `IsEmpty`, `NotEmpty`, `IsNone`, `IsTrue`, `IsFalse`  
[README_RULE_PREDICATE_CHECKERS](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_PREDICATE_CHECKERS.md)

* **`collections/`**: `IsContainer`, `HasItem`, `HasKey`, `HasKeys`, `AllUnique`, 
`IsSubsetOf`, `IsSupersetOf`  
[README_RULE_PREDICATE_COLLECTIONS](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_PREDICATE_COLLECTIONS.md)

* **`comparisons/`**: `Equals`, `NotEquals`, `GreaterThan`, `GreaterOrEqual`, 
`LessThan`, `LessOrEqual`, `InRange`  
[README_RULE_PREDICATE_COMPARISONS](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_PREDICATE_COMPARISONS.md)

* **`introspection/`**: `IsInstance`, `IsType`, `IsSubclass`, `IsDataclass`, 
`IsCallable`, `IsHashable`, `IsIterable`, `IsReiterable`, `HasAttribute`, `HasLength`  
[README_RULE_PREDICATE_INTROSPECTION](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_PREDICATE_INTROSPECTION.md)

* **`logic/`**: `Is`, `IsNot`, `IsIn`, `NotIn`, `UserRule`  
[README_RULE_PREDICATE_LOGIC](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_PREDICATE_LOGIC.md)

* **`numeric/`**: `IsBool`, `IsInteger`, `IsFloat`, `IsDecimal`, `IsNumber`, 
`IsPrimitiveNumber`, `IsZero`, `IsNan`, `IsInfinity`, `IsPi`, `IsEven`, `IsOdd`, `IsFinite`  
[README_RULE_PREDICATE_NUMERIC](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_PREDICATE_NUMERIC.md) 

* **`strings/`**: `IsString`, `Contains`, `IsSubstringOf`, `StartsWith`, `EndsWith`, 
`Regex`, `IsBlank`, `NotBlank`, `IsAlnum`, `IsAlpha`, `IsAscii`, `IsDigitString`, 
`IsLowercase`, `IsTitlecase`, `IsUppercase`, `IsIdentifier`, `IsPrintable`, `IsWhitespace`  
[README_RULE_PREDICATE_STRINGS](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_PREDICATE_STRINGS.md)

### `predicates/typing/` — Annotation-driven evaluation

| Class / Function    | Shortcut    | Description                                            |
|----------------------|-------------|----------------------------------------------------------|
| `IsAny`             | `is_any`    | Always passes (`True`). Represents `typing.Any`.       |
| `IsTyping`          | `is_typing` | Recursively converts an annotation into a `Rule` tree. |
| `build_typing_rule` | -           | Functional entry point for annotation decomposition.   |

`IsTyping` recursively decomposes an arbitrary type annotation (`list[int]`, `dict[str,
int] | None`, `Literal[...]`, `Callable[...]`, ...) into a composed `Rule` tree — the
mechanism that also powers `simplibs-validate`'s `validate_call`/`validate_dataclass`.

> **One-shot iterators:** `Iterable[T]` checks the value item by item, which would consume
> a generator, so a generator (or any other one-shot iterator) is **rejected** with a clear
> error instead of being passed on exhausted — see
> [`IsReiterable`](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_PREDICATE_INTROSPECTION.md#isreiterable).
> Plain `Iterable` still accepts generators; use a `list`/`tuple`/`set` (or `Collection[T]`)
> to have items checked.

➡️ [README_RULE_TYPING](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_TYPING.md) — the public `IsTyping`/`build_typing_rule` entry points  
➡️ [README_RULE_TYPING_BUILDERS](https://github.com/simplibs/simplibs-rules/blob/main/docs/rules/README_RULE_TYPING_BUILDERS.md) — the internal per-construct decomposition engine

---

## 🧪 Testing Utilities

`simplibs-rules` includes its own contract testing tools to ensure custom or existing `Rule`
implementations strictly follow all rules and return modes:

assert_rule_contract: Verifies is_valid, direct calling, the validate() matrix and return
modes, exception generation consistency, the describe() text contract and `__slots__`
integrity — plus, optionally, the constructor's `ParamError` guard — for any Rule instance.

➡️ [README_TESTING_ASSERTS_RULE_CONTRACT](https://github.com/simplibs/simplibs-rules/blob/main/docs/testing/README_TESTING_ASSERTS_RULE_CONTRACT.md)

---

## ⚠️ Exceptions

`simplibs-rules` defines one exception of its own: **`SimplibsRulesError`**, an empty marker class that is
mixed into every error the library raises, so `except SimplibsRulesError` catches everything that came
from it. Every error is a structured [`simplibs.exception`](https://pypi.org/project/simplibs-exception/)
card: a `ParamError` when a rule is built wrongly, a `ValidationError` when a value fails a rule. Each wraps
a builtin (`TypeError`, `ValueError`, ...), so a plain `except TypeError` keeps working. All error names
start with `RULES_`.

```python
from simplibs.rules import IsInteger, SimplibsRulesError

try:
    IsInteger().validate("x")
except SimplibsRulesError as error:   # also a ValidationError and a TypeError
    print(error.error_name)           # RULES_IS_INTEGER_ERROR
```

| Error name | Class | Wraps | Raised by | Raised when |
|------------|-------|-------|-----------|-------------|
| `RULES_ALL_OF_UNREACHABLE_ERROR` | `ValidationError` | `RuntimeError` | `AllOf` | `AllOf` finds no failing rule although `is_valid` reported a failure (an internal consistency check). |
| `RULES_ALL_UNIQUE_ERROR` | `ValidationError` | `TypeError` | `AllUnique` | `AllUnique` rejects a value: every item in an iterable value must be unique (no duplicates). |
| `RULES_ANY_OF_ERROR` | `ValidationError` | `ValueError` | `AnyOf` | A value satisfies none of the rules of `AnyOf`. |
| `RULES_ATTRIBUTE_ERROR` | `ValidationError` | `AttributeError` | `HasAttribute` | `HasAttribute` rejects a value: value must have the given attribute. |
| `RULES_BOUNDS_INVERTED_ERROR` | `ParamError` | `ValueError` | `HasLength`, `InRange` | A lower bound is greater than the upper bound. |
| `RULES_CLOSE_TO_ERROR` | `ValidationError` | `TypeError` | `CloseTo` | `CloseTo` rejects a value: numeric value must be close to target within relative/absolute tolerance. |
| `RULES_COMPOSE_PARAM_NOT_CALLABLE_ERROR` | `ParamError` | `TypeError` | `Compose` | A `Compose` transformer or validator is not callable. |
| `RULES_COMPOSE_TRANSFORM_FAILED_ERROR` | `ValidationError` | `TypeError` | `Compose` | The transformer of `Compose` itself raises an exception. |
| `RULES_COMPOSE_UNREACHABLE_ERROR` | `ValidationError` | `RuntimeError` | `Compose` | `Compose` finds neither a failing transformation nor a failing rule although `is_valid` reported a failure (an internal consistency check). |
| `RULES_CONTAINS_ERROR` | `ValidationError` | `TypeError` | `Contains` | `Contains` rejects a value: string value must contain the given substring. |
| `RULES_DIVISIBLE_BY_ERROR` | `ValidationError` | `TypeError` | `DivisibleBy` | `DivisibleBy` rejects a value: value must be evenly divisible by the given divisor. |
| `RULES_ENDS_WITH_ERROR` | `ValidationError` | `TypeError` | `EndsWith` | `EndsWith` rejects a value: string value must end with the given suffix. |
| `RULES_EQUALS_ERROR` | `ValidationError` | `ValueError` | `Equals` | `Equals` rejects a value: value must be strictly equal to the expected target. |
| `RULES_FOR_EACH_CONSUMED_ITERATOR_ERROR` | `ValidationError` | `TypeError` | `ForEach` | `ForEach` fails on a one-shot iterator that validation has already consumed, so the failing item cannot be found. |
| `RULES_FOR_EACH_KEY_UNREACHABLE_ERROR` | `ValidationError` | `RuntimeError` | `ForEachKey` | `ForEachKey` finds no failing key although `is_valid` reported a failure (an internal consistency check). |
| `RULES_FOR_EACH_UNREACHABLE_ERROR` | `ValidationError` | `RuntimeError` | `ForEach` | `ForEach` finds no failing item although `is_valid` reported a failure (an internal consistency check). |
| `RULES_FOR_EACH_VALUE_UNREACHABLE_ERROR` | `ValidationError` | `RuntimeError` | `ForEachValue` | `ForEachValue` finds no failing value although `is_valid` reported a failure (an internal consistency check). |
| `RULES_GREATER_OR_EQUAL_ERROR` | `ValidationError` | `ValueError` | `GreaterOrEqual` | `GreaterOrEqual` rejects a value: value must be greater than or equal to the given threshold. |
| `RULES_GREATER_THAN_ERROR` | `ValidationError` | `ValueError` | `GreaterThan` | `GreaterThan` rejects a value: value must be strictly greater than the given threshold. |
| `RULES_HAS_ITEM_ERROR` | `ValidationError` | `TypeError` | `HasItem` | `HasItem` rejects a value: container value must contain the given item. |
| `RULES_HAS_KEYS_ERROR` | `ValidationError` | `TypeError` | `HasKeys` | `HasKeys` rejects a value: mapping value must contain all of the given keys. |
| `RULES_HAS_KEY_ERROR` | `ValidationError` | `TypeError` | `HasKey` | `HasKey` rejects a value: mapping value must contain the given key. |
| `RULES_HAS_LENGTH_ERROR` | `ValidationError` | `ValueError` | `HasLength` | `HasLength` rejects a value: value's length must equal `length`, or fall within [min_length, max_length]. |
| `RULES_HAS_REMAINDER_ERROR` | `ValidationError` | `TypeError` | `HasRemainder` | `HasRemainder` rejects a value: value must give the specified remainder when divided by divisor. |
| `RULES_INCOMPARABLE_RANGE_BOUNDS_ERROR` | `ParamError` | `TypeError` | `InRange` | The bounds of a range cannot be compared with each other. |
| `RULES_INVALID_PREDICATE_TARGET_ERROR` | `ParamError` | `TypeError` | the containers (internal guard) | An object that should act as a rule is neither a `Rule` nor a callable. |
| `RULES_INVALID_REGEX_PATTERN_ERROR` | `ParamError` | `ValueError` | `Regex` | The pattern is not a valid regular expression. |
| `RULES_IN_RANGE_ERROR` | `ValidationError` | `ValueError` | `InRange` | `InRange` rejects a value: value must fall within the specified numerical or ordinal range. |
| `RULES_IS_ALNUM_ERROR` | `ValidationError` | `TypeError` | `IsAlnum` | `IsAlnum` rejects a value: string value must consist entirely of alphanumeric characters. |
| `RULES_IS_ALPHA_ERROR` | `ValidationError` | `TypeError` | `IsAlpha` | `IsAlpha` rejects a value: string value must consist entirely of alphabetic characters. |
| `RULES_IS_ANY_UNREACHABLE_ERROR` | `ValidationError` | `RuntimeError` | `IsAny` | `IsAny` is asked to build a failure although it never fails (an internal consistency check). |
| `RULES_IS_ASCII_ERROR` | `ValidationError` | `TypeError` | `IsAscii` | `IsAscii` rejects a value: string value must contain only ASCII characters. |
| `RULES_IS_BLANK_ERROR` | `ValidationError` | `TypeError` | `IsBlank` | `IsBlank` rejects a value: string value must be empty or whitespace-only. |
| `RULES_IS_BOOL_ERROR` | `ValidationError` | `TypeError` | `IsBool` | `IsBool` rejects a value: value must be a boolean (True or False). |
| `RULES_IS_CALLABLE_ERROR` | `ValidationError` | `TypeError` | `IsCallable` | `IsCallable` rejects a value: value must be callable. |
| `RULES_IS_CONTAINER_ERROR` | `ValidationError` | `TypeError` | `IsContainer` | `IsContainer` rejects a value: value must be a valid non-string collection/container (e.g. list, tuple, set, dict). |
| `RULES_IS_DATACLASS_ERROR` | `ValidationError` | `TypeError` | `IsDataclass` | `IsDataclass` rejects a value: value must be a dataclass (instance or the class itself). |
| `RULES_IS_DECIMAL_ERROR` | `ValidationError` | `TypeError` | `IsDecimal` | `IsDecimal` rejects a value: value must be a decimal.Decimal. |
| `RULES_IS_DIGIT_STRING_ERROR` | `ValidationError` | `TypeError` | `IsDigitString` | `IsDigitString` rejects a value: string value must consist entirely of digit characters. |
| `RULES_IS_EMPTY_ERROR` | `ValidationError` | `TypeError` | `IsEmpty` | `IsEmpty` rejects a value: value must be empty (falsy length via len()). |
| `RULES_IS_ERROR` | `ValidationError` | `ValueError` | `Is` | `Is` rejects a value: value must be identical to a specific object (identity, not equality). |
| `RULES_IS_EVEN_ERROR` | `ValidationError` | `TypeError` | `IsEven` | `IsEven` rejects a value: value must be an even integer (not bool). |
| `RULES_IS_FALSE_ERROR` | `ValidationError` | `ValueError` | `IsFalse` | `IsFalse` rejects a value: value must be the literal boolean False (not just falsy). |
| `RULES_IS_FINITE_ERROR` | `ValidationError` | `TypeError` | `IsFinite` | `IsFinite` rejects a value: value must be a primitive number (int or float, excluding bool) that is. |
| `RULES_IS_FLOAT_ERROR` | `ValidationError` | `TypeError` | `IsFloat` | `IsFloat` rejects a value: value must be a float. |
| `RULES_IS_HASHABLE_ERROR` | `ValidationError` | `TypeError` | `IsHashable` | `IsHashable` rejects a value: value must be hashable (usable as a dict key / set member). |
| `RULES_IS_IDENTIFIER_ERROR` | `ValidationError` | `TypeError` | `IsIdentifier` | `IsIdentifier` rejects a value: string value must be a valid Python identifier. |
| `RULES_IS_INFINITY_ERROR` | `ValidationError` | `TypeError` | `IsInfinity` | `IsInfinity` rejects a value: value must be positive or negative infinity. |
| `RULES_IS_INSTANCE_ERROR` | `ValidationError` | `TypeError` | `IsInstance` | `IsInstance` rejects a value: value must be an instance of the given type(s). |
| `RULES_IS_INTEGER_ERROR` | `ValidationError` | `TypeError` | `IsInteger` | `IsInteger` rejects a value: value must be an integer (not bool). |
| `RULES_IS_IN_ERROR` | `ValidationError` | `ValueError` | `IsIn` | `IsIn` rejects a value: value must be a member of the given collection. |
| `RULES_IS_ITERABLE_ERROR` | `ValidationError` | `TypeError` | `IsIterable` | `IsIterable` rejects a value: value must be iterable. |
| `RULES_IS_LOWERCASE_ERROR` | `ValidationError` | `TypeError` | `IsLowercase` | `IsLowercase` rejects a value: string value must be entirely lowercase. |
| `RULES_IS_NAN_ERROR` | `ValidationError` | `TypeError` | `IsNan` | `IsNan` rejects a value: value must be a float NaN. |
| `RULES_IS_NONE_ERROR` | `ValidationError` | `ValueError` | `IsNone` | `IsNone` rejects a value: value must be None. |
| `RULES_IS_NOT_ERROR` | `ValidationError` | `ValueError` | `IsNot` | `IsNot` rejects a value: value must NOT be identical to a specific object (identity check). |
| `RULES_IS_NUMBER_ERROR` | `ValidationError` | `TypeError` | `IsNumber` | `IsNumber` rejects a value: value must be a number (int, float, complex, Decimal — booleans excluded). |
| `RULES_IS_ODD_ERROR` | `ValidationError` | `TypeError` | `IsOdd` | `IsOdd` rejects a value: value must be an odd integer (not bool). |
| `RULES_IS_PI_ERROR` | `ValidationError` | `TypeError` | `IsPi` | `IsPi` rejects a value: value must equal math.pi when rounded to `decimal_places` decimals. |
| `RULES_IS_PRIMITIVE_NUMBER_ERROR` | `ValidationError` | `TypeError` | `IsPrimitiveNumber` | `IsPrimitiveNumber` rejects a value: value must be a primitive numeric type (int or float — booleans excluded). |
| `RULES_IS_PRINTABLE_ERROR` | `ValidationError` | `TypeError` | `IsPrintable` | `IsPrintable` rejects a value: string value must consist entirely of printable characters. |
| `RULES_IS_REITERABLE_ERROR` | `ValidationError` | `TypeError` | `IsReiterable` | `IsReiterable` rejects a value: value must be iterable and safe to iterate more than once (not a one-shot iterator). |
| `RULES_IS_STRING_ERROR` | `ValidationError` | `TypeError` | `IsString` | `IsString` rejects a value: value must be a string. |
| `RULES_IS_SUBCLASS_ERROR` | `ValidationError` | `TypeError` | `IsSubclass` | `IsSubclass` rejects a value: value must be a subclass of the given type(s). |
| `RULES_IS_SUBSET_OF_ERROR` | `ValidationError` | `TypeError` | `IsSubsetOf` | `IsSubsetOf` rejects a value: value (as a set) must be a subset of the given reference collection. |
| `RULES_IS_SUBSTRING_OF_ERROR` | `ValidationError` | `TypeError` | `IsSubstringOf` | `IsSubstringOf` rejects a value: string value must be a substring of the target string. |
| `RULES_IS_SUPERSET_OF_ERROR` | `ValidationError` | `TypeError` | `IsSupersetOf` | `IsSupersetOf` rejects a value: value (as a set) must be a superset of the given reference collection. |
| `RULES_IS_TITLECASE_ERROR` | `ValidationError` | `TypeError` | `IsTitlecase` | `IsTitlecase` rejects a value: string value must be title-cased. |
| `RULES_IS_TRUE_ERROR` | `ValidationError` | `ValueError` | `IsTrue` | `IsTrue` rejects a value: value must be the literal boolean True (not just truthy). |
| `RULES_IS_TYPE_ERROR` | `ValidationError` | `TypeError` | `IsType` | `IsType` rejects a value: value must itself be a type (a class object, not an instance). |
| `RULES_IS_UPPERCASE_ERROR` | `ValidationError` | `TypeError` | `IsUppercase` | `IsUppercase` rejects a value: string value must be entirely uppercase. |
| `RULES_IS_WHITESPACE_ERROR` | `ValidationError` | `TypeError` | `IsWhitespace` | `IsWhitespace` rejects a value: string value must consist entirely of whitespace characters. |
| `RULES_IS_ZERO_ERROR` | `ValidationError` | `TypeError` | `IsZero` | `IsZero` rejects a value: numeric value must equal zero. |
| `RULES_LESS_OR_EQUAL_ERROR` | `ValidationError` | `ValueError` | `LessOrEqual` | `LessOrEqual` rejects a value: value must be less than or equal to the given threshold. |
| `RULES_LESS_THAN_ERROR` | `ValidationError` | `ValueError` | `LessThan` | `LessThan` rejects a value: value must be strictly less than the given threshold. |
| `RULES_NONE_OF_ERROR` | `ValidationError` | `ValueError` | `NoneOf` | A value satisfies one of the rules of `NoneOf`. |
| `RULES_NOT_BLANK_ERROR` | `ValidationError` | `TypeError` | `NotBlank` | `NotBlank` rejects a value: string value must contain at least one non-whitespace character. |
| `RULES_NOT_EMPTY_ERROR` | `ValidationError` | `TypeError` | `NotEmpty` | `NotEmpty` rejects a value: value must not be empty (truthy length via len()). |
| `RULES_NOT_EQUALS_ERROR` | `ValidationError` | `ValueError` | `NotEquals` | `NotEquals` rejects a value: value must not be equal (!=) to a specific object. |
| `RULES_NOT_IN_ERROR` | `ValidationError` | `ValueError` | `NotIn` | `NotIn` rejects a value: value must NOT be a member of the given collection. |
| `RULES_NOT_RULE_ERROR` | `ValidationError` | `ValueError` | `Not` | A value satisfies the rule wrapped by `Not`. |
| `RULES_PARAM_CANNOT_BE_ZERO_ERROR` | `ParamError` | `ValueError` | `DivisibleBy`, `HasRemainder` | The divisor is zero. |
| `RULES_PARAM_CONFLICT_ERROR` | `ParamError` | `ValueError` | `HasLength` | `length` is combined with `min_length` or `max_length`. |
| `RULES_PARAM_MISSING_ERROR` | `ParamError` | `ValueError` | `IsSubclass`, `IsInstance`, `HasLength`, `HasKeys` | None of the required parameters was provided. |
| `RULES_PARAM_NOT_CALLABLE_ERROR` | `ParamError` | `ValueError` | `UserRule` | A parameter that must be callable is not. |
| `RULES_PARAM_NOT_CONTAINER_ERROR` | `ParamError` | `TypeError` | `NotIn`, `IsIn`, `IsSupersetOf`, `IsSubsetOf` | A parameter is not a container (a collection that is not a string). |
| `RULES_PARAM_NOT_NON_NEGATIVE_INT_ERROR` | `ParamError` | `TypeError` / `ValueError` | `HasLength`, `IsPi` | A parameter is not an `int` (`TypeError`) or is negative (`ValueError`). |
| `RULES_PARAM_NOT_TYPE_ERROR` | `ParamError` | `TypeError` | several rules and containers | A constructor parameter has the wrong type (not a string, a class, an `int` or a primitive number; for `Described`, a text that is not a string). |
| `RULES_REGEX_ERROR` | `ValidationError` | `TypeError` | `Regex` | `Regex` rejects a value: string value must match the given regular expression pattern. |
| `RULES_REMAINDER_OUT_OF_RANGE_ERROR` | `ParamError` | `ValueError` | `HasRemainder` | The remainder is outside `0 <= remainder < abs(divisor)`. |
| `RULES_REQUIRES_AT_LEAST_ONE_RULE_ERROR` | `ParamError` | `TypeError` | `AnyOf`, `AllOf`, `NoneOf` | The container is created without any rule. |
| `RULES_RULE_PARAM_WRONG_ARITY_ERROR` | `ParamError` | `ValueError` | `UserRule` | The callable cannot accept exactly one positional argument. |
| `RULES_SINGLE_RULE_PARAM_NOT_CALLABLE_ERROR` | `ParamError` | `TypeError` | several rules and containers | The child rule is neither a `Rule` nor a callable. |
| `RULES_STARTS_WITH_ERROR` | `ValidationError` | `TypeError` | `StartsWith` | `StartsWith` rejects a value: string value must start with the given prefix. |
| `RULES_UNSUPPORTED_TYPING_ANNOTATION_ERROR` | `ParamError` | `TypeError` | `IsTyping`, `build_typing_rule` | An annotation cannot be turned into a rule (an unsupported construct or a wrong number of type arguments). |
| `RULES_USER_RULE_ERROR` | `ValidationError` | `ValueError` | `UserRule` | The predicate wrapped by `UserRule` returns a falsy result. |

---

## 🔗 Related libraries

* **[`simplibs-exception`](https://pypi.org/project/simplibs-exception/)** — the structured error cards
  (`ParamError`, `ValidationError`) every rule raises, and the `simplibs.exception.testing` tools the
  test helpers of this library build on.
* **[`simplibs-validate`](https://pypi.org/project/simplibs-validate/)** — the `validate()`
  entry point, ready-made validate_* wrappers, operational tools (raise_invalid, validated_type), 
  and self-validating decorators (validate_call, validate_dataclass) built on top of Rule.
* **`simplibs-types`** — reusable, named validated types (`Annotated[type,
  Rule]` combinations) built on `Rule`, for sharing a single constraint definition across
  many annotations.

---

## ☯️ About simplibs

All libraries in the **simplibs** (Simple Libraries) ecosystem share a common
engineering philosophy:

* **Dyslexia-friendly:**
We actively minimize cognitive load. Code is atomized into small, self-contained units,
files are named directly after the logical task they perform, and explanations describe
*why* something is designed, not just *what* it is.
* **Programmer's Zen:**
Nothing should be missing, and nothing should be superfluous. We value clean execution
paths and robust, understandable code architectures over rushed, messy feature sets.
* **Defensive Style:**
We actively anticipate edge cases and failure modes so that only safe operational paths
remain. Our code is built to degrade gracefully rather than crash unexpectedly.
* **Minimalism:**
Find the most direct path to the goal in as few operational steps as possible without
taking shortcuts on safety, readability, or completeness.
* **Code as Craft:**
Code should be pleasant to look at, readable at a glance, and evoke structural harmony.
We treat software engineering as a precision trade.

---

### 🤝 Contributing & Community

This is an **open-source project** built with love and care. We strongly believe in
community collaboration and welcome any feedback, bug reports, or feature ideas!

* **Want to contribute?** Feel free to open an Issue or submit a Pull Request.
* **Want to get in touch?** If you'd like to discuss the project further, collaborate,
  or just say hello, feel free to open a GitHub Issue or start a Discussion.

---

### 📝 License

This library is released under the **MIT License**. Build great things!

---
