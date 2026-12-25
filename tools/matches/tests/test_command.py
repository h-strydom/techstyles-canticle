from collections.abc import Callable
from pathlib import Path

import pytest
from game_table import Table
from invented_game import Course, InventedGame

from matches import command
from matches.desktop import Settings
from matches.game import UnreachableError


@pytest.fixture
def start(monkeypatch: pytest.MonkeyPatch) -> Callable[..., int]:
    """Runs the command with an invented game in the place of the desktop."""

    def run(game: InventedGame, folder: Path, *arguments: str) -> int:
        settings = Settings(
            run=[], status=[], start=[], stop=[], window="", user_folder="", program="", store=str(folder)
        )

        def read_settings(_path: Path) -> Settings:
            return settings

        def desktop(_settings: Settings) -> InventedGame:
            return game

        monkeypatch.setattr(command, "read_settings", read_settings)
        monkeypatch.setattr(command, "Desktop", desktop)
        monkeypatch.setattr(command, "_runner_version", lambda: "a" * 40)
        return command.main(arguments)

    return run


type Start = Callable[..., int]


@pytest.fixture
def ready(table: Callable[..., Table]) -> Table:
    one = table(Course(), Course())
    place = one.store.folder / "references"
    place.mkdir(parents=True)
    for path in one.references.folder.iterdir():
        _ = (place / path.name).write_bytes(path.read_bytes())
    return one


def test_a_batch_from_the_command_line(ready: Table, start: Start, capsys: pytest.CaptureFixture[str]):
    assert start(ready.game, ready.store.folder, "run", str(ready.path)) == 0
    assert "win: result 1 after 200 s" in capsys.readouterr().out
    assert len(ready.lines) == 1


def test_the_time_of_the_runner_is_over(ready: Table, start: Start):
    assert start(ready.game, ready.store.folder, "run", str(ready.path), "--minutes", "0.0000001") == 3
    assert ready.lines == []


def test_learn_stores_a_part_of_the_screen(ready: Table, start: Start, tmp_path: Path):
    ready.game.screen = "lobby"
    assert start(ready.game, tmp_path / "new", "learn", "lobby", "ai-1=a person") == 0
    names = {path.name for path in (tmp_path / "new/references").iterdir()}
    assert names == {"lobby.png", "ai-a-person.png"}


def test_a_wrong_name_or_a_missing_reference_is_said(ready: Table, start: Start, capsys: pytest.CaptureFixture[str]):
    assert start(ready.game, ready.store.folder, "learn", "shop") == 2
    assert '"shop"' in capsys.readouterr().err
    (ready.store.folder / "references/menu.png").unlink()
    assert start(ready.game, ready.store.folder, "run", str(ready.path)) == 2
    assert "matches learn" in capsys.readouterr().err


def test_a_stop_by_hand(ready: Table, start: Start, monkeypatch: pytest.MonkeyPatch):
    def stop(_self: InventedGame) -> bytes:
        raise KeyboardInterrupt

    monkeypatch.setattr(InventedGame, "status", stop)
    assert start(ready.game, ready.store.folder, "run", str(ready.path)) == 130


def test_a_second_runner_is_refused(ready: Table, start: Start, capsys: pytest.CaptureFixture[str]):
    codes: list[int] = []

    def start_another() -> None:
        if not codes:
            codes.append(-1)
            codes.append(start(InventedGame([Course()]), ready.store.folder, "run", str(ready.path)))

    ready.game.on_wait = start_another
    assert start(ready.game, ready.store.folder, "run", str(ready.path)) == 0
    assert codes[1] == 2
    assert "already runs" in capsys.readouterr().err
    assert len(ready.lines) == 1
    assert start(ready.game, ready.store.folder, "run", str(ready.path)) == 0


def test_install_puts_our_map_into_the_game(start: Start, tmp_path: Path):
    game = InventedGame([])
    assert start(game, tmp_path, "install") == 0
    assert b"include_drs Arabia" in game.files["resources/_common/random-map-scripts/canticle-match.rms"]


def test_a_full_disk_and_a_silent_computer_end_with_a_message(
    ready: Table, start: Start, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    for problem in (OSError(28, "No space left"), UnreachableError("no answer")):

        def fail(_self: InventedGame, problem: Exception = problem) -> bytes:
            raise problem

        monkeypatch.setattr(InventedGame, "status", fail)
        assert start(ready.game, ready.store.folder, "run", str(ready.path)) == 2
        assert "Stopped: " in capsys.readouterr().err
