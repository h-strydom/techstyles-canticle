"""A battle of the run in a made-up game folder: what the game reports is read before anything ends or replaces it."""

from datetime import datetime
from pathlib import Path

import pytest
from melee_battles import PRICES
from run_rules import RULES
from test_screen import saved
from test_session import game_writes, mark_in, player_folder

from crucible import game_folder, report
from crucible.melee.save import Save
from crucible.screen.melee import Melee
from crucible.screen.run import RunTable
from crucible.session import SCENARIO, Session

WON = (0, 0, 1, 600, 0, 1)  # as game_writes takes a match
NO_WINNER = (0, 1, 0, 600, 0, 0)
LOST = (0, 0, 2, 600, 1, 0)


def started(tmp_path: Path) -> tuple[game_folder.Profile, Melee, RunTable]:
    """Take the first battle of a run into the game."""
    profile = player_folder(tmp_path / "player")
    melee = Melee(Session(profile.folder), RULES.pool, PRICES, tmp_path / "save.json")
    melee.keep(Save(runs=1))
    run = RunTable(melee, RULES)
    _ = run.page()
    assert run.play().state == "waiting"
    return profile, melee, run


def stage(tmp_path: Path) -> int:
    run = saved(tmp_path).run
    return run.stage if run else -1


def test_a_win_is_paid_when_the_battle_is_given_up(tmp_path: Path) -> None:
    profile, _, run = started(tmp_path)
    game_writes(profile, mark_in(profile), *WON)
    assert run.drop().state == "won"
    assert stage(tmp_path) == 1


def test_a_win_is_not_booked_as_a_loss(tmp_path: Path) -> None:
    profile, _, run = started(tmp_path)
    game_writes(profile, mark_in(profile), *NO_WINNER)
    assert run.match().state == "void"
    game_writes(profile, mark_in(profile), *WON)  # "Restart" in the game, and won
    assert run.take_loss().state == "won"
    assert stage(tmp_path) == 1


def test_a_win_is_paid_when_play_is_pressed_again(tmp_path: Path) -> None:
    profile, _, run = started(tmp_path)
    mark = mark_in(profile)
    game_writes(profile, mark, *WON)
    assert run.play().state == "won"
    assert stage(tmp_path) == 1
    assert mark_in(profile) == mark  # nothing was written


def test_play_on_the_battle_that_waits_writes_nothing(tmp_path: Path) -> None:
    profile, _, run = started(tmp_path)
    mark, written = mark_in(profile), profile.scenario(SCENARIO).stat().st_mtime_ns
    again = run.play()
    assert (again.state, again.watch) == ("waiting", True)
    assert (mark_in(profile), profile.scenario(SCENARIO).stat().st_mtime_ns) == (mark, written)
    game_writes(profile, mark, *WON)
    assert run.match().state == "won"


def test_play_does_not_replace_a_battle_that_runs_or_has_no_winner(tmp_path: Path) -> None:
    profile, _, run = started(tmp_path)
    mark = mark_in(profile)
    game_writes(profile, mark, 1, 1, 2, 30, 0, 0)
    assert run.play().state == "playing"
    game_writes(profile, mark, *NO_WINNER)
    assert run.play().state == "void"
    assert mark_in(profile) == mark


def test_a_battle_without_a_winner_is_loaded_again(tmp_path: Path) -> None:
    profile, _, run = started(tmp_path)
    mark = mark_in(profile)
    game_writes(profile, mark, *NO_WINNER)
    assert run.again().state == "waiting"
    assert mark_in(profile) != mark


def test_without_a_report_of_no_winner_nothing_is_a_loss(tmp_path: Path) -> None:
    profile, _, run = started(tmp_path)
    assert run.take_loss().state == "waiting"
    game_writes(profile, mark_in(profile), 1, 1, 2, 30, 0, 0)
    assert run.take_loss().state == "playing"
    assert stage(tmp_path) == 0


@pytest.mark.parametrize("won", [True, False])
def test_the_save_keeps_what_the_game_said_of_a_battle(tmp_path: Path, *, won: bool) -> None:
    profile, _, run = started(tmp_path)
    game_writes(profile, mark_in(profile), *(WON if won else LOST))
    assert run.match().state == ("won" if won else "lost")
    (kept,) = saved(tmp_path).run_battles
    assert (kept.length, kept.report, len(kept.players)) == (600, report.VERSION, 2)
    assert datetime.fromisoformat(kept.played).tzinfo
