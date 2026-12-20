import importlib
from pathlib import Path

import pytest

PACKAGE_NAME = "rules"  # the part after `simplibs.`

package = importlib.import_module(f"simplibs.{PACKAGE_NAME}")

# The public names, written out by hand and grouped by what they are.
# Adding or removing one is a decision.
# The base class
BASE_CLASS = {
    "Rule",
}

# The origin marker of every exception
EXCEPTIONS = {
    "SimplibsRulesError",
}

# Rules that combine or transform other rules
CONTAINERS = {
    "AllOf", "AnyOf", "Compose", "Described", "ForEach", "ForEachKey", "ForEachValue", "NoneOf",
    "Not",
}

# Rules of predicates.arithmetic
PREDICATES_ARITHMETIC = {
    "CloseTo", "DivisibleBy", "HasRemainder",
}

# Rules of predicates.checkers
PREDICATES_CHECKERS = {
    "IsEmpty", "IsFalse", "IsNone", "IsTrue", "NotEmpty",
}

# Rules of predicates.collections
PREDICATES_COLLECTIONS = {
    "AllUnique", "HasItem", "HasKey", "HasKeys", "IsContainer", "IsSubsetOf", "IsSupersetOf",
}

# Rules of predicates.comparisons
PREDICATES_COMPARISONS = {
    "Equals", "GreaterOrEqual", "GreaterThan", "InRange", "LessOrEqual", "LessThan", "NotEquals",
}

# Rules of predicates.introspection
PREDICATES_INTROSPECTION = {
    "HasAttribute", "HasLength", "IsCallable", "IsDataclass", "IsHashable", "IsInstance",
    "IsIterable", "IsReiterable", "IsSubclass", "IsType",
}

# Rules of predicates.logic
PREDICATES_LOGIC = {
    "Is", "IsIn", "IsNot", "NotIn", "UserRule",
}

# Rules of predicates.numeric
PREDICATES_NUMERIC = {
    "IsBool", "IsDecimal", "IsEven", "IsFinite", "IsFloat", "IsInfinity", "IsInteger", "IsNan",
    "IsNumber", "IsOdd", "IsPi", "IsPrimitiveNumber", "IsZero",
}

# Rules of predicates.strings
PREDICATES_STRINGS = {
    "Contains", "EndsWith", "IsAlnum", "IsAlpha", "IsAscii", "IsBlank", "IsDigitString",
    "IsIdentifier", "IsLowercase", "IsPrintable", "IsString", "IsSubstringOf", "IsTitlecase",
    "IsUppercase", "IsWhitespace", "NotBlank", "Regex", "StartsWith",
}

# Rules of predicates.typing
PREDICATES_TYPING = {
    "IsAny", "IsTyping",
}

# Readable snake_case shortcuts: a ready rule instance each
SHORTCUTS = {
    "all_of", "all_unique", "always_false", "always_true", "any_of", "close_to", "compose",
    "contains", "described", "divisible_by", "ends_with", "eq", "equals", "for_each",
    "for_each_key", "for_each_value", "ge", "greater_or_equal", "greater_than", "gt", "has_attr",
    "has_attribute", "has_item", "has_key", "has_keys", "has_length", "has_remainder", "in_range",
    "is_alnum", "is_alpha", "is_any", "is_ascii", "is_blank", "is_bool", "is_callable",
    "is_container", "is_dataclass", "is_decimal", "is_digit_string", "is_empty", "is_even",
    "is_false", "is_finite", "is_float", "is_hashable", "is_identifier", "is_in", "is_infinity",
    "is_instance", "is_int", "is_integer", "is_iterable", "is_lowercase", "is_nan", "is_none",
    "is_not", "is_number", "is_odd", "is_pi", "is_primitive_number", "is_printable",
    "is_reiterable", "is_same", "is_str", "is_string", "is_subclass", "is_subset_of",
    "is_substring_of", "is_superset_of", "is_titlecase", "is_true", "is_type", "is_typing",
    "is_uppercase", "is_whitespace", "is_zero", "le", "less_or_equal", "less_than", "lt", "ne",
    "negate", "none_of", "not_blank", "not_empty", "not_equals", "not_in", "regex", "same_as",
    "starts_with", "user_rule",
}

