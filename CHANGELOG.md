# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [1.2.0] - 2026-12-27

Rules now answer with their own result or error card for unusual input, instead of letting a raw Python
exception through.

### ⚠️ Changed

Some rules that could be built before now raise `ParamError` when they are built. None of them worked correctly.

* A NaN boundary, threshold, target or tolerance (`in_range`, `greater_than`, `greater_or_equal`, `less_than`,
  `less_or_equal`, `close_to`): `RULES_NAN_BOUND_ERROR`. Before, `in_range` silently switched that side of the
  range off (`float` NaN) or raised `decimal.InvalidOperation` (`Decimal` NaN); the other rules rejected
  every value.
* A negative tolerance in `close_to`: `RULES_NEGATIVE_TOLERANCE_ERROR`.
* A target or tolerance too large for a `float` in `close_to`: `RULES_PARAM_TOO_LARGE_ERROR`.
* An unhashable item in the reference of `is_subset_of` and `is_superset_of`:
  `RULES_PARAM_UNHASHABLE_ITEM_ERROR`.

### 🐛 Fixed

* Descriptions and error cards no longer fail when `repr()` of a value or parameter fails (a broken
  `__repr__`, an int with more than 4300 digits). A marker is shown in its place.
* `equals`, `not_equals`, `is_in`, `not_in`, `has_item`, `has_key`, `has_keys`, `is_zero` and `all_unique` let
  `decimal.InvalidOperation` out for a signaling NaN. The value now fails the rule.
* `has_item`, `has_key`, `has_keys` let `TypeError` out when the item cannot be searched for (`1` in `"abc"`).
  The value now fails the rule.
* The same three rules let `ValueError` out when the value refuses the item (`300` in `bytes`).
* `is_in` and `not_in` let `ValueError` out when the container refuses the value (`-1` in a `bytearray`).
* `close_to` let `OverflowError` out for an int too large for a `float`. The value now fails the rule.
* `is_finite` let `OverflowError` out for such an int. It now accepts it, as every `int` is finite.
* `is_empty`, `not_empty` and `has_length` let `OverflowError` out for objects longer than `sys.maxsize`, such as
  `range(10**400)`. `all_unique` no longer builds the items of a `range`.

---

## [1.1.0] - 2026-12-26

### ✨ Added

* `regex(pattern, full_match=True)` requires the whole string to match. The default still searches.

### 🐛 Fixed

* `in_range` accepted `NaN`; it is now rejected with `RULES_IN_RANGE_ERROR`.
* `greater_than`, `greater_or_equal`, `less_than`, `less_or_equal` and `in_range` let `decimal.InvalidOperation`
  out for a `Decimal` NaN. They now reject it with their usual `ValidationError`.

### ⚠️ Changed

* `is_in` with an empty collection raises `ParamError` (`RULES_IS_IN_EMPTY_OPTIONS_ERROR`) when it is
  built. Before, such a rule was created and rejected every value.
* Requires `simplibs-exception>=1.5.0`. The check of the library marker in the tests is done by its
  `assert_exception_origin()`.
* Documented that `int` in an annotation accepts `bool`, unlike `is_integer`.

---

## [1.0.0] - 2026-12-20

### ⚠️ Breaking Changes

* **Every `error_name` now starts with `RULES_`** (96 names), e.g. `IS_INSTANCE_ERROR` →
  `RULES_IS_INSTANCE_ERROR`. The headline of a card now says which library raised it. Two names that
  did not end with `_ERROR` were completed: `INVALID_PREDICATE_TARGET` →
  `RULES_INVALID_PREDICATE_TARGET_ERROR`.
* **Every card carries the library marker.** `exception=` is now `(SimplibsRulesError, <builtin>)`, so
  `card.exception` is that tuple instead of the bare builtin. `except TypeError` / `except ValueError`
  keep working. Four guards that raised a plain `ParamError` (`raise_requires_at_least_one_rule_error`,
  `raise_rule_param_not_callable`, `validate_compose_param_is_callable`,
  `raise_unsupported_annotation_error`) are now also a `TypeError`.
