import io
import logging
import sys
import threading
import time
from pathlib import Path
from typing import override

import pytest

import logbook
from logbook import book, folders, kept, mirror


@pytest.fixture(autouse=True)
def own_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    hooks = sys.excepthook, threading.excepthook
    yield
    book.close()
    sys.excepthook, threading.excepthook = hooks


def _start(folder: Path) -> Path:
    file = logbook.start("crucible", folder, "1192-3bfc7fd5")
    assert file
    return file


def test_events_and_uncaught_faults_of_threads_are_in_the_file(tmp_path: Path) -> None:
    file = _start(tmp_path / "logs")
    logbook.event("roll", seed=3, name="two words")

    def fail() -> None:
        raise RuntimeError("broke in a thread")

    thread = threading.Thread(target=fail)
    thread.start()
    thread.join()

    said = file.read_text(encoding="utf-8")
    assert "seed=3 name='two words'" in said
    assert "Traceback" in said
    assert "broke in a thread" in said


def test_the_copies_go_to_the_chosen_folder(tmp_path: Path) -> None:
    folders.choose(tmp_path / "shared")
    file = _start(tmp_path / "logs")
    logbook.event("hello")
    book.close()

    (copy,) = (tmp_path / "shared").rglob(file.name)
    assert "hello" in copy.read_text(encoding="utf-8")


def test_a_folder_that_hangs_holds_up_neither_the_start_nor_the_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    release = threading.Event()

    def hangs(_local: Path, _shared: Path, _known: object) -> None:
        _ = release.wait(60)

    monkeypatch.setattr(mirror, "copy_new", hangs)
    folders.choose(tmp_path / "shared")
    before = time.monotonic()
    file = _start(tmp_path / "logs")
    logbook.event("hello")
    book.close()
    release.set()

    assert time.monotonic() - before < 10  # far below the minute that the folder hangs
    assert "hello" in file.read_text(encoding="utf-8")


def test_a_folder_that_fails_costs_nothing_and_is_copied_to_later(tmp_path: Path) -> None:
    shared = tmp_path / "shared"
    _ = shared.write_text("a file stands where the folder should", encoding="utf-8")
    folders.choose(shared)
    first = _start(tmp_path / "logs")
    book.close()
    shared.unlink()
    second = logbook.start("canticle", tmp_path / "logs", "1192-packed")
    assert second
    book.close()

    assert {each.name for each in shared.rglob("*.log")} == {first.name, second.name}


def test_a_folder_that_gives_no_answer_counts_as_not_writable(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    release = threading.Event()

    def hangs(_folder: Path) -> str:
        _ = release.wait(60)
        return "late"

    monkeypatch.setattr(folders, "_try_write", hangs)
    assert folders.can_write(tmp_path, patience=0.1)
    release.set()


def test_only_our_oldest_starts_go(tmp_path: Path) -> None:
    for number in range(4):
        _ = (tmp_path / f"2026010{number + 1}-000000-1-crucible-1192-3bfc7fd5.log").write_text("x", encoding="utf-8")
    (tmp_path / "20260101-000000-1-crucible-1192-3bfc7fd5").mkdir()
    _ = (tmp_path / "notes.log").write_text("not ours", encoding="utf-8")

    kept.prune(tmp_path, most=2)

    assert sorted(each.name for each in tmp_path.iterdir()) == [
        "20260103-000000-1-crucible-1192-3bfc7fd5.log",
        "20260104-000000-1-crucible-1192-3bfc7fd5.log",
        "notes.log",
    ]


@pytest.mark.parametrize(("sizes", "gone"), [([5, 5, 5], 1), ([1, 20], 1), ([30], 0)])
def test_the_size_limit_keeps_the_newest(sizes: list[int], gone: int) -> None:
    assert kept.beyond(sizes, most=50, total=12) == gone


def test_what_is_printed_is_kept_and_the_screen_stays_reachable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    file = _start(tmp_path / "logs")
    assert book.screen() is out
    logbook.keep_output()
    print("\x1b[1mtaken out\x1b[0m")

    assert book.screen() is out
    assert "taken out" in out.getvalue()
    assert "out taken out" in file.read_text(encoding="utf-8")
    assert sys.stdout.isatty() is False


def test_a_folder_without_git_has_no_version(tmp_path: Path) -> None:
    assert not logbook.version(tmp_path)


class _Full(io.StringIO):
    """A drive with no room left."""

    @override
    def write(self, s: str) -> int:
        raise OSError(28, "No space left on device")

    @override
    def flush(self) -> None:
        raise OSError(28, "No space left on device")


def test_a_full_drive_stops_nothing_that_prints(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    out, err = io.StringIO(), io.StringIO()
    monkeypatch.setattr(sys, "stdout", out)
    monkeypatch.setattr(sys, "stderr", err)

    def full(_handler: logging.FileHandler) -> io.StringIO:
        return _Full()

    monkeypatch.setattr(logging.FileHandler, "_open", full)
    _ = _start(tmp_path / "logs")
    logbook.keep_output()

    print("still here")
    print("and here", file=sys.stderr)
    book.close()

    assert "still here" in out.getvalue()
    assert "and here" in err.getvalue()


def test_a_program_without_a_console_keeps_none(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdout", None)
    monkeypatch.setattr(sys, "stderr", None)
    _ = _start(tmp_path / "logs")
    logbook.keep_output()

    print("into nothing")


def _starts(folder: Path, program: str, count: int) -> None:
    folder.mkdir()
    for number in range(count):
        _ = (folder / f"20260101-0000{number:02}-1-{program}-1192-3bfc7fd5.log").write_text("x", encoding="utf-8")


def test_one_file_that_cannot_be_copied_stops_no_other(tmp_path: Path) -> None:
    _starts(tmp_path / "logs", "crucible", 3)
    oldest = min((tmp_path / "logs").iterdir()).name
    mirror.copy_new(tmp_path / "logs", tmp_path / "first", {})
    (there,) = (tmp_path / "first").rglob(oldest)
    there.unlink()
    there.mkdir()  # nothing can be put here
    for each in (tmp_path / "first").rglob("*.log"):
        if each.is_file():
            each.unlink()

    with pytest.raises(OSError, match=oldest):
        mirror.copy_new(tmp_path / "logs", tmp_path / "first", {})

    assert len([each for each in (tmp_path / "first").rglob("*.log") if each.is_file()]) == 2


def test_two_folders_of_logs_do_not_delete_each_others_copies(tmp_path: Path) -> None:
    _starts(tmp_path / "repository", "canticle", 30)
    _starts(tmp_path / "packed", "crucible", 30)
    for local in ("repository", "packed"):
        mirror.copy_new(tmp_path / local, tmp_path / "shared", {})

    assert len(list((tmp_path / "shared").rglob("*.log"))) == 60
