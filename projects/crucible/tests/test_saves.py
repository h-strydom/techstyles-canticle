"""Several saves side by side: the files, the rows, and whose battle is paid."""

import base64
import json
import os
import time
import zlib
from itertools import count
from pathlib import Path
from typing import cast

import pytest
from melee_battles import PRICES
from run_rules import opened
from test_screen import DUELS, FRANKS
from test_session import game_writes, mark_in, player_folder

from crucible.civs.origins import origins
from crucible.melee import save_file
from crucible.melee.save import Save
from crucible.mixing import change
from crucible.mixing.have import have, main_civ, owned
from crucible.mixing.model import Mixing
from crucible.saves import transfer
from crucible.saves.shelf import KEPT_DAYS, Shelf
from crucible.scenario_players import library_civ
from crucible.screen import choose, shown
from crucible.screen.board import Cards
from crucible.screen.desk import Desk
from crucible.screen.melee import Melee
from crucible.session import Session
from interface_art.keep import PICTURES as ALL_PICTURES

PICTURES = {name for name in ALL_PICTURES if name.startswith("civs/")}


def desk_of(folder: Path, profile: Path | None = None) -> Desk:
    def table(path: Path) -> Melee:
        given = count(1)
        return Melee(Session(profile), FRANKS, DUELS, path, draw=lambda: next(given))

    return Desk(Shelf(folder), table, shown.Rows(Cards(FRANKS, PRICES), None))


def saved(folder: Path, name: str) -> Save:
    found = Shelf(folder).read(name).save
    assert found
    return found


def test_the_one_save_of_before_becomes_the_first_with_all_that_it_holds(tmp_path: Path) -> None:
    save_file.write(Save(won=12, purse={"glory": 340, "shards:Franks": 5, "shards:Goths": 2}), tmp_path / "save.json")
    home = desk_of(tmp_path).home()
    [row] = home.saves
    assert (row.glory, row.shards, row.problem, home.last) == (340, 7, "", row.id)
    assert "12 wins" in row.about
    assert not (tmp_path / "save.json").exists()
    assert len(desk_of(tmp_path).home().saves) == 1  # a new start does not add it again


def test_a_file_that_cannot_be_read_stays_and_does_not_block_the_others(tmp_path: Path) -> None:
    _ = (tmp_path / "save.json").write_text("{half", encoding="utf-8")
    desk = desk_of(tmp_path)
    good = desk.new_game().last
    home = desk.home()
    [bad] = [row for row in home.saves if row.id != good]
    assert bad.problem
    assert home.last == good
    assert Shelf(tmp_path).path(bad.id).read_text(encoding="utf-8") == "{half"
    assert not desk.open(bad.id).opened
    assert not desk.export(bad.id).text
    assert desk.rename(bad.id, "Mine").saves == home.saves
    assert [row.id for row in desk.delete(bad.id).saves] == [good]


@pytest.mark.parametrize("content", ['{"version": 99}', '{"version": 1, "mixing": 3}'])
def test_each_fault_of_a_file_has_its_row(tmp_path: Path, content: str) -> None:
    (tmp_path / "saves").mkdir()
    _ = (tmp_path / "saves" / "odd.json").write_text(content, encoding="utf-8")
    home = desk_of(tmp_path).home()
    assert [bool(row.problem) for row in home.saves] == [True]
    assert not home.last


def test_the_row_of_a_later_version_says_so_and_the_file_stays(tmp_path: Path) -> None:
    (tmp_path / "saves").mkdir()
    content = '{"version": 99, "a_later": "form"}'
    path = tmp_path / "saves" / "later.json"
    _ = path.write_text(content, encoding="utf-8")
    desk = desk_of(tmp_path)

    [row] = desk.home().saves

    assert "newer" in row.problem
    assert "damaged" not in row.problem
    assert not desk.open(row.id).opened
    assert path.read_text(encoding="utf-8") == content


