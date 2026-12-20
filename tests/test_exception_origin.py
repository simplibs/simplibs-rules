import ast
import importlib
import re
from pathlib import Path

PACKAGE_NAME = "rules"  # the part after `simplibs.`

# Derived from the package name: `rules` -> SimplibsRulesError, RULES_
MARKER = "Simplibs" + "".join(part.capitalize() for part in PACKAGE_NAME.split("_")) + "Error"
PREFIX = PACKAGE_NAME.upper() + "_"

package = importlib.import_module(f"simplibs.{PACKAGE_NAME}")
PACKAGE_DIR = Path(package.__file__).parent


def _source_files() -> list[Path]:
    return sorted(
        path for path in PACKAGE_DIR.rglob("*.py")
        if "__pycache__" not in path.parts and "exceptions" not in path.relative_to(PACKAGE_DIR).parts[:1]
    )


def _cards() -> list[tuple[Path, ast.Call, dict[str, ast.expr]]]:
    # Every call that carries `error_name=` is an error card.
    found = []
    for path in _source_files():
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                keywords = {keyword.arg: keyword.value for keyword in node.keywords}
                if "error_name" in keywords:
                    found.append((path, node, keywords))
    return found


def _where(path: Path, node: ast.AST) -> str:
    return f"{path.relative_to(PACKAGE_DIR).as_posix()}:{node.lineno}"


def test_the_marker_is_an_empty_class_inheriting_only_from_exception() -> None:
    marker_file = PACKAGE_DIR / "exceptions" / f"{MARKER}.py"
    assert marker_file.is_file(), f"missing exceptions/{MARKER}.py"

    tree = ast.parse(marker_file.read_text(encoding="utf-8"))
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == MARKER]
    assert classes, f"exceptions/{MARKER}.py does not define {MARKER}"
    assert [ast.unparse(base) for base in classes[0].bases] == ["Exception"]


def test_the_scan_finds_the_cards_of_the_library() -> None:
    assert len(_cards()) > 0


def test_every_card_names_the_library_as_its_origin() -> None:
    problems = []
    for path, node, keywords in _cards():
        exception = keywords.get("exception")
        if exception is None:
            problems.append(f"{_where(path, node)} has no exception= (expected ({MARKER}, <builtin>))")
        elif not (
            isinstance(exception, ast.Tuple)
            and exception.elts
            and isinstance(exception.elts[0], ast.Name)
            and exception.elts[0].id == MARKER
        ):
            problems.append(f"{_where(path, node)} exception= must be a tuple starting with {MARKER}, found {ast.unparse(exception)}")

    assert problems == []


def test_every_file_with_a_card_imports_the_marker() -> None:
    problems = []
    for path in sorted({path for path, _, _ in _cards()}):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        imported = any(
            isinstance(node, ast.ImportFrom) and any(alias.name == MARKER for alias in node.names)
            for node in ast.walk(tree)
        )
        if not imported:
            problems.append(f"{path.relative_to(PACKAGE_DIR).as_posix()} raises cards but does not import {MARKER}")

    assert problems == []


def test_every_error_name_is_upper_snake_prefixed_and_ends_with_error() -> None:
    problems = []
    for path, node, keywords in _cards():
        name_node = keywords["error_name"]
        if not (isinstance(name_node, ast.Constant) and isinstance(name_node.value, str)):
            problems.append(f"{_where(path, node)} error_name is not a string literal")
            continue
        name = name_node.value
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*", name):
            problems.append(f"{_where(path, node)} error_name is not UPPER_SNAKE: {name!r}")
        if not name.startswith(PREFIX):
            problems.append(f"{_where(path, node)} error_name must start with {PREFIX!r}: {name!r}")
        if not name.endswith("_ERROR"):
            problems.append(f"{_where(path, node)} error_name must end with '_ERROR': {name!r}")

    assert problems == []
