"""UI-9: a web page is only the frame of a program of ours, and it builds.

The page holds one element for the program and one script. Everything else is written in TypeScript, under its
checks. The builder takes no settings of its own: a settings file for it is refused by the check `languages`.
"""

import re
import tempfile
from collections.abc import Iterator
from pathlib import PurePosixPath

from checks import node
from checks.commands import ToolFailedError, run
from checks.context import Context
from checks.problem import Problem
from checks.script_imports import package_names

RULE = "UI-9"
PAGE = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>TITLE</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./SCRIPT"></script>
  </body>
</html>
"""
# Only the title and the name of the script beside the page are free. So the page is compared, and not parsed.
FRAME = re.compile(re.escape(PAGE).replace("TITLE", r"[^<>&\n]+").replace("SCRIPT", r"[\w-]+\.tsx?"))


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
        if not FRAME.fullmatch(text):
            yield Problem(path, 1, RULE, f"A page is this, with its own title and the name of its script:\n{PAGE}")
        elif not context.staged:
            yield from _build(context, path)
