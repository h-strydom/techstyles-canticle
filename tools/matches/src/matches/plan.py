"""Reads the committed plan of a batch, and refuses one that may not start (RUN-2)."""

import json
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import cast

# Extra presses of the key for a faster game, from the speed "Fast" on the page with the settings.
SPEEDS = {2: 0, 4: 1, 8: 2}
LONGEST = 6000
AIS_OF_THE_GAME = ("AI", "AI (CD version)", "AI (HD version)")
DIFFICULTIES = {"Easiest": 4, "Standard": 3, "Moderate": 2, "Hard": 1, "Hardest": 0, "Extreme": -1}

# The numbers of the game's scripts. The runner uses them to see that the right ones play. Add one when you need it.
CIVILIZATIONS = {
    "Britons": 1,
    "Franks": 2,
    "Goths": 3,
    "Teutons": 4,
    "Japanese": 5,
    "Chinese": 6,
    "Byzantines": 7,
    "Persians": 8,
    "Saracens": 9,
    "Turks": 10,
    "Vikings": 11,
    "Mongols": 12,
    "Celts": 13,
    "Spanish": 14,
}

# As checks/ reads a plan (RES-1 to RES-3, RUN-2, RUN-3). No code imports from there, so the rules stand here again.
_FINDING = r".*\]\(\.\./\.\./findings/F-\d{4}-\S+\).*"
_NEEDED = {
    "Searched": r".+",
    "Found": rf"nothing\b.*|{_FINDING}",
    "Main measure": r".+",
    "Pass": r".+",
    "Fail": r".+",
    "Undecided": r".+",
    "Stop": r".*\d.*",
    "Review": r".+",
}
_OPEN = ("...", "\u2026")
_NOT_REVIEWED = re.compile(r"(not|no|none|nobody|never|pending|todo|n/a|-|\?)(\W.*)?", re.IGNORECASE)
# Every form, and the word alone in a script, also in a comment: a file that slips in costs more than another word.
_MAP_INCLUDES = re.compile(rb"#\s*include", re.IGNORECASE)
_SCRIPT_INCLUDES = re.compile(rb"\binclude\b", re.IGNORECASE)
_PATH = re.compile(r"\w[\w.-]*(/\w[\w.-]*)+")
_EXPERIMENT = re.compile(r"research/experiments/(?P<id>EXP-\d{8}-\d\d)-[a-z0-9-]+")


# These say which settings git reads. All other names of git say which repository it works for.
_KEPT = ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_NOSYSTEM")


class PlanError(Exception):
    """The batch may not start."""


@dataclass(frozen=True)
class Player:
    """One place in the match."""

    ai: str
    civilization: str
    version: str | None
    folder: str | None


@dataclass(frozen=True)
class Batch:
    """A committed batch: what to play, and how often."""

    path: Path
    repository: Path
    commit: str
    matches: int
    map: str
    players: tuple[Player, Player]
    difficulty: str
    speed: int
    time_limit: int
    scripts: tuple[str, ...]
    most_computer_orders: int | None  # in a match that counts. None when the plan does not limit them
    state_each_second: bool  # not when the script of a test begins the file again
    own_files: dict[str, bytes]  # our own map and scripts by their path, as they are in the commit

    @property
    def name(self) -> str:
        """The name of the file, which the lines of the matches repeat."""
        return self.path.name


def git(folder: Path, *arguments: str) -> bytes:
    """Run git in a folder, whatever repository a hook of git may name.

    Raises:
        PlanError: Git refuses.
    """
    clean = {name: value for name, value in os.environ.items() if name in _KEPT or not name.startswith("GIT_")}
    done = subprocess.run(["git", "-C", str(folder), *arguments], capture_output=True, check=False, env=clean)
    if done.returncode != 0:
        raise PlanError(f"git {arguments[0]}: {done.stderr.decode(errors='replace').strip()}")
    return done.stdout


def last_commit(folder: Path, *paths: str) -> str:
    """Return the last commit that changed one of the paths.

    Raises:
        PlanError: There is none, or a path has changes that are not committed.
    """
    commit = git(folder, "log", "-1", "--format=%H", "--", *paths).decode().strip()
    if not commit or git(folder, "status", "--porcelain", "--", *paths).strip():
        raise PlanError(f"Commit this first: {', '.join(paths)}")
    return commit


