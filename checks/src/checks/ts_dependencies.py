"""LAY-7 and UI-8: what a package declares, what it uses, and that nothing lies unused.

The program knip compares imports, exports and declarations. The rest is read here.
"""

import json
import re
from collections.abc import Iterator
from typing import TypedDict, cast

from checks import node
from checks.commands import run_for_report
from checks.context import Context
from checks.problem import Problem
from checks.script_imports import PACKAGE_FILE, package_names
from checks.source import SCRIPTS, STYLES

ROOT_KEYS = frozenset({"name", "private", "license", "type", "workspaces", "devDependencies", "knip"})
PACKAGE_KEYS = frozenset(
    {"name", "version", "private", "license", "type", "exports", "dependencies", "devDependencies"}
)
DEPENDENCY_KEYS = ("dependencies", "devDependencies")
EXACT = re.compile(r"\d+\.\d+\.\d+(?:-[\w.]+)?")
TEST_NAME = re.compile(r"\.(?:test|spec)\.tsx?$")
# What knip finds, and the rule that speaks about it. Each entry of a finding holds a list for each kind.
KINDS = {
    **dict.fromkeys(("dependencies", "devDependencies", "optionalPeerDependencies", "unlisted"), "LAY-7"),
    **dict.fromkeys(("unresolved", "binaries"), "LAY-7"),
    **dict.fromkeys(("files", "exports", "types", "enumMembers", "namespaceMembers", "duplicates"), "UI-8"),
}


class _Item(TypedDict, total=False):
    name: str
    line: int


class _Report(TypedDict):
    issues: list[dict[str, object]]


def _declared(path: str, data: dict[str, object], ours: dict[str, str]) -> Iterator[Problem]:
    is_root = path == PACKAGE_FILE
    for key in sorted(data.keys() - (ROOT_KEYS if is_root else PACKAGE_KEYS)):
        text = f"The key {key} is not one of ours. Settings of the checks stand at the root."
        yield Problem(path, 1, "CHK-4", text)
    if data.get("private") is not True:
        yield Problem(path, 1, "LAY-7", 'A package of ours is never published. Say "private": true.')
    for key in DEPENDENCY_KEYS:
        for name, version in cast("dict[str, str]", data.get(key, {})).items():
            if not (EXACT.fullmatch(version) or (name in ours and version == "*")):
                text = f"{name} has the version {version}. Name one exact version, or * for a package of ours."
                yield Problem(path, 1, "LAY-7", text)


def _package_files(context: Context) -> Iterator[Problem]:
    ours = package_names(context)
    workspaces: list[str] = []
    for path, text in context.tree.ours(PACKAGE_FILE):
        if path != PACKAGE_FILE and not path.endswith(f"/{PACKAGE_FILE}"):
            continue
        try:
            data = cast("dict[str, object]", json.loads(text))
        except json.JSONDecodeError as error:
            yield Problem(path, error.lineno, "LAY-7", f"This file cannot be read: {error.msg}.")
            continue
        yield from _declared(path, data, ours)
        if path == PACKAGE_FILE:
            workspaces = cast("list[str]", data.get("workspaces", []))
    for folder in sorted(set(ours.values()) ^ set(workspaces)):
        text = f"The list of workspaces and the folders with a {PACKAGE_FILE} differ at {folder}."
        yield Problem(PACKAGE_FILE, 1, "LAY-7", text)
    yield from _sources(context)


def _sources(context: Context) -> Iterator[Problem]:
    """Refuse an address that is not the npm registry."""
    elsewhere = "A package comes from elsewhere than the npm registry"
    if context.tree.has("package-lock.json"):
        try:
            addresses = list(node.from_elsewhere(context.tree.text("package-lock.json") or ""))
        except json.JSONDecodeError as error:
            addresses = []
            yield Problem("package-lock.json", error.lineno, "LAY-7", f"This file cannot be read: {error.msg}.")
        for address in addresses:
            yield Problem("package-lock.json", 1, "LAY-7", f"{elsewhere}: {address}")
    if context.tree.has(".npmrc"):
        for number, line in node.npmrc_lines(context.tree.text(".npmrc") or ""):
            yield Problem(".npmrc", number, "LAY-7", f"{elsewhere}, or may: {line}")


def _places(context: Context) -> Iterator[Problem]:
    folders = tuple(package_names(context).values())
    for path, _ in context.tree.ours(*SCRIPTS, *STYLES):
        if not path.startswith(tuple(f"{folder}/{part}/" for folder in folders for part in ("src", "tests"))):
            text = f"Put this file in src/ or tests/ of a package, a folder with a {PACKAGE_FILE}."
            yield Problem(path, 1, "LAY-7", text)
        elif TEST_NAME.search(path) and "/tests/" not in path:
            yield Problem(path, 1, "LAY-7", "A test stands in tests/.")


def _knip(context: Context) -> Iterator[Problem]:
    command = node.command(context.repository, "knip/bin/knip.js", "--reporter", "json", "--no-progress")
    report = cast("_Report", run_for_report(command, context.tree.root))
    for issue in report["issues"]:
        path = str(issue["file"])
        for kind, rule in KINDS.items():
            found = cast("list[_Item]", issue.get(kind, []))
            for item in found:
                name = item.get("name", path)
                yield Problem(
                    path, item.get("line", 1), rule, f"knip finds under {kind}: {name}. Remove or declare it."
                )


def check(context: Context) -> Iterator[Problem]:
    """Check the packages always, and the places of the files and what nobody uses when there is TypeScript."""
    broken = list(_package_files(context))
    yield from broken
    if not any(True for _ in context.tree.ours(*SCRIPTS, *STYLES)):
        return
    yield from _places(context)
    if not broken:  # npm does not install what these describe wrongly.
        yield from _knip(context)