# Functions
FUNCTIONS = {
    "build_typing_rule", "get_supported_origins", "is_supported_annotation",
}

# Grouped namespaces for programmatic access
NAMESPACES = {
    "rule_class", "rules",
}

EXPECTED: set[str] = BASE_CLASS | EXCEPTIONS | CONTAINERS | PREDICATES_ARITHMETIC | PREDICATES_CHECKERS | PREDICATES_COLLECTIONS | PREDICATES_COMPARISONS | PREDICATES_INTROSPECTION | PREDICATES_LOGIC | PREDICATES_NUMERIC | PREDICATES_STRINGS | PREDICATES_TYPING | SHORTCUTS | FUNCTIONS | NAMESPACES

# The sub-packages of the root: besides the public names the package shows only these.
SUBPACKAGES: set[str] = {"base_class", "containers", "exceptions", "predicates", "testing"}

# Names that must be of the right kind.
CALLABLES: tuple[str, ...] = tuple(sorted(SHORTCUTS | FUNCTIONS))
CLASSES: tuple[str, ...] = tuple(sorted(
    EXPECTED - SHORTCUTS - FUNCTIONS - NAMESPACES
))

# The sub-packages that have an `__all__` of their own, written out by hand.
DOMAINS: dict[str, set[str]] = {
    "testing": {
    "assert_rule_build_exception", "assert_rule_contract", "assert_rule_describe",
    "assert_rule_is_valid", "assert_rule_param_error", "assert_rule_slots", "assert_rule_validate",
},
}

# The names of the root that are the very objects of a sub-package: name and where it comes from.
ORIGINS: dict[str, str] = {
    "AllOf": "containers",
    "AllUnique": "predicates.collections",
    "AnyOf": "containers",
    "CloseTo": "predicates.arithmetic",
    "Compose": "containers",
    "Contains": "predicates.strings",
    "Described": "containers",
    "DivisibleBy": "predicates.arithmetic",
    "EndsWith": "predicates.strings",
    "Equals": "predicates.comparisons",
    "ForEach": "containers",
    "ForEachKey": "containers",
    "ForEachValue": "containers",
    "GreaterOrEqual": "predicates.comparisons",
    "GreaterThan": "predicates.comparisons",
    "HasAttribute": "predicates.introspection",
    "HasItem": "predicates.collections",
    "HasKey": "predicates.collections",
    "HasKeys": "predicates.collections",
    "HasLength": "predicates.introspection",
    "HasRemainder": "predicates.arithmetic",
    "InRange": "predicates.comparisons",
    "Is": "predicates.logic",
    "IsAlnum": "predicates.strings",
    "IsAlpha": "predicates.strings",
    "IsAny": "predicates.typing",
    "IsAscii": "predicates.strings",
    "IsBlank": "predicates.strings",
    "IsBool": "predicates.numeric",
    "IsCallable": "predicates.introspection",
    "IsContainer": "predicates.collections",
    "IsDataclass": "predicates.introspection",
    "IsDecimal": "predicates.numeric",
    "IsDigitString": "predicates.strings",
    "IsEmpty": "predicates.checkers",
    "IsEven": "predicates.numeric",
    "IsFalse": "predicates.checkers",
    "IsFinite": "predicates.numeric",
    "IsFloat": "predicates.numeric",
    "IsHashable": "predicates.introspection",
    "IsIdentifier": "predicates.strings",
    "IsIn": "predicates.logic",
    "IsInfinity": "predicates.numeric",
    "IsInstance": "predicates.introspection",
    "IsInteger": "predicates.numeric",
    "IsIterable": "predicates.introspection",
    "IsLowercase": "predicates.strings",
    "IsNan": "predicates.numeric",
    "IsNone": "predicates.checkers",
    "IsNot": "predicates.logic",
    "IsNumber": "predicates.numeric",
    "IsOdd": "predicates.numeric",
    "IsPi": "predicates.numeric",
    "IsPrimitiveNumber": "predicates.numeric",
    "IsPrintable": "predicates.strings",
    "IsReiterable": "predicates.introspection",
    "IsString": "predicates.strings",
    "IsSubclass": "predicates.introspection",
    "IsSubsetOf": "predicates.collections",
    "IsSubstringOf": "predicates.strings",
    "IsSupersetOf": "predicates.collections",
    "IsTitlecase": "predicates.strings",
    "IsTrue": "predicates.checkers",
    "IsType": "predicates.introspection",
    "IsTyping": "predicates.typing",
    "IsUppercase": "predicates.strings",
    "IsWhitespace": "predicates.strings",
    "IsZero": "predicates.numeric",
    "LessOrEqual": "predicates.comparisons",
    "LessThan": "predicates.comparisons",
    "NoneOf": "containers",
    "Not": "containers",
    "NotBlank": "predicates.strings",
    "NotEmpty": "predicates.checkers",
    "NotEquals": "predicates.comparisons",
    "NotIn": "predicates.logic",
    "Regex": "predicates.strings",
    "Rule": "base_class",
    "SimplibsRulesError": "exceptions",
    "StartsWith": "predicates.strings",
    "UserRule": "predicates.logic",
    "build_typing_rule": "predicates.typing",
    "get_supported_origins": "predicates.typing",
    "is_supported_annotation": "predicates.typing",
}


