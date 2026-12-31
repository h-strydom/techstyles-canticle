import inspect
import sys
import threading
from pathlib import Path

import pytest
from melee_battles import PRICES
from test_screen import FRANKS
from test_session import game_writes, mark_in, player_folder
from won_battle import win

import logbook
from crucible import __main__ as program
from crucible import data_folder, melee_log, release
from crucible.door_log import logged
from crucible.screen import start
from crucible.screen.melee import Melee
from crucible.session import SCENARIO, Session
from logbook import book


@pytest.fixture
def log(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    file = logbook.start("crucible", tmp_path / "logs", "test")
    assert file
    yield file
    book.close()


def test_a_battle_leaves_what_it_takes_to_play_it_again(tmp_path: Path, log: Path) -> None:
    profile = player_folder(tmp_path / "player")
    melee = Melee(Session(profile.folder), FRANKS, PRICES, tmp_path / "save.json", draw=lambda: 5)
    assert win(melee, profile).state == "won"

    (battle,) = log.with_suffix("").iterdir()
    assert {"plan.json", "save-before.json", "save-after.json", "report.xsdat"} <= {p.name for p in battle.iterdir()}
    assert any(p.suffix == ".aoe2scenario" for p in battle.iterdir())
    said = log.read_text(encoding="utf-8")
    assert "seed=5" in said
    assert "battle paid" in said


def test_a_door_call_is_written_and_offered_to_the_page_as_before(log: Path) -> None:
    @logged
    class Offered:
        def open(self, name: str) -> dict[str, object]:
            return {"said": f"no save {name}"}

        def broken(self) -> None:
            raise KeyError("gone")

    offered = Offered()
    assert inspect.getfullargspec(offered.open).args == ["self", "name"]
    _ = offered.open("mine")
    with pytest.raises(KeyError):
        offered.broken()

    said = log.read_text(encoding="utf-8")
    assert "call=open" in said
    assert "no save mine" in said
    assert "Traceback" in said


def test_a_start_of_the_program_leaves_a_log_where_it_belongs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    monkeypatch.setattr(start, "results_folder", lambda: tmp_path / "repository")
    monkeypatch.setattr(program, "main", lambda: 3)
    monkeypatch.setattr(sys, "argv", ["crucible"])
    hooks = sys.excepthook, threading.excepthook

    assert program.run() == 3
    book.close()
    sys.excepthook, threading.excepthook = hooks

    (file,) = (tmp_path / "repository" / "logs").glob("*.log")
    assert "exit code=3" in file.read_text(encoding="utf-8")


def test_the_packed_program_names_itself_packed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    assert program.logs_folder().parent == data_folder.find()
    assert release.packed_name().endswith("packed")


def test_a_battle_that_stays_open_keeps_its_first_and_its_latest_report(tmp_path: Path, log: Path) -> None:
    profile = player_folder(tmp_path / "player")
    melee = Melee(Session(profile.folder), FRANKS, PRICES, tmp_path / "save.json", draw=lambda: 5)
    _ = melee.screen()
    _ = melee.play()
    mark = mark_in(profile)
    written: list[bytes] = []
    for second in (30, 300):
        game_writes(profile, mark, 1, 1, 2, second, 0, 0)
        written.append(profile.report(SCENARIO).read_bytes())
        assert melee.match().state == "playing"
    melee_log.end()

    (battle,) = log.with_suffix("").iterdir()
    assert [(battle / name).read_bytes() for name in ("report-first.xsdat", "report.xsdat")] == written