* **Requires `simplibs-exception>=1.3.0`** (tuple form of `exception=`). The unused dependency
  `simplibs-sentinels` was dropped.
* **`Annotated` metadata that is a callable with an unusable signature is ignored** (a zero-argument
  lambda, an object whose `__call__` needs two arguments) instead of making the whole annotation
  unsupported with a `ParamError`.
* **`ForEach` on an already consumed iterator** reports `RULES_FOR_EACH_CONSUMED_ITERATOR_ERROR`
  (`TypeError`) instead of the misleading `FOR_EACH_UNREACHABLE_ERROR` (`RuntimeError`).
* **Internal (not exported):** `is_non_empty_string` was removed (unused), `is_non_negative_integer`
  moved to `predicates/_helpers`, `raise_container_param_not_type_error` was removed (unused),
  `containers/_helpers/validations/` became `_validations/`.

### ✨ Added

* **`SimplibsRulesError`** (`simplibs.rules.exceptions`, also exported from `simplibs.rules`): an empty
  marker inheriting only from `Exception`, mixed into every card. `except SimplibsRulesError` catches
  everything the library raises; the card kind (`ParamError` / `ValidationError`) and the builtin keep
  working beside it.
* **`None` as an annotation.** `build_typing_rule(None)` (and so `IsTyping(None)`) is read as
  `type(None)`, the same annotation `int | None` already contained: `-> None` with a return check,
  `x: None`, `list[None]`, `dict[str, None]`, `tuple[None, int]`, `Annotated[None, ...]` and `type[None]`
  all work. Before, only `type(None)` and `int | None` worked, so the result depended on how the
  annotation was spelled.
* **More supported origins**: `collections.abc.Set`, `MutableSet`, `MutableSequence` and
  `collections.deque` (container + rule per item); `collections.OrderedDict` and `collections.defaultdict`
  (key and value rules); `Iterator`, `Generator`, `AsyncIterator` and `AsyncGenerator` through the new
  `build_iterator_rule`, which checks only the kind of iterator and never its items.

### 🐛 Fixed

* **`tuple[()]` accepted any tuple.** The empty tuple is now `IsInstance(tuple)` + `HasLength(length=0)`;
  the bare `typing.Tuple` still accepts any tuple, and `tuple[()]` keeps its spelling in descriptions.
* **Malformed generics leaked a bare `ValueError` or were silently shortened.** `dict[str]` raised
  `ValueError: not enough values to unpack`, and `list[int, str]` ignored `str`. A wrong number of type
  arguments (`dict`/`Mapping` need two, `list`/`set`/`Iterable`/... one, `type[...]` one) is now an
  unsupported annotation (`ParamError`).
* **Failure card of a `None` annotation said `NoneType`.** `IsInstance` and `IsSubclass` now name `NoneType`
  "None" in the failure card as well as in `describe()` (new shared helper `format_type_name`).
* **`raise_invalid_predicate`** had a Czech docstring and card text and pointed to a non-existing
  `IsGreaterThan`; it is in English now and names `GreaterThan`.

### 🔄 Changed

* **`Described` checks that `text` is a string** (`ParamError`); before it was trusted.
* **`raise_…` functions are typed `NoReturn`** (12 of them were `None`), so type checkers know the code
  after them is unreachable.

### 📋 Improved

* **Aligned with simplibs-guide 0.3.0:** files that held several logics were split
  (`_build_positional_rule`, `_format_plain`, `_describe_metadata`, `is_validating_metadata`);
  cross-folder imports go through the folder; import blocks and anchors follow the guide; notes titles,
  registries and the root notes (Purpose + Registry) are complete; every local import names its circle
  and has a `Local Import` section in the notes; missing numbered steps were added.
* **Tests** for every change above, including `None` at each nesting level and in the failure card,
  and `tests/exceptions/test_SimplibsRulesError.py`. The suite follows the guide: every test function is
  annotated, every testing-tool call passes `verbose=False`, `test_public_api.py` and
  `test_architecture.py` are filled in, the `_NotARule` protocol has its test, and what belongs to no single
  file lives in `tests/integration/`. `tests/test_exception_origin.py` checks, on every test run, that every
  card carries `SimplibsRulesError` first, that the marker inherits only from `Exception`, and that every
  `error_name` is prefixed `RULES_` and ends with `_ERROR`.
