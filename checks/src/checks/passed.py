"""Remembers which test files passed, and with what they read then. One that would read the same is not run again.

The notes are in the folder of git that all its worktrees share, so a pass in one counts in the others. They hold
digests and not times, so they stay right after a switch of the branch.
"""

import hashlib
import json
import platform
import re
import shutil
import sys
import sysconfig
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import TypedDict, cast

from checks.commands import git
from checks.reads import READS
from checks.tree import Tree

FOLDER = "canticle-passed"
KEPT = 6  # passes of one test file: enough for the branches that are worked on
_CACHED = re.compile(r"^(?P<folder>.*)/__pycache__/(?P<name>[^./]+)\.[^/]*\.pyc$")
_ALWAYS = ("pyproject.toml", "uv.lock", ".python-version")  # the versions of all that the tests run with
_RUNNERS = ("checks/src/checks/tested.py", "checks/src/checks/reads.py", "checks/src/checks/passed.py")
_GONE = "-"


class _Reads(TypedDict):
    opened: list[str]
    listed: list[str]
    started: list[str]


class _Note(TypedDict):
    system: str
    files: dict[str, str]  # with the digest of each. "-" is a file that was looked for and was not there
    folders: dict[str, str]
    outside: dict[str, str]
    everything: str  # the digest of the whole tree, where a program was started that may have read anything


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:20]


def _outside(path: str) -> str:
    """Say which version of a file outside the repository this is."""
    place = Path(path)
    if not place.is_file():
        return _GONE
    found = place.stat()
    return f"{found.st_size} {found.st_mtime_ns}"


@dataclass(frozen=True)
class Passed:
    """The passes of one repository, compared with the files as they were when the check began."""

    tree: Tree
    folder: Path

    @classmethod
    def of(cls, repository: Path, tree: Tree) -> "Passed":
        """Find the notes of this repository, and read all files once."""
        place = Path(git(repository, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
        found = cls(tree, place / FOLDER)
        _ = found.digests
        return found

    @cached_property
    def digests(self) -> Mapping[str, str]:
        """The digest of every file."""
        return {path: _digest((self.tree.root / path).read_bytes()) for path in self.tree.files}

    @cached_property
    def _everything(self) -> str:
        return _digest("\n".join(f"{path} {digest}" for path, digest in self.digests.items()).encode())

    @cached_property
    def _system(self) -> str:
        return f"{platform.python_version()} {sysconfig.get_platform()}"

    def _names(self, folder: str) -> str:
        start = "" if folder == "." else f"{folder}/"
        names = {path[len(start) :].partition("/")[0] for path in self.tree.files if path.startswith(start)}
        return _digest("\n".join(sorted(names)).encode())

    def _place(self, target: str) -> Path:
        return self.folder / _digest(target.encode())

    def _holds(self, note: _Note) -> bool:
        return (
            note["system"] == self._system
            and note["everything"] in {"", self._everything}
            and all(self.digests.get(path, _GONE) == digest for path, digest in note["files"].items())
            and all(self._names(path) == digest for path, digest in note["folders"].items())
            and all(_outside(path) == version for path, version in note["outside"].items())
        )

    def find(self, target: str) -> Path | None:
        """Return the coverage of an earlier pass that read exactly what is here now."""
        place = self._place(target)
        for note in sorted(place.glob("*.json"), key=lambda path: -path.stat().st_mtime_ns):
            data = note.with_suffix(".data")
            if data.is_file() and self._holds(cast("_Note", json.loads(note.read_text(encoding="utf-8")))):
                note.touch()
                return data
        return None

    def _inside(self, paths: list[str]) -> Iterator[str]:
        """Give what lies in the repository, and for a compiled module its source."""
        root = self.tree.root.resolve().as_posix()
        for path in paths:
            name = Path(path).as_posix()
            compiled = _CACHED.match(name)
            name = f"{compiled['folder']}/{compiled['name']}.py" if compiled else name
            if name == root:
                yield "."
            elif name.startswith(f"{root}/"):
                yield name[len(root) + 1 :]

    def _ours(self, paths: list[str]) -> Iterator[str]:
        """Leave out what git ignores and is there, as the installed packages. What is not there is kept."""
        for path in self._inside(paths):
            if path in self.digests or not (self.tree.root / path).exists():
                yield path

    def _far(self, paths: list[str]) -> Iterator[str]:
        """Give the files of this person outside the repository, as the data that was read from the game."""
        ours = (self.tree.root, Path(sys.prefix), Path(sys.base_prefix), self.folder.parent)
        for path in map(Path, paths):
            if path.is_relative_to(Path.home()) and not any(path.is_relative_to(each) for each in ours):
                yield str(path)

    def _note(self, target: str, reads: _Reads) -> _Note:
        above = [folder.as_posix() for folder in Path(target).parents]
        settings = [f"{folder}/conftest.py".removeprefix("./") for folder in above]
        files = {target, *_ALWAYS, *_RUNNERS, *settings, *self._ours(reads["opened"])}
        folders = {path for path in self._inside(reads["listed"]) if self.tree.has(path) or path == "."}
        return {
            "system": self._system,
            "files": {path: self.digests.get(path, _GONE) for path in sorted(files)},
            "folders": {path: self._names(path) for path in sorted(folders)},
            "outside": {path: _outside(path) for path in sorted(self._far(reads["opened"]))},
            "everything": self._everything if reads["started"] else "",
        }

    def _unchanged(self, note: _Note) -> bool:
        """Say whether the files are still those that were read at the start. Somebody may have worked on them."""
        for path, digest in note["files"].items():
            file = self.tree.root / path
            if digest != (_digest(file.read_bytes()) if file.is_file() else _GONE):
                return False
        return True

    def keep(self, target: str, data: Path) -> None:
        """Remember a pass, with the coverage and the reads that the process left."""
        note = self._note(target, cast("_Reads", json.loads(data.with_name(READS).read_text(encoding="utf-8"))))
        if not self._unchanged(note):
            return
        text = json.dumps(note, indent=1)
        place = self._place(target)
        place.mkdir(parents=True, exist_ok=True)
        name = _digest(text.encode())
        _ = shutil.copyfile(data, place / f"{name}.data")
        _ = (place / f"{name}.json").write_text(text, encoding="utf-8")
        for old in sorted(place.glob("*.json"), key=lambda path: -path.stat().st_mtime_ns)[KEPT:]:
            old.unlink(missing_ok=True)
            old.with_suffix(".data").unlink(missing_ok=True)
