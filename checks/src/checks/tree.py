"""The files that are checked: the working folder, or exactly what is staged."""

from collections.abc import Iterator
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

from checks.commands import git
from checks.settings import BORROWED_FILE

LINK_MODES = ("120000", "160000")


def read_text(path: Path) -> str | None:
    """Read a text file with either kind of line ending. A binary file gives None."""
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = data.decode("utf-16", errors="replace")
    elif b"\0" in data:
        return None
    else:
        text = data.decode("utf-8-sig", errors="replace")
    return text.replace("\r\n", "\n")


@dataclass(frozen=True)
class Tree:
    """A folder with files. Paths are relative and use forward slashes on every system."""

    root: Path
    files: tuple[str, ...]
    links: tuple[str, ...] = ()

    @cached_property
    def _known(self) -> frozenset[str]:
        parents = {parent.as_posix() for file in self.files for parent in Path(file).parents}
        return frozenset(self.files) | parents

    def has(self, path: str) -> bool:
        """Say whether a file or folder exists, with exactly these capitals on every system."""
        return path in self._known

    def text(self, path: str) -> str | None:
        """Return the text of a file, or None if it is binary."""
        return read_text(self.root / path)

    def ours(self, *endings: str) -> Iterator[tuple[str, str]]:
        """Give path and text of each of our own text files, without borrowed files."""
        for path in self.files:
            if BORROWED_FILE.match(path) or not path.endswith(endings or ("",)):
                continue
            text = self.text(path)
            if text is not None:
                yield path, text


def _tree(root: Path, modes: dict[str, str]) -> Tree:
    links = {path for path, mode in modes.items() if mode in LINK_MODES}
    links |= {path for path in modes if (root / path).is_symlink()}
    files = [path for path in modes if path not in links and (root / path).is_file()]
    return Tree(root, tuple(sorted(files)), tuple(sorted(links)))


def _staged_modes(repository: Path) -> dict[str, str]:
    lines = git(repository, "ls-files", "--stage", "-z").split("\0")
    entries = (line.partition("\t") for line in lines if line)
    return {path: details.split()[0] for details, _, path in entries}


def working_tree(repository: Path) -> Tree:
    """Take the files as they are now, also new ones, but not the ignored ones."""
    new = git(repository, "ls-files", "--others", "--exclude-standard", "-z").split("\0")
    return _tree(repository, dict.fromkeys(filter(None, new), "") | _staged_modes(repository))


def staged_tree(repository: Path, folder: Path) -> Tree:
    """Write what is staged into an empty folder, so that unstaged edits cannot change the answer."""
    _ = git(repository, "checkout-index", "--all", "--force", f"--prefix={folder.as_posix()}/")
    return _tree(folder, _staged_modes(repository))