* **Documentation:** the main README has the complete table of error names (96) and the `SimplibsRulesError`
  paragraph, the structure tree shows `exceptions/` and `py.typed`, every rule card in `docs/` has a
  `Raises` section with its error names, and the typing READMEs describe `None`, `tuple[()]`, the new origins
  and `build_iterator_rule`.
* **Packaging:** version 1.0.0, `Development Status :: 5 - Production/Stable`, Python 3.14 and
  `Typing :: Typed` classifiers, `fail_under = 100` for coverage.

---

## [0.5.1] - 2026-11-17

### 🐛 Fixed

* **`assert_rule_contract` no longer skips the constructor sweep silently with `deep_check=False`.**
  `invalid_init_params` together with `deep_check=False` was dropped without a word (the `ParamError`
  sweep runs only with `deep_check=True`), so a test looked green while checking nothing. It now fails
  with `AssertionError`, as the check for `invalid_init_params` without `rule_factory` already did.
* **Failure messages in `assert_rule_build_exception` and `assert_rule_validate`**: the checks of
  `expected`, `problem` and `how_to_fix`, and the `validate` mode checks, were plain `assert` statements
  without a message. pytest does not rewrite the asserts of an installed package, so they failed with an
  empty text. They now name the field or the mode and the actual value.

### 📋 Improved

* **Tests**: new tests for the `invalid_init_params` + `deep_check=False` guard.

---

## [0.5.0] - 2026-11-08

### ✨ Added

* **`ForEachKey`** and **`ForEachValue`** (`containers`): every key / every value of a mapping
  must satisfy a rule. The mapping itself is walked, so a failing entry can be named by its
  key: `opts['b']` for a value, `opts[key 'zz']` for a key (`['b']` / `[key 'zz']` without a
  `value_name`). Long keys are shortened to 40 characters in the label. Includes the
  `for_each_key` and `for_each_value` shortcuts and the `rule_class` / `rules` / `__all__`
  exports.
* Internal helpers in `containers/_helpers/`: `format_value_label`, `format_key_label` and
  `shorten_repr` — each with its own test.

### 🐛 Fixed

* **A failing entry of a mapping was labelled by its position, not by its key.**
  `dict[K, V]`, `Mapping[K, V]`, `MutableMapping[K, V]`, `typing.Dict` and the like reported
  `opts[1]` for a bad value and `opts[0]` for a bad key, so the label could not tell a key from
  a value and, with `**kwargs: X` in `validate_call`, did not name the parameter. The label is
  now `opts['b']` for the value and `opts[key 'zz']` for the key. It applies to `IsTyping`,
  `build_typing_rule` and everything built on them.
* `"is_typing"` was listed twice in `__all__`.

### 🔄 Changed

* **The text of the label changed** for mapping annotations (see above). Only the label
  differs — the message, `describe()` and the exception types are the same. Code that parses
  the label text will need an update.
* `build_key_value_rule` builds `AllOf(IsInstance, ForEachKey, ForEachValue)` instead of two
  `Compose(..., ForEach(...))` parts. Keys are still checked before values.
* Project tooling: `pytest-cov` in the `dev` extra, coverage configuration and `-rs` in the
  pytest options, a GitHub Actions workflow that runs the tests, and a tests badge in the README.

### 📋 Improved

* Test suite for the new rules and helpers, for the label of every mapping spelling and for
  nested annotations; a test of the package exports (`__all__`, shortcuts, `rule_class`,
  `rules`). Branch coverage is now measured and the suite reaches 100 %.

### 📚 Documentation

* `README_RULE_CONTAINERS.md` documents `ForEachKey` and `ForEachValue` and points out from
  `ForEach` that a mapping needs them; `README_RULE_TYPING_BUILDERS.md` describes the new
  `build_key_value_rule`; the main README lists both rules and shows the label. `_DESIGN_NOTES`
  of the new files and of `build_key_value_rule` updated.

