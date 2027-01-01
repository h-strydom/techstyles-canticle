"""The game has one place for a battle: a run's battle that the game never reported gives it up, one it did keeps it."""

from dataclasses import replace
from itertools import count
from pathlib import Path

import pytest
from melee_battles import PRICES
from run_rules import RULES
from test_saves import saved
from test_screen import DUELS, FRANKS
from test_session import game_writes, mark_in, player_folder

from crucible import game_folder
from crucible.saves.shelf import Shelf
from crucible.screen import shown
from crucible.screen.board import Cards
from crucible.screen.desk import Desk
from crucible.screen.melee import Melee
from crucible.session import SCENARIO, Session

WON = (0, 0, 1, 600, 0, 1)  # as game_writes takes a match
RUNNING = (1, 1, 2, 30, 0, 0)


def two_saves(tmp_path: Path) -> tuple[game_folder.Profile, Desk, str, str]:
    """Open two saves with a run each, and take the first run's battle of the first into the game."""
    profile = player_folder(tmp_path / "player")
    session = Session(profile.folder)  # one for all, as in the window

    def table(path: Path) -> Melee:
        given = count(1)
        return Melee(session, FRANKS, DUELS, path, draw=lambda: next(given))

    desk = Desk(Shelf(tmp_path / "data"), table, shown.Rows(Cards(FRANKS, PRICES), None), rules=RULES)
    names: list[str] = []
    for _ in range(2):
        names.append(desk.new_game().last)
        _ = desk.table().screen()
        desk.table().keep(replace(desk.table().kept(), runs=1))
        _ = desk.run().page()
    first, second = names
    _ = desk.open(first)
    assert desk.play_run().state == "waiting"
    return profile, desk, first, second


def out(tmp_path: Path, name: str) -> tuple[bool, bool]:
    """Say whether a battle of the Grand Melee and whether one of the run is out."""
    save = saved(tmp_path / "data", name)
    return save.playing is not None, bool(save.run and save.run.mark)


def stage(tmp_path: Path, name: str) -> int:
    run = saved(tmp_path / "data", name).run
    return run.stage if run else -1


@pytest.mark.parametrize("play", [Desk.play, Desk.play_run], ids=["melee", "run"])
def test_a_run_battle_never_reported_gives_its_place_to_another_save(tmp_path: Path, play: object) -> None:
    _, desk, first, second = two_saves(tmp_path)
    _ = desk.open(second)
    assert (desk.play() if play is Desk.play else desk.play_run()).state == "waiting"
    assert out(tmp_path, first) == (False, False)
    assert stage(tmp_path, first) == 0  # the run is still there, and nothing was lost
    assert out(tmp_path, second) == ((True, False) if play is Desk.play else (False, True))


def test_a_run_battle_that_the_game_reports_keeps_its_place(tmp_path: Path) -> None:
    profile, desk, first, second = two_saves(tmp_path)
    game_writes(profile, mark_in(profile), *RUNNING)
    _ = desk.open(second)
    assert desk.play().state == "refused"
    assert desk.play_run().state == "refused"
    assert out(tmp_path, first) == (False, True)


def test_a_run_battle_of_another_save_that_was_won_is_paid_before_its_place_goes(tmp_path: Path) -> None:
    profile, desk, first, second = two_saves(tmp_path)
    game_writes(profile, mark_in(profile), *WON)
    _ = desk.open(second)
    assert desk.play().state == "waiting"
    assert stage(tmp_path, first) == 1


def test_within_a_save_each_side_takes_the_place_of_a_battle_never_reported(tmp_path: Path) -> None:
    profile, desk, first, _ = two_saves(tmp_path)
    assert desk.play().state == "waiting"
    assert out(tmp_path, first) == (True, False)
    assert desk.play_run().state == "waiting"
    assert out(tmp_path, first) == (False, True)
    game_writes(profile, mark_in(profile), *WON)
    assert desk.run().match().state == "won"


def test_within_a_save_a_battle_that_the_game_reports_keeps_its_place(tmp_path: Path) -> None:
    profile, desk, first, _ = two_saves(tmp_path)
    game_writes(profile, mark_in(profile), *RUNNING)
    assert desk.play().state == "refused"
    assert out(tmp_path, first) == (False, True)
    _ = desk.run().drop()
    assert desk.play().state == "waiting"
    game_writes(profile, mark_in(profile), *RUNNING)
    assert desk.play_run().state == "refused"
    assert out(tmp_path, first) == (True, False)


def test_within_a_save_a_won_run_battle_is_paid_before_the_next_battle_is_written(tmp_path: Path) -> None:
    profile, desk, first, _ = two_saves(tmp_path)
    game_writes(profile, mark_in(profile), *WON)
    assert desk.play().state == "waiting"
    assert stage(tmp_path, first) == 1


def test_a_battle_stays_out_when_the_one_that_would_replace_it_cannot_be_written(tmp_path: Path) -> None:
    profile, desk, first, _ = two_saves(tmp_path)
    scenario = profile.scenario(SCENARIO)
    scenario.unlink()
    scenario.mkdir()  # nothing can be written over it
    assert desk.play().state == "refused"
    assert out(tmp_path, first) == (False, True)
