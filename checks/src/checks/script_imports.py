"""LAY-1, LAY-2 and LAY-3 for TypeScript and CSS. A package is a folder with a package.json."""

import json
import posixpath
import re
from collections.abc import Callable, Iterator
from typing import cast

from checks.context import Context
from checks.problem import Problem
from checks.settings import GAME_ART, PICTURES
from checks.source import SCRIPTS, STYLES, line_of, without_comments

PACKAGE_FILE = "package.json"
IMPORT = re.compile(r"""(?:\bfrom|\bimport\s*\(?|\brequire\s*\(|@import(?:\s+url\()?)\s*["'](?P<name>[^"'\n]+)["']""")

Wrong = Callable[[str, str], tuple[str, str] | None]


def package_names(context: Context) -> dict[str, str]:
    """Return the folder of each of our npm packages, under the name by which it is imported."""
    names: dict[str, str] = {}
    for path, text in context.tree.ours(PACKAGE_FILE):
        folder, _, file = path.rpartition("/")
        if file != PACKAGE_FILE or not folder:
            continue
        try:
            names[str(cast("dict[str, object]", json.loads(text)).get("name", folder))] = folder
        except json.JSONDecodeError:
            continue  # The check of the dependencies reports it.
    return names


def _judge(path: str, name: str, packages: dict[str, str], wrong: Wrong) -> tuple[str, str] | None:
    if name.startswith("/"):
        return "LAY-7", "Import by a relative path or by the name of a package."
    if name.startswith("."):
        home = max((folder for folder in packages.values() if path.startswith(f"{folder}/")), key=len, default="")
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), name))
        # The games' art is in no package (BOR-5), so a picture from there is imported by its path.
        if target.startswith(f"{home}/") or (target.startswith(GAME_ART) and target.endswith(PICTURES)):
            return None
        return "LAY-7", "A relative import stays in its package. Import the other package by name, and declare it."
    parts = name.split("/")
    imported = "/".join(parts[: 2 if name.startswith("@") else 1])
    return wrong(path, packages[imported]) if imported in packages else None


def check_scripts(context: Context, wrong: Wrong) -> Iterator[Problem]:
    """Report each import that goes the wrong way. `wrong` judges a file and the folder of what it imports."""
    packages = package_names(context)
    for path, text in context.tree.ours(*SCRIPTS, *STYLES):
        code = without_comments(path, text)
        for match in IMPORT.finditer(code):
            judged = _judge(path, match["name"], packages, wrong)
            if judged:
                message = f"This imports {match['name']}. {judged[1]}"
                yield Problem(path, line_of(code, match.start("name")), judged[0], message)
