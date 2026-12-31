"""The log of one start: one event on a line, with its values as `key=value`.

Without `start` nothing is written anywhere, so code and tests can call `event` as they like.
"""

import atexit
import contextlib
import logging
import os
import platform
import re
import shutil
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path
from types import TracebackType
from typing import TextIO, cast, final, override

from logbook.folders import shared as shared_folder
from logbook.kept import prune
from logbook.mirror import Mirror

LOG = logging.getLogger("logbook")
LOG.addHandler(logging.NullHandler())
LOG.propagate = False
_LONGEST = 600  # characters of one value
_ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


@final
class _Now:
    file: Path | None = None
    mirror: Mirror | None = None
    handler: logging.Handler | None = None


class _Quiet(logging.FileHandler):
    """A log that cannot be written is left out, without a word.

    `logging` would print the fault to the error output, which is logged too, and so on until the program fails.
    """

    @override
    def handleError(self, record: logging.LogRecord) -> None:
        """Say nothing."""


def version(root: Path) -> str:
    """Name the version of a copy of the repository, such as "1130-ab12cd3", or nothing without git."""
    try:
        said = [
            subprocess.run(["git", *words], cwd=root, capture_output=True, text=True, check=True).stdout.strip()
            for words in (("rev-list", "--count", "HEAD"), ("rev-parse", "--short", "HEAD"))
        ]
    except (OSError, subprocess.CalledProcessError):
        return ""
    return "-".join(said)


@final
class Whole(str):
    """A value that stands in full, however long it is, such as everything that was rolled."""

    __slots__ = ()


def said(value: object) -> str:
    """Give a value as a line holds it: quoted when it has spaces, cut when it is long."""
    text = str(value)
    if len(text) > _LONGEST and not isinstance(value, Whole):
        text = f"{text[:_LONGEST]}...({len(text)} characters)"
    return repr(text) if not text or any(c in text for c in " \n\r\t'\"=") else text


def line(what: str, values: dict[str, object]) -> str:
    """Give the line of one event."""
    return " ".join((what, *(f"{key}={said(value)}" for key, value in values.items())))


def event(what: str, /, **values: object) -> None:
    """Write that something happened."""
    LOG.info("%s", line(what, values))


def fault(what: str, /, **values: object) -> None:
    """Write that something went wrong where there is no traceback to keep."""
    LOG.error("%s", line(what, values))


def beside(name: str) -> Path | None:
    """Give a folder beside the log of this start, for the files of one thing, or nothing when there is no log."""
    if _Now.file is None:
        return None
    folder = _Now.file.with_suffix("") / name
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError:
        return None
    return folder


def copy(source: Path, name: str, to: str) -> None:
    """Keep a copy of a file in a folder beside the log. A file that cannot be read is left out."""
    if folder := beside(name):
        with contextlib.suppress(OSError):
            _ = shutil.copyfile(source, folder / to)


def failure(what: str, /, error: BaseException, **values: object) -> None:
    """Write that something failed, with the whole traceback."""
    LOG.error("%s", line(what, values), exc_info=(type(error), error, error.__traceback__))


def current() -> Path | None:
    """Give the log file of this start, if one was opened."""
    return _Now.file


def _uncaught(kind: type[BaseException], error: BaseException, trace: TracebackType | None) -> None:
    LOG.error("uncaught", exc_info=(kind, error, trace))
    sys.__excepthook__(kind, error, trace)


def _in_thread(found: threading.ExceptHookArgs) -> None:
    error = found.exc_value or found.exc_type()
    thread = found.thread.name if found.thread else "?"
    LOG.error(
        "%s", line("uncaught in a thread", {"thread": thread}), exc_info=(found.exc_type, error, found.exc_traceback)
    )
    _ = threading.__excepthook__(found)


def start(program: str, local: Path, release: str, *, words: tuple[str, ...] = ()) -> Path | None:
    """Open the log of this start, and begin to copy the logs. Give the file, or nothing when none can be written.

    A log never stops a program: what cannot be written is left out.
    """
    close()
    stem = f"{datetime.now():%Y%m%d-%H%M%S}-{os.getpid()}-{program}" + (f"-{release}" if release else "")
    try:
        local.mkdir(parents=True, exist_ok=True)
        handler = _Quiet(local / f"{stem}.log", encoding="utf-8", errors="backslashreplace")
    except OSError:
        return None
    handler.setFormatter(logging.Formatter("%(asctime)s.%(msecs)03d %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S"))
    LOG.addHandler(handler)
    LOG.setLevel(logging.INFO)
    _Now.file, _Now.handler = local / f"{stem}.log", handler
    sys.excepthook, threading.excepthook = _uncaught, _in_thread
    event("start", program=program, version=release or "unknown", words=" ".join(words))
    event("system", python=platform.python_version(), system=platform.platform(), log=_Now.file)
    prune(local)
    shared = shared_folder()
    event("copies", folder=shared or "none")
    if shared:
        _Now.mirror = Mirror(local, shared)
    return _Now.file


def close() -> None:
    """End the log, and give the last copy a moment."""
    if _Now.handler is None:
        return
    mirror = _Now.mirror
    event("end", copy_problem=mirror.problem if mirror else "")
    with contextlib.suppress(OSError):
        _Now.handler.flush()
    if mirror:
        mirror.close()
    LOG.removeHandler(_Now.handler)
    with contextlib.suppress(OSError):
        _Now.handler.close()
    _Now.file = _Now.mirror = _Now.handler = None


_ = atexit.register(close)


@final
class Tee:
    """Passes on what a program prints, and writes each line of it into the log. All else is the stream behind."""

    def __init__(self, to: TextIO, name: str) -> None:
        """Wrap a stream."""
        self.behind, self._name, self._held = to, name, ""

    def write(self, text: str) -> int:
        """Pass it on, and log every line that is whole."""
        wrote = self.behind.write(text)
        *whole, self._held = (self._held + text).split("\n")
        for each in whole:
            if shown := _ANSI.sub("", each).strip():
                LOG.info("%s", f"{self._name} {shown}")
        return wrote

    def __getattr__(self, name: str) -> object:
        """Answer as the stream behind does."""
        return cast("object", getattr(self.behind, name))


def screen() -> TextIO:
    """Give the screen itself, for what only draws on it, such as a menu that is drawn again at each key."""
    out = cast("object", sys.stdout)
    return out.behind if isinstance(out, Tee) else cast("TextIO", out)


def keep_output() -> None:
    """From now on, what is printed goes into the log too."""
    out, err = cast("TextIO | None", sys.stdout), cast("TextIO | None", sys.stderr)
    if out:  # a program without a console has none
        sys.stdout = cast("TextIO", cast("object", Tee(out, "out")))
    if err:
        sys.stderr = cast("TextIO", cast("object", Tee(err, "err")))
