"""LAY-6 and CHK-1: which folders exist, and no links between files."""

from collections.abc import Iterator
from pathlib import PurePosixPath

from checks.commands import git
from checks.context import Context
from checks.problem import Problem
from checks.settings import BORROWED_FILE, REFUSED_FOLDER_NAMES, TOP_FOLDERS


def check(context: Context) -> Iterator[Problem]:
    """Report each wrong folder once, at the first file in it."""
    reported: set[str] = set()
    for path in context.tree.files:
        folders = PurePosixPath(path).parts[:-1]
        if folders and folders[0] not in TOP_FOLDERS and folders[0] not in reported:
            reported.add(folders[0])
            text = (
                f"The top folder {folders[0]}/ is not one of ours. Move the file into {', '.join(sorted(TOP_FOLDERS))},"
                " or write a decision record and add the folder to checks/src/checks/settings.py."
            )
            yield Problem(path, 1, "LAY-6", text)
        if BORROWED_FILE.match(path):
            continue
        for depth, name in enumerate(folders, start=1):
            folder = "/".join(folders[:depth])
            if name.lower() in REFUSED_FOLDER_NAMES and folder not in reported:
                reported.add(folder)
                yield Problem(path, 1, "LAY-6", f"The folder name {name} says nothing. Name it after its subject.")
    ignored = git(context.repository, "ls-files", "--cached", "--ignored", "--exclude-per-directory=.gitignore", "-z")
    for path in filter(None, ignored.split("\0")):
        text = "This file is in the repository, but git ignores its name, so a check may skip it. Give it another name."
        yield Problem(path, 0, "CHK-1", text)
    for path in context.tree.links:
        text = "This is a symbolic link or a submodule, and Windows gets something else than Linux. Use a real file."
        yield Problem(path, 0, "CHK-1", text)
