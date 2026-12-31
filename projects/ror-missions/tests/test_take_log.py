"""What `git take` runs writes a log."""

import io
import sys
import threading
from pathlib import Path

import pytest

from logbook import book
from ror_missions import command


@pytest.mark.parametrize(("words", "logs"), [(["install", "--after-take"], 1), (["--help"], 0)])
def test_only_the_run_of_git_take_writes_a_log(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, words: list[str], logs: int
) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    monkeypatch.setattr(command, "ROOT", tmp_path)
    monkeypatch.setattr(command, "main", lambda: 0)
    monkeypatch.setattr(sys, "argv", ["ror-missions", *words])
    monkeypatch.setattr(sys, "stdout", io.StringIO())
    monkeypatch.setattr(sys, "stderr", io.StringIO())
    hooks = sys.excepthook, threading.excepthook

    assert command.run() == 0
    book.close()
    sys.excepthook, threading.excepthook = hooks

    assert len(list(tmp_path.glob("logs/*.log"))) == logs