def test_names_are_numbered_and_changed(tmp_path: Path) -> None:
    desk = desk_of(tmp_path)
    first, second = desk.new_game().last, desk.new_game().last
    assert [(row.id, row.name) for row in desk.home().saves] == [(second, "Britons 2"), (first, "Britons")]
    _ = desk.rename(first, "  Hard\tmode   only " + "x" * 80)
    assert saved(tmp_path, first).name.startswith("Hardmode only x")
    assert len(saved(tmp_path, first).name) <= shown.NAME_LENGTH
    _ = desk.rename(second, "   ")
    assert saved(tmp_path, second).name == "Britons 2"
    assert desk.open(first).last == first  # the one that Continue opens
    assert desk_of(tmp_path).home().last == first


def test_a_save_that_is_not_there_is_not_opened(tmp_path: Path) -> None:
    desk = desk_of(tmp_path)
    home = desk.open("../save")
    assert not home.opened
    assert home.said
    assert desk.delete("../save").saves == ()
    with pytest.raises(KeyError):
        _ = desk.table()


def test_a_deleted_save_stays_its_days_in_the_recycle_folder(tmp_path: Path) -> None:
    desk = desk_of(tmp_path)
    old, young = desk.new_game().last, desk.new_game().last
    for name in (old, young):
        os.utime(Shelf(tmp_path).path(name), (0, 0))  # a save that was not touched for long
        assert name not in [row.id for row in desk.delete(name).saves]
    with pytest.raises(KeyError):
        _ = desk.table()
    recycled = tmp_path / "recycle"
    past = time.time() - (KEPT_DAYS + 1) * 24 * 3600
    os.utime(recycled / f"{old}.json", (past, past))
    _ = desk_of(tmp_path)
    assert [each.stem for each in recycled.iterdir()] == [young]


def test_an_export_comes_back_as_one_more_save(tmp_path: Path) -> None:
    desk = desk_of(tmp_path)
    name = desk.new_game().last
    _ = desk.table().screen()  # a battle on the table
    original = saved(tmp_path, name)
    text = desk.export(name).text
    assert text.startswith("CRUCIBLE2:")
    wrapped = "\n".join(text[at : at + 40] for at in range(0, len(text), 40))
    home = desk.import_text(f"  {wrapped}\n")
    assert home.added
    assert sorted(row.name for row in home.saves) == ["Britons", "Britons 2"]
    [copy] = [row.id for row in home.saves if row.id != name]
    assert saved(tmp_path, copy).current == original.current
    assert saved(tmp_path, name) == original


def test_a_battle_that_is_out_is_not_taken_along(tmp_path: Path) -> None:
    profile = player_folder(tmp_path / "player")
    desk = desk_of(tmp_path, profile.folder)
    name = desk.new_game().last
    _ = desk.table().screen()
    _ = desk.play()
    assert saved(tmp_path, name).playing
    read = transfer.read(desk.export(name).text)
    assert (read.playing, read.mark) == (None, 0)


def test_a_run_of_a_theme_that_is_gone_is_left_out_of_an_import_and_said(tmp_path: Path) -> None:
    desk = desk_of(tmp_path)
    old = whole()
    run = cast("dict[str, object]", json.loads(json.dumps(_stored_run())))
    old["run"] = run | {"theme": "a theme that is gone"}
    old["runs"] = 1
    said = desk.import_text(packed(old)).said
    assert said.startswith("Added ")
    assert "run" in said
    assert transfer.read(packed(old)).run is None
    assert transfer.read(packed(old)).runs == 1


def _stored_run() -> object:
    text = transfer.export(opened()).removeprefix(transfer.TAG)
    return cast("dict[str, object]", json.loads(zlib.decompress(base64.urlsafe_b64decode(text))))["run"]


def packed(value: object) -> str:
    return transfer.TAG + base64.urlsafe_b64encode(zlib.compress(json.dumps(value).encode())).decode()


def whole() -> dict[str, object]:
    text = transfer.export(Save(purse={"glory": 1})).removeprefix(transfer.TAG)
    return cast("dict[str, object]", json.loads(zlib.decompress(base64.urlsafe_b64decode(text))))