def _check_plan(text: str, experiment: str) -> None:
    head, _, parts = text.partition("\n## ")
    found = cast("list[tuple[str, str]]", re.findall(r"^- ([A-Z][\w ]*): *(.*)$", head, re.MULTILINE))
    for name, form in _NEEDED.items():
        lines = [value.strip() for each, value in found if each == name]
        if len(lines) != 1 or lines[0].startswith(_OPEN) or not re.fullmatch(form, lines[0]):
            raise PlanError(f'The plan is not complete. It needs one line "- {name}: ..." that is filled in.')
        if name == "Review" and _NOT_REVIEWED.fullmatch(lines[0]):
            raise PlanError("Nobody has reviewed the plan yet (RES-3).")
    title = re.match(rf"# {experiment}: *(.+)", text)
    if title is None or title[1].startswith(_OPEN):
        raise PlanError(f"The plan does not start with its title, `# {experiment}: ` and the question.")
    under = {each.partition("\n")[0]: each.partition("\n")[2].strip() for each in f"{parts}\n".split("\n## ")}
    if not under.get("Method") or under["Method"].startswith(_OPEN) or list(under)[-1] != "Deviations":
        raise PlanError("The plan says under `## Method` how it is done, and has `## Deviations` as its last part.")


class _Document:
    def __init__(self, content: object, where: str) -> None:
        if not isinstance(content, dict):
            raise PlanError(f"{where} is not an object with names and values.")
        self._content: dict[str, object] = cast("dict[str, object]", content)
        self._where: str = where

    def text(self, name: str) -> str:
        value = self._content.pop(name, None)
        if not isinstance(value, str) or not value:
            raise PlanError(f'"{name}" in {self._where} must be a text.')
        return value

    def optional(self, name: str) -> str | None:
        return self.text(name) if name in self._content else None

    def one_of(self, name: str, allowed: dict[str, int]) -> str:
        value = self.text(name)
        if value not in allowed:
            raise PlanError(f'"{name}" in {self._where} must be one of: {", ".join(allowed)}')
        return value

    def number(self, name: str) -> int:
        value = self._content.pop(name, None)
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise PlanError(f'"{name}" in {self._where} must be a whole number above 0.')
        return value

    def most(self, name: str) -> int | None:
        value = self._content.pop(name, None)
        if value is not None and (not isinstance(value, int) or isinstance(value, bool) or value < 0):
            raise PlanError(f'"{name}" in {self._where} must be a whole number, 0 or more.')
        return value

    def list(self, name: str) -> list[object]:
        value = self._content.pop(name, None)
        if not isinstance(value, list):
            raise PlanError(f'"{name}" in {self._where} must be a list.')
        return cast("list[object]", value)

    def yes(self, name: str) -> bool:
        value = self._content.pop(name, True)
        if not isinstance(value, bool):
            raise PlanError(f'"{name}" in {self._where} must be true or false.')
        return value

    def has(self, name: str) -> bool:
        return name in self._content

    def end(self) -> None:
        if self._content:
            raise PlanError(f"{self._where} has unknown names: {', '.join(self._content)}")


def _own_files(repository: Path, commit: str, name: str, scripts: tuple[str, ...]) -> dict[str, bytes]:
    """Read a map and scripts of ours from the commit of the batch, so that this commit fixes them too."""
    found: dict[str, bytes] = {}
    for path in (*([name] if name.endswith(".rms") else []), *scripts):
        found[path] = git(repository, "show", f"{commit}:{path}")
        if git(repository, "status", "--porcelain", "--", path) or git(
            repository, "diff", "--name-only", commit, "HEAD", "--", path
        ):
            raise PlanError(f"{path} changed after the commit of the batch. Commit a new batch after it.")
    for path, content in found.items():
        if (_MAP_INCLUDES if path == name else _SCRIPT_INCLUDES).search(content):
            raise PlanError(
                f'{path} includes another file, whose hash nobody would store. Name scripts under "scripts".'
            )
    return found


