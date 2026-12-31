"""What `git take` and `canticle` run writes a log."""

import io
import runpy
import sys
import threading
from pathlib import Path

import pytest

from logbook import book
from ror_missions import command


@pytest.mark.parametrize(
    ("words", "logs"), [(["install", "--after-take"], 1), (["install", "--only", "Yamato"], 1), (["--help"], 0)]
)
def test_each_install_writes_a_log_also_one_that_canticle_or_git_take_runs(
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


def test_the_module_that_canticle_starts_logs_too(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(command, "run", lambda: 7)
    monkeypatch.setattr(command, "main", lambda: 0)

    with pytest.raises(SystemExit) as stopped:
        _ = runpy.run_module("ror_missions", run_name="__main__")

    assert stopped.value.code == 7
