"""Tests for the base Rule abstraction, typing integration, and operator composition."""

from typing import Annotated, Any, get_args, get_origin
import pytest
from simplibs.rules.base_class import Rule
from simplibs.rules.containers.AllOf import AllOf
from simplibs.rules.containers.AnyOf import AnyOf
from simplibs.rules.containers.Not import Not


class DummyPassRule(Rule):
    """Dummy rule that always passes."""

    __slots__ = ()

    def is_valid(self, value: object) -> bool:
        return True

    def build_exception(
        self,
        value: object,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:
        return ValueError("Dummy pass failure")


class DummyFailRule(Rule):
    """Dummy rule that always fails."""

    __slots__ = ()

    def is_valid(self, value: object) -> bool:
        return False

    def build_exception(
        self,
        value: object,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:
        label = value_name or "value"
        ctx = f" [{context}]" if context else ""
        return ValueError(f"Validation failed for {label}{ctx} with {value!r}")


class DummyDescribedRule(Rule):
    """Dummy rule that overrides describe() with its own text."""

    __slots__ = ()

    def is_valid(self, value: object) -> bool:
        return True

    def build_exception(
        self,
        value: object,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:
        return ValueError("Dummy described failure")

    def describe(self) -> str:
        return "dummy described"


class DummyAttributeRule(Rule):
    """Dummy rule with one declared slot attribute."""

    __slots__ = ("limit",)

    def __init__(self, limit: int = 10) -> None:
        self.limit = limit

    def is_valid(self, value: object) -> bool:
        return True

    def build_exception(
        self,
        value: object,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:
        return ValueError("Dummy attribute failure")


class DummyNoSlotsRule(Rule):
    """Dummy rule that forgot to declare __slots__."""

    def is_valid(self, value: object) -> bool:
        return True

    def build_exception(
        self,
        value: object,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:
        return ValueError("Dummy no-slots failure")


# ==============================================================================
# 1. BASE RULE INTERFACE TESTS
# ==============================================================================

def test_rule_abstract_instantiation() -> None:
    """Verify that Rule cannot be instantiated directly."""
    with pytest.raises(TypeError):
        Rule()  # type: ignore[abstract]


def test_rule_abstract_methods_are_only_the_contract() -> None:
    """Verify that only is_valid and build_exception are abstract (describe is not)."""
    assert Rule.__abstractmethods__ == frozenset({"is_valid", "build_exception"})


def test_rule_call_magic_method() -> None:
    """Verify that calling the rule instance delegates directly to is_valid."""
    pass_rule = DummyPassRule()
    fail_rule = DummyFailRule()

    assert pass_rule("anything") is True
    assert fail_rule("anything") is False


def test_rule_validate_success_default() -> None:
    """Verify validate returns True on success by default."""
    rule = DummyPassRule()
    assert rule.validate("test_val") is True


def test_rule_validate_success_return_value() -> None:
    """Verify validate returns the original value when return_value=True."""
    rule = DummyPassRule()
    val = {"key": "value"}
    assert rule.validate(val, return_value=True) is val


def test_rule_validate_failure_raises_exception() -> None:
    """Verify validate raises built exception on failure by default."""
    rule = DummyFailRule()
    with pytest.raises(ValueError, match="Validation failed for custom_name \\[test_ctx\\] with 'bad_val'"):
        rule.validate("bad_val", value_name="custom_name", context="test_ctx")


def test_rule_validate_failure_return_bool() -> None:
    """Verify validate returns False on failure when return_bool=True."""
    rule = DummyFailRule()
    assert rule.validate("bad_val", return_bool=True) is False


# ==============================================================================
# 2. DESCRIPTION TESTS (.describe())
# ==============================================================================

def test_rule_describe_default_is_class_name(subtests: Any) -> None:
    """Verify that a rule that does not override describe() reports its class name."""
    with subtests.test("pass rule"):
        assert DummyPassRule().describe() == "DummyPassRule"

    with subtests.test("fail rule"):
        assert DummyFailRule().describe() == "DummyFailRule"


def test_rule_describe_default_is_non_empty_string() -> None:
    """Verify that the default description satisfies the describe() contract."""
    text = DummyPassRule().describe()
    assert isinstance(text, str)
    assert text.strip() != ""


def test_rule_describe_can_be_overridden() -> None:
    """Verify that a subclass can replace the default description."""
    assert DummyDescribedRule().describe() == "dummy described"


def test_rule_describe_does_not_affect_evaluation(subtests: Any) -> None:
    """Verify that overriding describe() leaves evaluation untouched."""
    rule = DummyDescribedRule()

    with subtests.test("is_valid"):
        assert rule.is_valid("x") is True

    with subtests.test("validate"):
        assert rule.validate("x") is True


# ==============================================================================
# 3. SLOTS TESTS
# ==============================================================================

def test_rule_declares_empty_slots() -> None:
    """Verify that Rule itself declares an empty __slots__ (and so adds no __dict__)."""
    assert "__slots__" in vars(Rule)
    assert Rule.__slots__ == ()


def test_rule_slotted_subclass_has_no_instance_dict() -> None:
    """Verify that a subclass declaring __slots__ produces instances without __dict__."""
    assert not hasattr(DummyPassRule(), "__dict__")
    assert not hasattr(DummyAttributeRule(), "__dict__")


def test_rule_slotted_subclass_rejects_undeclared_attribute() -> None:
    """Verify that assigning an attribute missing from __slots__ raises AttributeError."""
    rule = DummyPassRule()
    with pytest.raises(AttributeError):
        rule.extra = 1  # type: ignore[attr-defined]


def test_rule_slotted_subclass_accepts_declared_attribute() -> None:
    """Verify that an attribute declared in __slots__ can be set and read."""
    rule = DummyAttributeRule(limit=5)
    assert rule.limit == 5

    rule.limit = 7
    assert rule.limit == 7


def test_rule_subclass_without_slots_gets_instance_dict() -> None:
    """Document the pitfall: a subclass that forgets __slots__ silently regains __dict__."""
    rule = DummyNoSlotsRule()
    assert hasattr(rule, "__dict__")


# ==============================================================================
# 4. TYPING INTEGRATION TESTS (.annotated())
# ==============================================================================

def test_rule_annotated_method(subtests: Any) -> None:
    """Verify functionality of the .annotated() method for typing integration."""
    rule = DummyPassRule()

    with subtests.test("returns correct Annotated structure"):
        annotated_type = rule.annotated(int)
        assert get_origin(annotated_type) is Annotated

        args = get_args(annotated_type)
        assert args[0] is int
        assert args[1] is rule

    with subtests.test("works with complex composition"):
        pass_rule = DummyPassRule()
        fail_rule = DummyFailRule()
        composed_rule = pass_rule & ~fail_rule

        annotated_str = composed_rule.annotated(str)
        assert get_origin(annotated_str) is Annotated

        args = get_args(annotated_str)
        assert args[0] is str
        assert args[1] is composed_rule


# ==============================================================================
# 5. OPERATOR COMPOSITION TESTS (|, &, ~)
# ==============================================================================

def test_rule_operator_or(subtests: Any) -> None:
    """Verify functionality of the | operator (OR / AnyOf)."""
    pass_rule = DummyPassRule()
    fail_rule = DummyFailRule()
    fn_true = lambda x: True

    with subtests.test("rule | rule"):
        combined = fail_rule | pass_rule
        assert isinstance(combined, AnyOf)
        assert combined.is_valid("test") is True

    with subtests.test("rule | callable"):
        combined = fail_rule | fn_true
        assert isinstance(combined, AnyOf)
        assert combined.is_valid("test") is True

    with subtests.test("callable | rule (via __ror__)"):
        combined = fn_true | fail_rule
        assert isinstance(combined, AnyOf)
        assert combined.is_valid("test") is True


def test_rule_operator_and(subtests: Any) -> None:
    """Verify functionality of the & operator (AND / AllOf)."""
    pass_rule = DummyPassRule()
    fail_rule = DummyFailRule()
    fn_true = lambda x: True

    with subtests.test("rule & rule"):
        combined = pass_rule & fail_rule
        assert isinstance(combined, AllOf)
        assert combined.is_valid("test") is False

    with subtests.test("rule & callable"):
        combined = pass_rule & fn_true
        assert isinstance(combined, AllOf)
        assert combined.is_valid("test") is True

    with subtests.test("callable & rule (via __rand__)"):
        combined = fn_true & pass_rule
        assert isinstance(combined, AllOf)
        assert combined.is_valid("test") is True


def test_rule_operator_invert() -> None:
    """Verify functionality of the ~ operator (NOT / Not)."""
    pass_rule = DummyPassRule()
    inverted = ~pass_rule

    assert isinstance(inverted, Not)
    assert inverted.is_valid("test") is False


def test_rule_operators_invalid_type(subtests: Any) -> None:
    """Verify that operators with invalid types raise TypeError (via NotImplemented)."""
    rule = DummyPassRule()
    invalid_operand = 12345

    with subtests.test("rule | invalid"):
        with pytest.raises(TypeError):
            _ = rule | invalid_operand  # type: ignore[operator]

    with subtests.test("invalid | rule"):
        with pytest.raises(TypeError):
            _ = invalid_operand | rule  # type: ignore[operator]

    with subtests.test("rule & invalid"):
        with pytest.raises(TypeError):
            _ = rule & invalid_operand  # type: ignore[operator]

    with subtests.test("invalid & rule"):
        with pytest.raises(TypeError):
            _ = invalid_operand & rule  # type: ignore[operator]


def test_rule_complex_operator_composition() -> None:
    """Verify complex expressions with multiple operators."""
    p1 = DummyPassRule()
    p2 = DummyPassRule()
    f1 = DummyFailRule()

    # Expression: (Pass AND Fail) OR (NOT Fail) -> False OR True -> True
    complex_rule = (p1 & f1) | (~f1)
    assert isinstance(complex_rule, AnyOf)
    assert complex_rule.is_valid("test") is True


# ==============================================================================
# Abstract bodies reached through super()
# ==============================================================================

class SuperCallingRule(Rule):
    """Rule whose methods defer straight to the abstract bodies of the base class."""

    __slots__ = ()

    def is_valid(self, value: object) -> bool:
        return super().is_valid(value)

    def build_exception(
        self,
        value: object,
        value_name: str | None = None,
        context: str | None = None,
    ) -> Exception:
        return super().build_exception(value, value_name, context)


def test_rule_abstract_is_valid_body_raises_not_implemented() -> None:
    """Verify a subclass that defers to the base is_valid gets NotImplementedError, not a silent None."""
    with pytest.raises(NotImplementedError):
        SuperCallingRule().is_valid("anything")


def test_rule_abstract_build_exception_body_raises_not_implemented() -> None:
    """Verify a subclass that defers to the base build_exception gets NotImplementedError."""
    with pytest.raises(NotImplementedError):
        SuperCallingRule().build_exception("anything", "name", "context")