---

## [0.4.0] - 2026-10-13

### ⚠️ Breaking Changes

* **`Iterable[T]` now rejects one-shot iterators** (generators, `iter(...)`, `map`/`zip`/...
  results, file objects). Previously the item check silently consumed them, so the receiving
  code got an exhausted iterator — and a failing check ended in an internal "unreachable"
  error instead of a real diagnostic. Plain `Iterable` still accepts them.
* **`AllUnique`, `IsSubsetOf` and `IsSupersetOf` reject one-shot iterators** (`TypeError`
  card, same `error_name` as before) instead of consuming them and reporting misleading
  contents.

### ✨ Added

* **`IsReiterable`** (`predicates/introspection`): value must be iterable and not a one-shot
  iterator. Includes the `is_reiterable` shortcut and namespace exports.

### 🐛 Fixed

* `AllUnique`, `IsSubsetOf`, `IsSupersetOf`: a class object (e.g. `list`) is no longer
  treated as iterable (`hasattr(value, "__iter__")` was true for it), which made
  `AllUnique.is_valid` raise instead of returning `False`.

### 🔄 Changed

* `build_typing_rule(Iterable[T])` builds `AllOf(IsInstance, IsReiterable, ForEach)`.

### 📚 Documentation

* Documented `IsReiterable`, the `Iterable[T]` behavior and the one-shot-iterator note on
  `ForEach`.

---

## [0.3.0] - 2026-10-08

### 📋 Improved

#### Rule Descriptions

* **Added `Rule.describe()` as a standard description contract**:
  * Every rule can now provide a concise human-readable description of what it validates.
  * Built-in predicates and container rules now expose consistent descriptions used both by diagnostics and by composed rules.
  * **Added `Described`**, a transparent rule wrapper that preserves the wrapped rule's validation and exception behavior while replacing its description with fixed custom text. This allows decomposed rule trees to retain a meaningful representation of the original expression, such as `list[int]`.
  * Added `describe_rule()` helper with safe fallback handling and optional parenthesization for composed expressions.

#### Typing-Based Rules (`simplibs.rules.predicates.typing`)

* **Improved descriptions of composed typing rules**:
  * Typing annotations are now preserved as readable descriptions when decomposed into individual validation rules.
  * Generic annotations such as `list[int]`, `dict[str, int]`, `tuple[...]`, `Literal[...]`, and `Callable[...]` retain their original annotation-oriented description while being validated through their composed rule tree.
  * `Union` and `Annotated` descriptions are composed from their child rules rather than being wrapped with a redundant outer description.
  * Added annotation formatting support for nested generics, unions, `Literal`, `Callable`, `Annotated`, `NewType`, and other supported annotation forms.
  * Tuple-element validation now preserves the rule and value corresponding to the failing position in the resulting diagnostic.

#### Predicate Rules

* Added consistent `describe()` implementations across built-in checker, numeric, comparison, collection, introspection, and logic predicates.
* Description formatting is now shared with exception diagnostics where appropriate, keeping rule descriptions and error messages consistent.

#### Testing Utilities (`simplibs.rules.testing`)

* **Extended `assert_rule_contract`** with description and `__slots__` validation.
* Added `assert_rule_describe` and `assert_rule_slots` helpers.
* Added validation of `expected_description` and protection against silently skipped constructor validation when `invalid_init_params` is supplied without a `rule_factory`.
* Expanded contract tests to cover description failures, invalid descriptions, slot requirements, and optional slot checking.

### 🔄 Changed

* `Annotated` callable validation now uses `UserRule`, providing consistent callable validation and failure handling.
* Tuple typing builders now use composed rules for positional validation, producing diagnostics for the individual tuple element rather than the complete tuple.
* `build_typing_rule()` may now return a `Described` wrapper for supported structured annotations instead of the underlying container rule directly.

### 📚 Documentation

* Updated rule, container, predicate, typing, and testing documentation to describe the new `describe()` contract and resulting diagnostic behavior.
* Added description references and examples throughout the relevant README files.
* Corrected several existing documentation inconsistencies and outdated examples.

