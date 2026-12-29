"""A kind of file comes in together with its checks. Every other kind is refused."""

from collections.abc import Iterator
from pathlib import PurePosixPath

from checks.context import Context
from checks.problem import Problem
from checks.settings import (
    BORROWED_FILE,
    GAME_ART,
    KNOWN_ENDINGS,
    KNOWN_FILES,
    KNOWN_NAMES,
    LOCKED_LANGUAGES,
    MATCHES,
    OUTSIDE_GIT,
    PICTURES,
    SETTINGS_FILES,
)


def _locked(name: str) -> tuple[str, str] | None:
    if SETTINGS_FILES.fullmatch(name) or name.endswith("oxlintrc.json"):
        text = "This file would change a check. The settings for TypeScript are the files at the root."
        return "CHK-4", text
    for language, (endings, rule, rules_file) in LOCKED_LANGUAGES.items():
        if name.endswith(endings):
            text = (
                f"This is {language}, and its checks are not set up. Its first package brings the checks that"
                f" {rules_file} asks for, and opens the language in checks/src/checks/settings.py."
            )
            return rule, text
    if name.endswith(PICTURES):
        text = (
            f"Art of the games lives only in {GAME_ART}. For a picture of our own, add its path to the list of known"
            " files in checks/src/checks/settings.py."
        )
        return "BOR-5", text
    if name.endswith(OUTSIDE_GIT):
        return "RUN-8", "Recordings and raw logs stay outside git. The line of the match holds their SHA-256."
    return None


def _is_known(path: str) -> bool:
    file = PurePosixPath(path)
    hidden = any(part.startswith(".") and part != ".github" for part in file.parts)
    return not hidden and (file.name in KNOWN_NAMES or file.suffix in KNOWN_ENDINGS)


def check(context: Context) -> Iterator[Problem]:
    """Refuse a file that no check knows."""
    for path in context.tree.files:
        if BORROWED_FILE.match(path):
            continue
        if path in KNOWN_FILES or MATCHES.fullmatch(path):
            continue
        locked = _locked(PurePosixPath(path).name.lower())
        if locked:
            yield Problem(path, 1, *locked)
        elif path.endswith(".ai") and context.tree.text(path) != "":
            text = "The game takes only the name from an .ai file, so it stays empty. The .per file has the rules."
            yield Problem(path, 1, "CHK-1", text)
        elif not _is_known(path):
            text = (
                "This kind of file is not in the list in checks/src/checks/settings.py. Settings of a check go in the"
                " pyproject.toml at the root. For another kind, add it to the list and say which checks read it."
            )
            yield Problem(path, 1, "CHK-1", text)
