"""All In, where Greedy or the difficulty control leaves it no step to go, and what the dialog offers before a start."""

from dataclasses import replace

import pytest
from run_rules import RULES, due

from crucible.melee.model import Chosen
from crucible.melee.progress import Result
from crucible.melee.save import Save
from crucible.mixing.model import Mixing
from crucible.run import crown, progress
from crucible.run.wild import GREEDY
from crucible.screen import run_crown
from crucible.screen.run import NUMERALS

_GREEDY = Chosen(GREEDY, "Greedy", 1, 30)


def _with(**levels: int) -> Save:
    return progress.open_run(Save(runs=1, upgrades=levels), RULES, 1)


def _won_one(save: Save, difficulty: str) -> Save:
    save = progress.play(save, RULES)
    assert save.run
    return progress.settle(save, Result(save.run.mark, won=True, difficulty=difficulty), RULES)[0]


def _greedy_card(save: Save) -> Save:
    """Put Greedy among the cards that wait, and take it."""
    assert save.run
    run = replace(save.run, cards=(_GREEDY,), more=0)
    return progress.pick(replace(save, run=run), run.stage, 0, RULES)


def test_greedy_gives_all_in_back_where_it_leaves_no_step_higher() -> None:
    save = crown.all_in(progress.set_difficulty(_with(all_in=1), "hardest"), RULES, 1)

    save = _greedy_card(_won_one(save, "hardest"))

    assert save.run
    assert save.run.all_in == 0  # not spent
    assert progress.next_difficulty(save.run) == "extreme"
    with pytest.raises(ValueError, match="higher"):
        _ = crown.all_in(save, RULES, 1)
    assert not [each for each in run_crown.actions(save, RULES, NUMERALS) if each.id == "all_in"]


def test_all_in_does_not_double_a_battle_that_it_cannot_raise() -> None:
    """A save from before this can still hold it so."""
    plain = _greedy_card(_won_one(progress.set_difficulty(_with(), "hardest"), "hardest"))
    assert plain.run
    stuck = replace(plain, run=replace(plain.run, all_in=2))

    def paid(save: Save) -> int:
        save = progress.play(save, RULES)
        assert save.run
        _, rewards = progress.settle(save, Result(save.run.mark, won=True, difficulty="extreme"), RULES)
        return sum(each.amount for each in rewards if not each.item)

    assert paid(stuck) == paid(plain)


@pytest.mark.parametrize("shown", ["moderate", "hard", "extreme"])
def test_the_difficulty_that_is_chosen_is_the_one_shown_with_all_in_on_the_next_battle(shown: str) -> None:
    save = crown.all_in(_with(all_in=1), RULES, 0)
    assert save.run

    save = progress.set_difficulty(save, progress.chosen_difficulty(save.run, shown))

    assert save.run
    assert progress.next_difficulty(save.run) == shown
    assert save.run.all_in == 1


def test_all_in_on_a_later_battle_does_not_move_the_control() -> None:
    save = crown.all_in(_with(all_in=1), RULES, 2)
    assert save.run

    assert progress.chosen_difficulty(save.run, "hard") == "hard"


def test_a_boon_before_the_first_battle_is_offered_for_the_chosen_civilization() -> None:
    save = progress.open_run(replace(due(), upgrades={"first_boon": 1}), RULES, 1)
    save = replace(save, mixing=Mixing(civ="Persians", main="Persians"))

    found = next(each for each in run_crown.actions(save, RULES, NUMERALS) if each.id == "first_boon")

    assert "elephant_master" in {each.id for each in found.choices}
