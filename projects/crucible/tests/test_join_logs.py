"""What exists only with the logs and the runs together, asked through the real table, and saves of both versions."""

from pathlib import Path

import pytest
from test_joined import Game
from test_saves import desk_of

import logbook
from crucible.melee import save_file
from crucible.saves.shelf import Shelf
from logbook import book


@pytest.fixture
def log(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    file = logbook.start("crucible", tmp_path / "logs", "1192-test")
    assert file
    yield file
    book.close()


def test_the_battle_of_a_run_leaves_its_rolls_its_choices_and_its_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, log: Path
) -> None:
    game = Game(tmp_path, monkeypatch, 7, {"swaps": 1})
    _ = game.table.run_page()
    run = game.save().run
    assert run
    _ = game.table.run_crown("swaps", "0")
    game.win("moderate")
    for _times in range(3):
        _ = game.table.run_match()

    said = log.read_text(encoding="utf-8")
    assert "run rolled" in said
    assert run.theme in said
    assert "run changed field=swaps" in said
    assert "run changed field=picks" in said
    assert said.count("call=run_match") < 4  # asked every second by the page
    (battle,) = log.with_suffix("").iterdir()
    assert {"plan.json", "save-before.json", "save-after.json", "report.xsdat"} <= {p.name for p in battle.iterdir()}


@pytest.mark.parametrize("version", ["weekend", "join3"])
def test_a_save_of_the_version_before_opens_and_shows_its_pages(version: str, tmp_path: Path) -> None:
    content = (Path(__file__).parent / "data" / f"save_{version}.json").read_bytes()
    before = save_file.parse(content)
    desk = desk_of(tmp_path)
    name = Shelf(tmp_path).add(before)

    assert desk.open(name).opened
    assert desk.table().screen().board is not None
    after = desk.table().kept()
    assert (after.purse, len(after.battles), after.run) == (before.purse, len(before.battles), before.run)
