import io
import sys
import threading
from pathlib import Path
from typing import cast

import pytest

from canticle import command, menu
from canticle.asker import Asker
from canticle.command import main
from canticle.options import Options
from logbook import book


@pytest.fixture(autouse=True)
def own_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    hooks = sys.excepthook, threading.excepthook
    yield
    book.close()
    sys.excepthook, threading.excepthook = hooks


def test_a_folder_is_chosen_after_a_test_write_and_given_up_again(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wanted = tmp_path / "copies"

    assert main(["logs", str(wanted)]) == 0
    _ = capsys.readouterr()
    assert main(["logs"]) == 0
    assert str(wanted) in capsys.readouterr().out
    assert main(["logs", "default"]) == 0
    _ = capsys.readouterr()
    assert main(["logs"]) == 0
    assert str(wanted) not in capsys.readouterr().out


def test_a_folder_that_cannot_be_written_is_not_chosen(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    blocked = tmp_path / "a-file"
    _ = blocked.write_text("in the way", encoding="utf-8")

    assert main(["logs", str(blocked)]) == 2
    _ = capsys.readouterr()
    assert main(["logs"]) == 0
    assert str(blocked) not in capsys.readouterr().out


def test_a_run_leaves_a_log_with_what_it_printed_and_how_it_ended(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(command, "LOGS", tmp_path / "logs")
    monkeypatch.setattr(sys, "argv", ["canticle", "logs"])
    monkeypatch.setattr(sys, "stdout", io.StringIO())
    monkeypatch.setattr(sys, "stderr", io.StringIO())

    assert command.run() == 0
    book.close()

    (file,) = (tmp_path / "logs").glob("*.log")
    said = file.read_text(encoding="utf-8")
    assert " out " in said
    assert "exit code=0" in said


def test_the_menu_says_where_the_logs_are(capsys: pytest.CaptureFixture[str]) -> None:
    _ = menu.DOERS["logs"](cast("Asker", object()), Options())
    assert "logs" in capsys.readouterr().out
