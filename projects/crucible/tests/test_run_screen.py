"""The page of a run, asked as the screen asks it, with sample data in the place of the game."""

from dataclasses import replace
from pathlib import Path

import pytest
from melee_battles import PRICES
from run_rules import RULES

from crucible.melee.model import Item
from crucible.melee.save import Save
from crucible.screen.melee import Melee
from crucible.screen.run import RunTable
from crucible.session import Session


def table(tmp_path: Path, save: Save) -> tuple[Melee, RunTable]:
    melee = Melee(Session(None), RULES.pool, PRICES, tmp_path / "save.json", sample=True, runs=True)
    melee.keep(save)
    return melee, RunTable(melee, RULES, sample=True)


def test_without_a_due_run_the_page_says_so(tmp_path: Path) -> None:
    _, run = table(tmp_path, Save())
    page = run.page()
    assert page.theme is None
    assert "Every 3 wins" in page.said


def test_a_due_run_is_rolled_when_the_page_is_opened(tmp_path: Path) -> None:
    melee, run = table(tmp_path, Save(runs=1))
    page = run.page()
    assert page.theme
    assert [each.numeral for each in page.battles] == ["I", "II", "III", "IV", "V"]
    assert [bool(each.boss) for each in page.battles] == [False] * 4 + [True]
    assert page.action == "Start the run"
    assert not page.fixed
    assert melee.kept().run
    assert run.page() == page  # opening it again changes nothing


def test_the_difficulty_is_set_until_the_run_is_started(tmp_path: Path) -> None:
    _, run = table(tmp_path, Save(runs=1))
    _ = run.page()
    assert run.difficulty(0).difficulty == 0
    assert run.play().state == "waiting"
    after = run.difficulty(1)
    assert after.difficulty == 0
    assert after.said  # it says why
    assert after.fixed


def test_a_won_battle_is_told_and_then_a_boon_is_picked(tmp_path: Path) -> None:
    melee, run = table(tmp_path, Save(runs=1))
    _ = run.page()
    _ = run.play()
    end = run.pretend("won")
    assert end.state == "won"
    assert end.paid
    assert run.match() == end  # until it was seen
    assert run.seen().state == "none"
    page = run.page()
    assert len(page.offer) == 3
    assert page.offer_title == "Battle I is won: pick a boon"
    assert page.battles[0].won
    after = run.pick(page.offer_number, 0)
    assert not after.offer
    assert len(after.held) == 1
    assert after.action == "Play battle II"
    assert melee.kept().run


def test_a_lost_battle_ends_the_run(tmp_path: Path) -> None:
    melee, run = table(tmp_path, Save(runs=1))
    _ = run.page()
    _ = run.play()
    assert run.pretend("lost").title == "The run is lost"
    _ = run.seen()
    assert melee.kept().run is None
    assert melee.kept().runs == 0


def test_without_a_winner_the_loss_is_the_players_word(tmp_path: Path) -> None:
    melee, run = table(tmp_path, Save(runs=1))
    _ = run.page()
    _ = run.play()
    assert run.pretend("no result").state == "void"
    assert run.take_loss().state == "lost"
    assert melee.kept().run is None


def test_giving_up_waiting_costs_nothing(tmp_path: Path) -> None:
    melee, run = table(tmp_path, Save(runs=1))
    _ = run.page()
    _ = run.play()
    assert run.drop().state == "none"
    assert melee.kept().runs == 1
    assert melee.kept().run


def test_an_item_of_a_won_run_is_picked_before_the_next_is_rolled(tmp_path: Path) -> None:
    prizes = (Item(1, "hard", 3), Item(2, "hard", 3))
    melee, run = table(tmp_path, replace(Save(runs=1), prizes=prizes))
    page = run.page()
    assert page.prizes == 2
    assert page.theme is None
    assert run.claim(1).prizes == 0
    assert not melee.kept().prizes


@pytest.mark.parametrize(("save", "shown"), [(Save(), False), (Save(won=3), True), (Save(runs=1), True)])
def test_the_menu_has_the_crucible_from_the_first_run_on(tmp_path: Path, save: Save, *, shown: bool) -> None:
    melee, _ = table(tmp_path, save)
    wins = melee.screen().wins
    assert wins
    assert wins.crucible is shown


def test_a_battle_that_was_rolled_anew_is_named(tmp_path: Path) -> None:
    melee, run = table(tmp_path, Save(runs=1))
    _ = run.page()
    kept = melee.kept()
    assert kept.run
    melee.keep(replace(kept, run=replace(kept.run, redone=(2,))))
    assert "Battle III could not be made as shown" in run.page().said
