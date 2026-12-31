"""The menu grows with the save: nothing is in it before there is something to do there."""

import json
from pathlib import Path
from typing import cast

import pytest
from test_fought import fought
from test_glory import seen
from test_saves import desk_of

from crucible.melee import glory, save_file
from crucible.melee.entries import CIVILISATIONS, GLORY, HISTORY, STORE, YOUR_CIVS, entries
from crucible.melee.save import Save
from crucible.mixing.model import Mixing


@pytest.fixture(autouse=True)
def _sold(monkeypatch: pytest.MonkeyPatch) -> None:  # pyright: ignore[reportUnusedFunction] pytest calls it
    found = seen(glory.upgrades())
    monkeypatch.setattr(glory, "upgrades", lambda: found)


def test_a_new_save_has_no_further_entry() -> None:
    assert entries(Save()) == ()


def test_each_entry_comes_with_the_first_of_what_it_takes() -> None:
    assert entries(Save(purse={"glory": 5})) == (STORE, GLORY)
    assert entries(Save(purse={"shards:Franks": 1})) == (STORE, CIVILISATIONS)
    assert entries(Save(purse={"region:Nordic": 1})) == (STORE, CIVILISATIONS)
    assert entries(Save(mixing=Mixing(civ="Goths", unlocked=("Franks",)))) == (YOUR_CIVS, STORE, CIVILISATIONS)
    assert entries(Save(purse={"crowns": 1})) == ()  # the Crown Shop is not built


def test_an_entry_stays_when_the_purse_is_empty_again() -> None:
    assert entries(Save(purse={"glory": 0, "shards:Franks": 0})) == (STORE, CIVILISATIONS, GLORY)


def test_an_older_save_shows_what_it_earned_already(tmp_path: Path) -> None:
    save_file.write(Save(won=3, purse={"glory": 90, "shards:Franks": 4}), tmp_path / "save.json")
    old = cast("dict[str, object]", json.loads((tmp_path / "save.json").read_text(encoding="utf-8")))
    del old["opened"], old["upgrades"], old["mastered"]
    old["version"] = 1
    old["mixing"] = {"civ": "Goths"}
    _ = (tmp_path / "save.json").write_text(json.dumps(old), encoding="utf-8")
    desk = desk_of(tmp_path)
    _ = desk.open(desk.home().saves[0].id)
    menu = desk.table().screen().menu
    assert [entry.id for entry in menu] == [STORE, CIVILISATIONS, GLORY]
    assert all(entry.new for entry in menu)


def test_the_mark_of_an_entry_is_gone_once_it_was_opened(tmp_path: Path) -> None:
    save_file.write(Save(purse={"glory": 90}), tmp_path / "save.json")
    desk = desk_of(tmp_path)
    _ = desk.open(desk.home().saves[0].id)
    after = desk.table().opened(STORE, "no_such")
    assert [(entry.id, entry.new) for entry in after.menu] == [(STORE, False), (GLORY, True)]
    again = desk_of(tmp_path)
    _ = again.open(again.home().saves[0].id)
    assert not again.table().screen().menu[0].new


def test_history_comes_with_the_first_finished_battle() -> None:
    assert HISTORY not in entries(Save())
    assert HISTORY in entries(fought())