---

## [0.2.2] - 2026-09-24

### 📋 Improved

#### Testing Utils (`simplibs.rules.testing`)

* **Enhanced Contract Assertions for `Sequence` Inputs**:
  * Updated `assert_rule_build_exception` and `assert_rule_contract` to accept index-matched `Sequence` instances (or `Sequence[... | None]`) for both `expected_error_name` and `expected_exception_type`.
  * Enables testing compound rules (such as `AllOf` or `AnyOf`) where different invalid inputs trigger distinct sub-rule error names or exception types.
  * Added runtime sequence length validation with early fail-fast `ValueError` checks to prevent confusing `IndexError` exceptions.
  * Explicitly guarded `str` and `type` objects from being misinterpreted as sequences during parameter resolution.

---

## [0.2.1] - 2026-09-24

### ✨ Added

#### Predicate Rules (`simplibs.rules.predicates.strings`)

* **`IsIdentifier`**: Rule validating whether a string is a valid Python identifier (matching `str.isidentifier()`). Includes `is_identifier` shortcut and namespace exports.
* **`IsPrintable`**: Rule validating whether a string contains only printable characters or is empty (matching `str.isprintable()`). Includes `is_printable` shortcut and namespace exports.
* **`IsWhitespace`**: Rule validating whether a string consists entirely of whitespace characters and is non-empty (matching `str.isspace()`). Includes `is_whitespace` shortcut and namespace exports.

---

## [0.2.0] - 2026-09-23

### 🗑️ Removed & Breaking Changes

* **`raise_invalid` tool (`simplibs.rules.tools.raise_invalid`)**:
  * Moved to the `simplibs-validate` package
    (`simplibs.validate.tools.raise_invalid`).
  * **Reason for change:** Maintaining conceptual purity of the `simplibs-rules`
    package. The `RULES` library strictly serves as a declarative logic module
    focused on defining, composing, and evaluating conditions (`Rule`, predicates,
    and boolean logic). Executing validation responses, code enforcement, and
    direct exception raising belongs in the `simplibs-validate` execution layer.

* **Testing Utils (`simplibs.rules.testing`)**:
  * Removed support for `raise_invalid` from testing tools (removed the
    `assert_rule_raise_invalid` helper and the `check_raise_invalid` parameter
    from the `assert_rule_contract` orchestrator).
  * **Reason for change:** Testing tools in `simplibs-rules` now focus exclusively
    on verifying the `Rule` class contract (`is_valid`, `validate`,
    `build_exception`, `ParamError`). Testing for `raise_invalid` will be available in
    the `simplibs-validate` package.

---

## [0.1.0] - 2026-09-22

### ✨ Added

#### `Rule` — Base Class (`simplibs.rules.base_class`)

* Abstract `is_valid(value)` / `build_exception(value, value_name, context)`
  contract every rule implements
* `validate(...)` — full return-mode interface (`raise` / `True`/`False` /
  value)
* `__call__` — predicate shorthand (`rule(value)`)
* Operator-based composition: `|` (`AnyOf`), `&` (`AllOf`), `~` (`Not`),
  including reflected (`__ror__`/`__rand__`) support for plain callables
  on the left-hand side
* `annotated(type_)` — bridges any `Rule` directly into
  `typing.Annotated[type_, self]`
* `_NotARule` internal wrapper for non-rule fallbacks and legacy predicate
  wrapping

#### Container Rules (`simplibs.rules.containers`)

* `AllOf`, `AnyOf`, `NoneOf` — variadic composition (all/any/none of the
  given rules), with automatic flattening of same-type nested instances
  from operator chaining
* `Not` — single-rule negation
* `ForEach` — per-item validation over an iterable, with per-index failure
  diagnostics
* `Compose` — transform-then-validate, for normalize-before-check patterns

#### Predicate Rules (`simplibs.rules.predicates`)

* **Arithmetic**: `CloseTo`, `DivisibleBy`, `HasRemainder`
* **Checkers**: `IsNone`, `IsTrue`, `IsFalse` (identity-based), `IsEmpty`,
  `NotEmpty`