def _player(content: object, where: str) -> Player:
    document = _Document(content, where)
    player = Player(
        ai=document.text("ai"),
        civilization=document.one_of("civilization", CIVILIZATIONS),
        version=document.optional("version"),
        folder=document.optional("folder"),
    )
    document.end()
    if player.ai in AIS_OF_THE_GAME:
        if player.folder or player.version:
            raise PlanError(f"{where}: an AI of the game has the version of the game, and no folder.")
    elif (player.folder is None) == (player.version is None):
        raise PlanError(f'{where}: our own AI needs a "folder", and an AI of somebody else a "version".')
    if player.folder and not re.fullmatch(r"ai/[\w-]+(/[\w-]+)*", player.folder):
        raise PlanError(f"{where}: only an AI from the folder ai/ of this repository is installed.")
    return player


def _check_limits(batch: Batch) -> None:
    if batch.time_limit > LONGEST:
        raise PlanError(f'"time_limit" is at most {LONGEST}. The file of the script would not hold more (F-0029).')
    if not (batch.state_each_second or batch.scripts):
        raise PlanError(
            '"state_each_second" is false when only a script of a test begins the file again. This batch has none.'
        )
    if batch.speed not in SPEEDS:
        raise PlanError(f'"speed" must be one of: {", ".join(map(str, SPEEDS))}')


def read(path: Path) -> Batch:
    """Read a batch and the experiment's plan beside it, both as they are committed.

    Raises:
        PlanError: Something is missing, wrong or not committed.
    """
    path = path.resolve()
    if not path.is_file():
        raise PlanError(f"There is no file {path.name}.")
    repository = Path(git(path.parent, "rev-parse", "--show-toplevel").decode().strip())
    commit = last_commit(path.parent, path.name)
    plan = git(path.parent, "show", f"{commit}:./plan.md").decode()
    place = _EXPERIMENT.fullmatch(path.parent.relative_to(repository.resolve()).as_posix())
    if place is None:
        raise PlanError("A batch stands in the folder of an experiment: research/experiments/EXP-YYYYMMDD-NN-slug/")
    _check_plan(plan, place["id"])
    if plan.partition("\n## Deviations")[0] != _now(path.parent / "plan.md").partition("\n## Deviations")[0]:
        raise PlanError(f"plan.md changed after the commit of {path.name}. Commit the batch after the plan.")
    try:
        document = _Document(cast("object", json.loads(path.read_text(encoding="utf-8"))), path.name)
    except json.JSONDecodeError as error:
        raise PlanError(f"{path.name} is not JSON: {error}") from error
    players = [_player(each, f"player {number}") for number, each in enumerate(document.list("players"), start=1)]
    if len(players) != 2:  # noqa: PLR2004 the runner plays one against one
        raise PlanError("A batch has two players.")
    name = document.text("map")
    if not (re.fullmatch(r"\w+", name) or (name.endswith(".rms") and _PATH.fullmatch(name))):
        raise PlanError('"map" is the name of a map of the game, such as Arabia, or the path of an .rms file of ours.')
    scripts = tuple(document.list("scripts")) if document.has("scripts") else ()
    if not all(isinstance(path, str) and path.endswith(".xs") and _PATH.fullmatch(path) for path in scripts):
        raise PlanError('"scripts" holds the path of a script from the top of the repository, ending in .xs.')
    scripts = cast("tuple[str, ...]", scripts)
    batch = Batch(
        path=path,
        repository=repository,
        commit=commit,
        matches=document.number("matches"),
        map=name,
        players=(players[0], players[1]),
        difficulty=document.one_of("difficulty", DIFFICULTIES),
        speed=document.number("speed"),
        time_limit=document.number("time_limit"),
        scripts=scripts,
        most_computer_orders=document.most("most_computer_orders"),
        state_each_second=document.yes("state_each_second"),
        own_files=_own_files(repository, commit, name, scripts),
    )
    document.end()
    _check_limits(batch)
    return batch


def _now(path: Path) -> str:
    return path.read_text(encoding="utf-8")