GOOD = transfer.export(Save())
BATTLE = {"number": 1, "seed": 1, "difficulty": "hard", "potential": 0, "side": "alone", "ally": ""}
NOTHING: dict[str, object] = {"globals": list[object](), "boons": list[object](), "goal": "conquer"}
ENEMY: dict[str, object] = {"civ": "Franks", "curses": list[object]()}
CROWD: dict[str, object] = {**BATTLE, **NOTHING, "enemies": [ENEMY] * 500}
BOON: dict[str, object] = {"id": "b", "name": "B", "level": 1, "points": 10}


@pytest.mark.parametrize(
    ("text", "why"),
    [
        ("", "nothing to import"),
        ("hello", transfer.NOT_A_SAVE),
        ("CRUCIBLE1.eJyrVkrLz1eyUkpKLFKqBQA", "old Crucible"),
        ("CRUCIBLE3:eJyrVkrLz1eyUkpKLFKqBQA", transfer.NEWER),
        (packed({**whole(), "version": save_file.VERSION + 1}), transfer.NEWER),
        (packed({**whole(), "version": "1"}), transfer.NOT_A_SAVE),
        (packed([1]), transfer.NOT_A_SAVE),
        (GOOD[:-20], transfer.CUT),
        (GOOD[:30] + "!" + GOOD[31:], transfer.DAMAGED),
        (GOOD + "AAAAAAAA", transfer.DAMAGED),
        (transfer.TAG + base64.urlsafe_b64encode(b"not packed at all").decode(), transfer.DAMAGED),
        (packed({**whole(), "won": "7"}), transfer.DAMAGED),
        (packed({**whole(), "won": 1.5}), transfer.DAMAGED),
        (packed({**whole(), "won": 10**30}), transfer.DAMAGED),
        (packed({**whole(), "name": "x" * 1000}), transfer.DAMAGED),
        (packed({**whole(), "potential_max": 10**6}), transfer.DAMAGED),
        (packed({**whole(), "current": CROWD}), transfer.DAMAGED),
        (packed({**whole(), "purse": [1]}), transfer.DAMAGED),
        (packed({**whole(), "items": [1]}), transfer.DAMAGED),
        (packed("x" * (transfer.MAX_UNPACKED + 1)), transfer.TOO_LARGE),
        (transfer.TAG + "A" * transfer.MAX_TEXT, transfer.TOO_LARGE),
    ],
)
def test_what_is_no_save_is_refused_with_its_reason(tmp_path: Path, text: str, why: str) -> None:
    home = desk_of(tmp_path).import_text(text)
    assert why in home.said
    assert not home.added
    assert not Shelf(tmp_path).names()


def test_a_name_and_a_time_from_elsewhere_are_not_taken_as_they_are(tmp_path: Path) -> None:
    desk = desk_of(tmp_path)
    home = desk.import_text(packed({**whole(), "name": "../con:\n", "played": "9999-01-01T00:00:00+00:00"}))
    [row] = home.saves
    assert "\n" not in row.name
    assert "not played" in row.about
    offered = desk.file_name(row.id)
    assert offered.endswith(transfer.ENDING)
    assert not {"/", "\\"} & set(offered)


@pytest.mark.parametrize("name", ["con", "NUL.save", "...", '<>:"/\\|?*'])
def test_a_name_that_no_file_can_have_gives_another(name: str) -> None:
    assert shown.file_stem(name) == "save"


def test_a_file_is_written_and_chosen(tmp_path: Path) -> None:
    desk = desk_of(tmp_path / "data")
    name = desk.new_game().last
    assert desk.export_to(name, None).said
    path = tmp_path / "mine.crucible"
    assert path.name in desk.export_to(name, path).said
    assert desk.import_file(path).added
    assert not desk.import_file(None).added
    assert desk.import_file(tmp_path / "gone").said
    _ = path.write_bytes(b"CRUCIBLE2:" + b"A" * transfer.MAX_TEXT)
    assert desk.import_file(path).said == transfer.TOO_LARGE
    assert desk.export_to(name, tmp_path / "no folder" / "x").said
    assert not desk.export("gone").text
    assert desk.export_to("gone", path).said


