"""A language comes in together with its checks."""

from collections.abc import Iterator
from pathlib import PurePosixPath

from checks.context import Context
from checks.problem import Problem
from checks.settings import BORROWED_FILE, LOCKED_LANGUAGES, SHELL_FILES


def _is_program_without_ending(context: Context, path: str) -> bool:
    if PurePosixPath(path).suffix or path in SHELL_FILES:
        return False
    return (context.tree.text(path) or "").startswith("#!")


def check(context: Context) -> Iterator[Problem]:
    """Refuse a file of a language whose checks are not set up."""
    for path in context.tree.files:
        if BORROWED_FILE.match(path) or path in SHELL_FILES:
            continue
        name = PurePosixPath(path).name.lower()
        for language, (endings, rule, rules_file) in LOCKED_LANGUAGES.items():
            if name.endswith(endings):
                text = (
                    f"This is {language}, and its checks are not set up. Its first package brings the checks that"
                    f" {rules_file} asks for, and opens the language in checks/src/checks/settings.py."
                )
                yield Problem(path, 1, rule, text)
                break
        else:
            if _is_program_without_ending(context, path):
                text = "This program has no file ending, so no check knows its language. Write it in Python, as .py."
                yield Problem(path, 1, "CHK-1", text)
