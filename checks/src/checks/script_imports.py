"""LAY-1, LAY-2 and LAY-3 for TypeScript and CSS. A package is a folder with a package.json."""

import json
import posixpath
import re
from collections.abc import Callable, Iterator
from typing import cast

from checks.context import Context
from checks.problem import Problem
from checks.settings import FONT, GAME_ART, PICTURES
from checks.source import SCRIPTS, STYLES, line_of, without_comments

PACKAGE_FILE = "package.json"
IMPORT = re.compile(r"""(?:\bfrom|\bimport\s*\(?|\brequire\s*\(|@import(?:\s+url\()?)\s*["'](?P<name>[^"'\n]+)["']""")
# A call may name its file with a template string. What stands before its first `${` still says where it goes.
TEMPLATE = re.compile(r"""\b(?:import|require)\s*\(\s*`(?P<name>[^`\n]+)`""")

# The other ways in which a file names another one: an address beside this file, many files at once, and `url()`.
ADDRESS = re.compile(r"""\bnew\s+URL\s*\(\s*["'`](?P<name>[^"'`\n]+)["'`]\s*,\s*import\.meta\.url""")
GLOB = re.compile(r"""\bimport\.meta\.glob(?:<[^>()]*>)?\s*\(\s*(?P<names>\[[^\]]*\]|["'`][^"'`\n]*["'`])""")
QUOTED = re.compile(r"""["'`](?P<name>[^"'`\n]+)["'`]""")
STYLE_ADDRESS = re.compile(r"""\burl\(\s*["']?(?P<name>[^"')\s]+)""")
# An address with a scheme or to a part of the same file names no file of ours.
NO_FILE = re.compile(r"[a-z][a-z0-9+.-]*:|#|//")

Wrong = Callable[[str, str], tuple[str, str] | None]


def _named(path: str, code: str) -> Iterator[tuple[int, str]]:
    """Give each name of another file or package, with the place where it stands."""
    for pattern in (IMPORT, TEMPLATE):
        for match in pattern.finditer(code):
            yield match.start("name"), match["name"]
    if path.endswith(STYLES):
        for match in STYLE_ADDRESS.finditer(code):
            name = match["name"]
            if not NO_FILE.match(name):  # In a style sheet, a bare path stands beside the file.
                yield match.start("name"), name if name.startswith((".", "/")) else f"./{name}"
        return
    for match in ADDRESS.finditer(code):
        yield match.start("name"), match["name"]
    for match in GLOB.finditer(code):
        for name in QUOTED.finditer(match["names"]):
            if not name["name"].startswith("!"):
                yield match.start("names"), name["name"]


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
        # The games' art is in no package (BOR-5), so a picture from there is imported by its path, and so are the
        # letters of the screens (decision 0044).
        borrowed = (target.startswith(GAME_ART) and target.endswith(PICTURES)) or (
            target.startswith(FONT) and target.endswith(".otf")
        )
        if target.startswith(f"{home}/") or borrowed:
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
        for place, name in dict.fromkeys(_named(path, code)):
            judged = _judge(path, name, packages, wrong)
            if judged:
                yield Problem(path, line_of(code, place), judged[0], f"This imports {name}. {judged[1]}")