def two_saves(tmp_path: Path):
    profile = player_folder(tmp_path / "player")
    desk = desk_of(tmp_path / "data", profile.folder)
    first = desk.new_game().last
    second = desk.new_game().last
    assert desk.open(first).opened
    _ = desk.table().screen()
    assert desk.play().state == "waiting"
    return profile, desk, first, second


def test_the_result_of_a_battle_is_paid_to_the_save_that_it_belongs_to(tmp_path: Path) -> None:
    profile, desk, first, second = two_saves(tmp_path)
    mark = mark_in(profile)
    game_writes(profile, mark, 1, 1, 2, 30, 0, 0)
    _ = desk.open(second)
    assert desk.table().match().state == "none"
    _ = desk.table().screen()
    refused = desk.play()
    assert refused.state == "refused"
    assert "Britons" in refused.lines[0]
    assert mark_in(profile) == mark  # the running battle keeps its place
    game_writes(profile, mark, 0, 0, 1, 600, 0, 1)
    assert desk.play().state == "waiting"
    assert saved(tmp_path / "data", first).won == 1
    assert saved(tmp_path / "data", second).won == 0
    _ = desk.open(first)
    assert desk.table().match().state == "won"  # and the player still sees it


def test_a_battle_that_the_game_never_started_gives_its_place_up(tmp_path: Path) -> None:
    profile, desk, first, second = two_saves(tmp_path)
    _ = desk.open(second)
    _ = desk.table().screen()
    assert desk.play().state == "waiting"
    assert saved(tmp_path / "data", first).playing is None
    assert saved(tmp_path / "data", first).current
    game_writes(profile, mark_in(profile), 0, 0, 1, 600, 0, 1)
    _ = desk.home()
    assert saved(tmp_path / "data", second).won == 1
    assert saved(tmp_path / "data", first).won == 0


