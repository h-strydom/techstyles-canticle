"""LAY-1, LAY-2 and LAY-3: which part may import which. This reads every Python file, also tests and loose scripts."""

import ast
import re
from collections.abc import Iterator

from checks.context import Context
from checks.problem import Problem
from checks.script_imports import check_scripts
from checks.settings import MAY_USE

PACKAGE = re.compile(r"(?P<unit>.+)/src/(?P<name>[^/.]+)(?:/.*)?(?:\.py)?")


def _unit(path: str) -> tuple[str, str]:
    """Return the top folder, and the package folder for the folders that hold several."""
    top, _, rest = path.partition("/")
    return top, rest.partition("/")[0] if top in {"tools", "projects"} else ""


def _packages(context: Context) -> dict[str, tuple[str, str]]:
    """Return which part each import name belongs to."""
    matches = (PACKAGE.fullmatch(path) for path in context.tree.files if path.endswith(".py"))
    return {match["name"]: _unit(match["unit"]) for match in matches if match and _unit(match["unit"])[0] in MAY_USE}


def _imported(tree: ast.Module) -> Iterator[tuple[int, str]]:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for name in node.names:
                yield node.lineno, name.name
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            for name in node.names:
                yield node.lineno, f"{node.module}.{name.name}"


def _owner(name: str, packages: dict[str, tuple[str, str]]) -> tuple[str, str] | None:
    first, _, rest = name.partition(".")
    if first in packages:
        return packages[first]
    return _unit(f"{first}/{rest.replace('.', '/')}") if first in MAY_USE else None


def _wrong(user: tuple[str, str], owner: tuple[str, str]) -> tuple[str, str] | None:
    """Return the broken rule and what to do, or None."""
    if user[0] == owner[0] == "projects" and user[1] != owner[1]:
        return "LAY-2", "Projects never use each other. Move the shared part to tools/."
    if owner[0] in MAY_USE[user[0]]:
        return None
    if {user[0], owner[0]} == {"ai", "projects"}:
        return "LAY-3", "ai/ and projects/ do not use each other. This needs a decision record first."
    return "LAY-1", f"Code in {user[0]}/ may not use {owner[0]}/."


def _wrong_script(path: str, folder: str) -> tuple[str, str] | None:
    user, owner = _unit(path), _unit(folder)
    return _wrong(user, owner) if user[0] in MAY_USE and owner[0] in MAY_USE else None


def check(context: Context) -> Iterator[Problem]:
    """Report each import that goes the wrong way."""
    yield from check_scripts(context, _wrong_script)
    packages = _packages(context)
    for path, text in context.tree.ours(".py"):
        user = _unit(path)
        if user[0] not in MAY_USE:
            continue
        try:
            tree = ast.parse(text)
        except SyntaxError:
            continue  # ruff reports a broken file.
        for line, name in _imported(tree):
            owner = _owner(name, packages)
            wrong = _wrong(user, owner) if owner else None
            if wrong:
                yield Problem(path, line, wrong[0], f"This imports {name}. {wrong[1]}")
