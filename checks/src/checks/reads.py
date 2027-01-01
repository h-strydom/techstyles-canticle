"""A pytest plugin of the check `tests`: leaves beside the coverage which files this run read, and whether it can know.

A test file that read the same as when it last passed passes again. So what is left out here must not matter.
"""

import inspect
import json
import os
import sys
import tempfile
from pathlib import Path

READS = "reads"
_LISTS = ("os.listdir", "os.scandir")
_STARTS = frozenset({"subprocess.Popen", "os.exec", "os.fork", "os.posix_spawn", "os.spawn", "os.system"})
_HARMLESS = frozenset({"uname"})  # programs that read nothing of ours
# Python and pytest list whole folders to find a module or a test. What they find, they open.
_FINDERS = ("<frozen importlib", "_pytest")


class _Seen:
    """What the process did until now. `active` goes off while the plugin itself writes."""

    def __init__(self) -> None:
        self.opened: set[str] = set()
        self.listed: set[str] = set()
        self.started: set[str] = set()


_seen = _Seen()
_temporary = os.path.realpath(tempfile.gettempdir())


def _program(given: object) -> str | None:
    """Return the name of a program that may read anything, or None for one that reads nothing of ours."""
    name = os.fsdecode(given) if isinstance(given, str | bytes | os.PathLike) else "?"
    own = os.path.realpath(name).startswith(_temporary)  # a program that the test itself put there
    return None if own or name in _HARMLESS else name


def _listed_by_a_finder() -> bool:
    here = inspect.currentframe()
    asks = here.f_back.f_back if here and here.f_back else None
    return asks is not None and any(part in asks.f_code.co_filename for part in _FINDERS)


def _full(path: str | bytes | os.PathLike[str] | os.PathLike[bytes]) -> str:
    return os.path.abspath(os.fsdecode(path))  # noqa: PTH100 the other way follows links, and is slow


def _hook(event: str, given: tuple[object, ...]) -> None:
    if event == "open" and isinstance(given[0], str | bytes | os.PathLike):
        _seen.opened.add(_full(given[0]))
    elif event in _LISTS and not _listed_by_a_finder():
        path = given[0]
        if not isinstance(path, int):  # a number is a folder that was opened by its name before
            _seen.listed.add(_full(path if isinstance(path, str | bytes | os.PathLike) else "."))
    elif event in _STARTS:
        name = _program(given[0] if given else None)
        if name:
            _seen.started.add(name)


sys.addaudithook(_hook)


def pytest_unconfigure() -> None:
    """Write what was seen. Modules count too that were loaded before this one."""
    modules = {file for each in list(sys.modules.values()) if isinstance(file := getattr(each, "__file__", None), str)}
    if any(name.startswith("multiprocessing.popen_") for name in sys.modules):
        _seen.started.add("multiprocessing")
    found = {"opened": sorted(_seen.opened | modules), "listed": sorted(_seen.listed), "started": sorted(_seen.started)}
    _ = Path(os.environ["COVERAGE_FILE"]).with_name(READS).write_text(json.dumps(found), encoding="utf-8")