def test_the_public_names_are_exactly_the_agreed_ones() -> None:
    assert set(package.__all__) == EXPECTED


def test_no_name_is_listed_twice() -> None:
    assert len(package.__all__) == len(set(package.__all__))


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_every_public_name_exists(name: str) -> None:
    assert hasattr(package, name)


def test_a_star_import_brings_exactly_the_public_names() -> None:
    namespace: dict = {}
    exec(f"from simplibs.{PACKAGE_NAME} import *", namespace)
    namespace.pop("__builtins__")
    assert set(namespace) == EXPECTED


def test_nothing_else_is_public() -> None:
    # Besides the public names, the package shows only its own sub-packages.
    public = {name for name in dir(package) if not name.startswith("_")}
    assert public - set(package.__all__) <= SUBPACKAGES


@pytest.mark.parametrize("name", CALLABLES)
def test_the_functions_are_callable(name: str) -> None:
    assert callable(getattr(package, name))


@pytest.mark.parametrize("name", CLASSES)
def test_the_classes_are_classes(name: str) -> None:
    assert isinstance(getattr(package, name), type)


@pytest.mark.parametrize("domain", sorted(DOMAINS))
def test_a_sub_package_lists_exactly_its_agreed_names(domain: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{domain}")
    assert set(module.__all__) == DOMAINS[domain]
    assert len(module.__all__) == len(set(module.__all__))
    assert all(hasattr(module, name) for name in module.__all__)


@pytest.mark.parametrize(("name", "origin"), sorted(ORIGINS.items()))
def test_a_root_name_is_the_very_object_of_its_sub_package(name: str, origin: str) -> None:
    module = importlib.import_module(f"simplibs.{PACKAGE_NAME}.{origin}")
    assert getattr(package, name) is getattr(module, name), name


def test_the_package_is_marked_as_typed() -> None:
    assert (Path(package.__file__).parent / "py.typed").is_file()


def test_the_marker_of_the_library_is_a_public_class() -> None:
    assert isinstance(package.SimplibsRulesError, type)
    assert issubclass(package.SimplibsRulesError, Exception)


def test_the_two_namespaces_are_not_part_of_a_star_import_of_rule_classes() -> None:
    # `rule_class` and `rules` are namespaces, not rules: they hold the classes and the shortcuts.
    assert not isinstance(package.rule_class, type)
    assert not isinstance(package.rules, type)