def test_what_cannot_be_written_or_moved_is_told(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    desk = desk_of(tmp_path)
    name = desk.new_game().last
    text = desk.export(name).text

    def full(*_: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(save_file, "write", full)
    monkeypatch.setattr(Shelf, "recycle", full)
    for home in (desk.new_game(), desk.import_text(text), desk.delete(name)):
        assert "disk full" in home.said
        assert [row.id for row in home.saves] == [name]


def test_an_old_save_that_cannot_be_moved_is_told_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def held(_: Shelf) -> None:
        raise OSError("held by another program")

    monkeypatch.setattr(Shelf, "adopt", held)
    desk = desk_of(tmp_path)
    assert "held" in desk.home().said
    assert not desk.home().said


def test_a_new_game_plays_the_civilization_that_was_chosen(tmp_path: Path) -> None:
    profile = player_folder(tmp_path / "player")
    desk = desk_of(tmp_path, profile.folder)
    home = desk.new_game("Maya")
    [row] = home.saves
    assert (row.name, row.civ, row.art) == ("Maya", "Maya", "maya")
    assert desk.new_game("Maya").saves[0].name == "Maya 2"
    assert desk.table().screen().own.name == "Maya"
    assert desk.play().state == "waiting"
    assert desk_of(tmp_path).home().saves[0].civ == "Maya"


def test_a_new_game_with_no_civilization_of_ours_makes_no_save(tmp_path: Path) -> None:
    home = desk_of(tmp_path).new_game("Atlanteans")
    assert not home.opened
    assert home.said
    assert not Shelf(tmp_path).names()


def test_every_civilization_can_be_chosen_shown_and_written_into_a_scenario() -> None:
    choice = choose.choice()
    assert choice.first in choose.civs()
    assert len(choice.civs) == len(PICTURES)
    for card in choice.civs:
        assert library_civ(card.name)  # the scenario knows it
        assert f"civs/{card.art}" in PICTURES
        assert card.topics
        assert origins()[card.name].region in card.about
        said = [line for topic in card.topics for line in topic.lines]
        assert said
        assert not [line for line in said if "Only of use" in line or "Only for a" in line]


@pytest.mark.parametrize("place", ["mixing", "enemy"])
def test_an_import_with_a_civilization_that_there_is_none_of_is_refused(tmp_path: Path, place: str) -> None:
    raw = whole()
    if place == "mixing":
        raw["mixing"] = {**cast("dict[str, object]", raw["mixing"]), "civ": "Atlanteans"}
    else:
        enemy: dict[str, object] = {"civ": "Atlanteans", "curses": list[object]()}
        raw["current"] = {**BATTLE, **NOTHING, "enemies": [enemy]}
    home = desk_of(tmp_path).import_text(packed(raw))
    assert home.said == transfer.DAMAGED
    assert not Shelf(tmp_path).names()


def test_a_save_of_the_former_version_gets_in_with_its_civilization(tmp_path: Path) -> None:
    save_file.write(Save(won=4, purse={"glory": 90}), tmp_path / "save.json")
    old = cast("dict[str, object]", json.loads((tmp_path / "save.json").read_text(encoding="utf-8")))
    del old["name"], old["played"]
    old["version"] = 1
    old["mixing"] = {"civ": "Franks", "seed": 3, "mixes": [], "current": 0, "owned": {}, "offer": []}
    _ = (tmp_path / "save.json").write_text(json.dumps(old), encoding="utf-8")
    [row] = desk_of(tmp_path).home().saves
    assert not row.problem
    assert (row.civ, row.glory) == ("Franks", 90)


def test_the_main_civilization_stays_when_another_is_changed_on_your_civs() -> None:
    save = Save(mixing=Mixing(civ="Franks", unlocked=("Maya",)))
    changed = change.choose(save, have(save.mixing, choose.civs()), "Maya")
    assert changed.mixing.civ == "Maya"
    assert main_civ(changed.mixing) == "Franks"
    assert owned(changed.mixing) == {"Franks", "Maya"}


def with_battle(**more: object) -> str:
    """An export with a battle whose Boon, or whose other values, are made up."""
    boon = {"id": "b", "name": "B", "level": 1, "points": 10} | more
    battle = {**BATTLE, **NOTHING, "enemies": [ENEMY], "boons": [boon]}
    return packed({**whole(), "current": battle})


@pytest.mark.parametrize(
    "text",
    [
        with_battle(points=10**12),
        with_battle(level=10**12),
        with_battle(points=-100),
        with_battle(level=0),
        packed({**whole(), "potential_max": -1}),
        packed({**whole(), "current": {**BATTLE, **NOTHING, "potential": -1, "enemies": [ENEMY]}}),
        packed({**whole(), "current": {**BATTLE, **NOTHING, "enemies": [ENEMY], "boons": [BOON] * 500}}),
        packed({**whole(), "upgrades": {"drill": 10**12}}),
    ],
)
def test_a_number_that_no_battle_has_is_refused(text: str) -> None:
    with pytest.raises(transfer.RefusedError):
        _ = transfer.read(text)


def test_a_battle_as_the_game_rolls_it_is_imported() -> None:
    assert transfer.read(with_battle()).current


def unwritable(monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(_save: Save, _path: Path) -> None:
        raise OSError("disk is full")

    monkeypatch.setattr(save_file, "write", refuse)


def test_a_new_name_that_could_not_be_written_is_told(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    desk = desk_of(tmp_path)
    name = desk.new_game("Britons").saves[0].id
    unwritable(monkeypatch)
    assert "disk is full" in desk.rename(name, "Another").said


def test_the_save_of_before_that_moved_is_not_said_to_be_where_it_was(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    save_file.write(Save(won=3), tmp_path / "save.json")
    unwritable(monkeypatch)
    home = desk_of(tmp_path).home()
    assert len(home.saves) == 1
    assert not (tmp_path / "save.json").exists()
    assert not home.said