* **Collections**: `AllUnique`, `HasItem`, `HasKey`, `HasKeys`,
  `IsContainer`, `IsSubsetOf`, `IsSupersetOf`
* **Comparisons**: `Equals`, `NotEquals`, `GreaterThan`, `GreaterOrEqual`,
  `LessThan`, `LessOrEqual`, `InRange` (configurable bound inclusivity)
* **Introspection**: `IsInstance`, `IsType`, `IsSubclass`, `IsDataclass`,
  `IsCallable`, `IsHashable`, `IsIterable`, `HasAttribute`, `HasLength`
* **Logic**: `Is`, `IsNot` (identity), `IsIn`, `NotIn` (membership, with
  optional `strict` type-exact matching), `UserRule` (wraps an arbitrary
  callable predicate, with constructor-time arity validation)
* **Numeric**: `IsBool`, `IsInteger`, `IsFloat`, `IsDecimal`, `IsNumber`,
  `IsPrimitiveNumber`, `IsZero`, `IsNan`, `IsInfinity`, `IsPi` — booleans
  consistently excluded from every "real number" check
* **Strings**: `IsString`, `Contains`, `IsSubstringOf`, `StartsWith`,
  `EndsWith`, `Regex`, `IsBlank`, `NotBlank`

#### Snake-Case Shortcuts & Namespaces

* Pre-instantiated or class-level snake_case shortcuts for every built-in
  rule (e.g. `is_integer`, `greater_than`, `regex`), fully interchangeable
  with and composable alongside the class form

#### Operational Helpers (`simplibs.rules.tools`)

* `raise_invalid(value, rule, *, value_name=None, context=None)` — direct
  exception-raising helper that bypasses rule evaluation when application
  control flow guards have already detected an inline failure condition
  (relocated here from `simplibs-validate` during testing, once it became
  clear it only ever needs a `Rule`/callable and a value — no dependency
  on anything `simplibs-validate` adds on top)

#### Annotation-Driven Rules (`simplibs.rules.predicates.typing`)

* `IsTyping(annotation)` — recursively decomposes an arbitrary type
  annotation into a composed `Rule` tree, built once at construction
* `build_typing_rule(annotation)` — recursive dispatcher underlying `IsTyping`
* `IsAny` — structural counterpart to `typing.Any` within the decomposition
  tree
* Dispatch table (`ORIGIN_TABLE`) and a family of per-process builders
  covering: element collections (`list`/`set`/`frozenset`/`Iterable`/
  `Sequence`/`Collection`), key-value mappings (`dict`/`Mapping`/
  `MutableMapping`), homogeneous and fixed-length tuples, unions
  (`Union`/`X | Y`, including `Optional`), `Literal` (with strict
  type-exact matching), `Type`/`type` (including `Union` and `Any` bases),
  `Callable`, and `Annotated` metadata unpacking
* Support for both modern (`collections.abc`) and legacy (`typing.List`,
  `typing.Dict`, ...) annotation spellings

#### Testing Utilities (`simplibs.rules.testing`)

* `assert_rule_contract` — master facade running the full deterministic
  `Rule` contract battery: `is_valid`/`__call__`, the `validate()` return-mode
  matrix, `build_exception()`'s diagnostic-card contract, plus optional
  constructor validation and consistency checks

#### Documentation

* Full reference documentation for the `Rule` base class, container rules,
  atomic predicate packages, typing decomposition engine, and contract
  testing utilities
* Complete rule quick-reference tables in the main README

#### Dependencies

* `simplibs-exception` — structured exception framework underlying rule
  failure diagnostics
* `simplibs-sentinels` — sentinel values (`UNSET`) for distinguishing unset
  arguments from `None`

---

## Legend

* 🔄 **Changed** — modifications to existing functionality
* ✨ **Added** — new features and components
* 🐛 **Fixed** — bug fixes
* 📋 **Improved** — enhancements to existing features
* ⚠️ **Deprecated** — deprecated functionality (not used yet in this project)
* 🗑️ **Removed** — removed functionality (not used yet in this project)