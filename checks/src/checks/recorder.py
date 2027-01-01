"""A pytest plugin of the check `tests`: leaves beside the coverage which files this run read, and whether it can know.

A test file that read the same as when it last passed passes again. So what is left out here must not matter. Python
says which files it opens. It does not say so for a library that opens a path in C: give such a library the bytes.
Only pytest loads this module: it begins to write at once.
"""

import inspect
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from checks.reads import LISTED, OPENED, READS, STARTED

_LISTS = ("os.listdir", "os.scandir")
# A process that is split off keeps this hook, and writes into the same file.
_STARTS = frozenset({"subprocess.Popen", "os.exec", "os.posix_spawn", "os.spawn", "os.system", "_winapi.CreateProcess"})
_NEW_PROCESSES = ("multiprocessing.popen_spawn", "multiprocessing.popen_forkserver")
_HARMLESS = frozenset({"uname"})  # programs that read nothing of ours
# Python and pytest list whole folders to find a module or a test. What they find, they open.
_FINDERS = ("<frozen importlib", "_pytest")


class _Seen:
    """Writes each thing down when it is first seen, so that nothing is lost with a process."""

    def __init__(self, place: Path) -> None:
        self._known: set[tuple[str, str]] = set()
        self._file: int = os.open(place, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_APPEND)
        self.done: bool = False  # after the tests, coverage goes through all folders with code
        self.asked: set[str] = set()  # modules that somebody tried to import

    def add(self, kind: str, what: str) -> None:
        """Write a line, in one piece also when several processes write."""
        if (kind, what) not in self._known:
            self._known.add((kind, what))
            _ = os.write(self._file, f"{json.dumps([kind, what])}\n".encode())


_temporary = os.path.realpath(tempfile.gettempdir())


def _program(given: object) -> str | None:
    """Return the name of a program that may read anything, or None for one that reads nothing of ours."""
    name = os.fsdecode(given) if isinstance(given, str | bytes | os.PathLike) else "?"
    found = shutil.which(name) or name
    own = Path(found).is_absolute() and Path(os.path.realpath(found)).is_relative_to(_temporary)
    return None if own or name in _HARMLESS else name


def _listed_by_a_finder() -> bool:
    here = inspect.currentframe()
    asks = here.f_back.f_back if here and here.f_back else None
    return asks is not None and any(part in asks.f_code.co_filename for part in _FINDERS)


def _full(path: str | bytes | os.PathLike[str] | os.PathLike[bytes]) -> str:
    return os.path.abspath(os.fsdecode(path))  # noqa: PTH100 the other way follows links, and is slow


def _hook(event: str, given: tuple[object, ...]) -> None:
    if _seen.done:
        return
    first = given[0] if given else None
    if event == "open" and isinstance(first, str | bytes | os.PathLike):
        _seen.add(OPENED, _full(first))
    elif event in _LISTS and not _listed_by_a_finder():
        if not isinstance(first, int):  # a number is a folder that was opened by its name before
            _seen.add(LISTED, _full(first if isinstance(first, str | bytes | os.PathLike) else "."))
    elif event == "import" and isinstance(first, str):
        _seen.asked.add(first)
    elif event in _STARTS and (name := _program(first)):
        _seen.add(STARTED, name)


_seen = _Seen(Path(os.environ["COVERAGE_FILE"]).with_name(READS))
sys.addaudithook(_hook)


def _looked_for(module: str) -> list[str]:
    """Return where a module would be that was asked for and is not there. It may come later."""
    parent, _, name = module.rpartition(".")
    folders: list[str] = list(getattr(sys.modules.get(parent), "__path__", [])) if parent else sys.path
    return [_full(Path(folder or ".") / end) for folder in folders for end in (f"{name}.py", f"{name}/__init__.py")]


def pytest_unconfigure() -> None:
    """Add what shows only at the end: modules that were loaded before this one, and those that were not found."""
    loaded = dict(sys.modules)
    for each in loaded.values():
        if isinstance(file := getattr(each, "__file__", None), str):
            _seen.add(OPENED, _full(file))
    for module in _seen.asked - loaded.keys():
        for path in _looked_for(module):
            _seen.add(OPENED, path)
    if any(name.startswith(_NEW_PROCESSES) for name in loaded):
        _seen.add(STARTED, "multiprocessing")
    _seen.done = True
