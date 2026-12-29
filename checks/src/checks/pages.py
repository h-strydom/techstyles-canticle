"""UI-9: a web page is only the frame of a program of ours, and it builds.

The page holds one element for the program and one script. Everything else is written in TypeScript, under its
checks. The builder takes no settings of its own: a settings file for it is refused by the check `languages`.
"""

import tempfile
from collections.abc import Iterator
from html.parser import HTMLParser
from pathlib import PurePosixPath
from typing import final, override

from checks import node
from checks.commands import ToolFailedError, run
from checks.context import Context
from checks.problem import Problem
from checks.script_imports import package_names
from checks.source import SCRIPTS

RULE = "UI-9"
# Each element that a page may have, with the attributes that it may have.
ALLOWED = {
    "html": {"lang"},
    "head": set[str](),
    "meta": {"charset"},
    "title": set[str](),
    "body": set[str](),
    "div": {"id"},
    "script": {"type", "src"},
}


@final
class _Frame(HTMLParser):
    """Collects what a page may not have."""

    def __init__(self) -> None:
        super().__init__()
        self.wrong: list[tuple[int, str]] = []
        self.scripts = 0
        self.inside = ""

    def _report(self, message: str) -> None:
        self.wrong.append((self.getpos()[0], message))

    @override
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.inside = tag
        if tag not in ALLOWED:
            self._report(f"A page has no <{tag}>. Draw it in TypeScript, with the shared parts.")
            return
        for name, _ in attrs:
            if name not in ALLOWED[tag]:
                self._report(f"<{tag}> of a page has no `{name}`.")
        if tag == "script":
            self.scripts += 1
            values = dict(attrs)
            source = values.get("src") or ""
            if values.get("type") != "module" or not source.startswith("./") or not source.endswith(SCRIPTS):
                self._report('The script of a page is type="module" with a src such as "./main.tsx".')

    @override
    def handle_endtag(self, tag: str) -> None:
        self.inside = ""

    @override
    def handle_data(self, data: str) -> None:
        if data.strip() and self.inside != "title":
            self._report("A page holds no text and no code of its own.")


def _judge(text: str) -> list[tuple[int, str]]:
    frame = _Frame()
    frame.feed(text)
    frame.close()
    if frame.scripts != 1:
        frame.wrong.append((1, "A page has one script, which starts the program."))
    return frame.wrong


def _build(context: Context, page: str) -> Iterator[Problem]:
    with tempfile.TemporaryDirectory() as folder:
        command = node.command(
            context.repository,
            "vite/bin/vite.js",
            *("build", PurePosixPath(page).parent.as_posix(), "--outDir", folder, "--emptyOutDir"),
            *("--logLevel", "error"),
        )
        try:
            _ = run(command, context.repository)
        except ToolFailedError as error:
            yield Problem(page, 1, RULE, f"This page does not build: {' '.join(str(error).split())[:600]}")


def check(context: Context) -> Iterator[Problem]:
    """Check what each page holds, and in the full run build it."""
    folders = tuple(f"{folder}/src/" for folder in package_names(context).values())
    for path, text in context.tree.ours(".html"):
        if PurePosixPath(path).name != "index.html" or not path.startswith(folders):
            yield Problem(path, 1, RULE, "A web page is an index.html in the src/ of a package.")
            continue
        wrong = _judge(text)
        for line, message in wrong:
            yield Problem(path, line, RULE, message)
        if not wrong and not context.staged:
            yield from _build(context, path)
