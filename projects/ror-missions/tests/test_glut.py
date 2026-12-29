"""What lies unused becomes what is short (#4286).

Seen on Hard: in Siege in Canaan 6569 wood and 366 food to the end; in Naval Warfare the mirror of it, wood never above
135 and 2931 food; in Greece 2 no soldier beyond the largest wave while wood and gold lay there.
"""

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings, presses, rome_id

CANAAN, NAVAL, GREECE = ("ascent-of-egypt-12", 2), ("ascent-of-egypt-10", 2), ("glory-of-greece-2", 2)
HARD = "(difficulty <= 1)"


def _rules(mission: str, number: int) -> list[str]:
    return rules(script_for(load(MISSIONS[mission]), mission, number))


@pytest.mark.parametrize(("mission", "number"), [CANAAN, NAVAL, GREECE])
def test_on_hard_villagers_leave_what_lies_unused_for_what_is_short(mission: str, number: int) -> None:
    mine = _rules(mission, number)
    for source, short in (
        *(("wood", "food"), ("food", "wood"), ("gold", "food"), ("gold", "wood")),
        *(("food", "gold"), ("wood", "gold")),  # The Raid on Babylon: no gold, with 8040 food and 4043 wood.
    ):
        facts = (HARD, f"({source}-amount > 1000)", f"({short}-amount < 500)")
        assert [r for r in mine if all(f in r for f in facts) and f"(set-goal gl-moved-{source}-{short} 1)" in r]


@pytest.mark.parametrize(("mission", "number"), [CANAAN, NAVAL, GREECE])
def test_no_farm_is_built_on_hard_while_food_piles_up(mission: str, number: int) -> None:
    farms = [r for r in _rules(mission, number) if f"(build {rome_id('Farm')})" in r or "(build farm-first)" in r]
    assert farms
    for rule in farms:
        assert "(or (food-amount < 1000) (difficulty >= 2))" in rule, rule


@pytest.mark.parametrize(("mission", "number"), [CANAAN, GREECE])
def test_on_hard_a_further_house_comes_before_the_room_runs_out(mission: str, number: int) -> None:
    mine = _rules(mission, number)
    facts = (HARD, "(wood-amount >= 1000)", "(housing-headroom < 10)", "(build house-first)")
    assert [r for r in mine if all(f in r for f in facts)]


def test_who_wins_by_his_food_gets_none_faster() -> None:
    """Lower Egypt in Farming wins at 2000 food, so nothing moves his gatherers to it."""
    assert not [
        r
        for r in _rules("ascent-of-egypt-6", 2)
        if "gl-moved-" in r or ("(difficulty >= 2)" in r and "(food-amount < 1000)" in r)
    ]


@pytest.mark.parametrize(("mission", "number"), [CANAAN, GREECE])
def test_soldiers_wait_for_villagers_only_while_food_is_short(mission: str, number: int) -> None:
    """In Greece 2 nobody was trained beyond the largest wave: 29 of 36 villagers, and 780 food unused."""
    assert [r for r in _rules(mission, number) if "(food-amount >= 500)" in r and "(set-goal gl-spare-at 0)" in r]


ALL = [(mission, int(number)) for mission, players in all_settings().items() for number in players]


@pytest.mark.parametrize(("mission", "number"), ALL)
def test_everything_new_is_for_hard_alone(mission: str, number: int) -> None:
    for rule in _rules(mission, number):
        facts = rule.partition("=>")[0]
        if "(set-goal gl-spare-at 0)" in rule and "-amount" in facts:
            assert HARD in facts, rule
        if "gl-moved-" in rule and ("-amount > 1000)" in facts or "(build house-first)" in rule):
            assert HARD in facts, rule


@pytest.mark.parametrize(("mission", "number"), ALL)
def test_who_is_calm_keeps_the_economy_that_you_know(mission: str, number: int) -> None:
    """Trade, Coup and Holy Man: their attacks do not press, and they grew no larger by it."""
    if presses(all_settings()[mission][str(number)]):
        return
    text = "\n".join(_rules(mission, number))
    assert "(difficulty >= 2))" not in text
    assert "-amount > 1000)" not in text


@pytest.mark.parametrize(("mission", "number"), [CANAAN, GREECE])
def test_on_hard_who_moved_to_wood_or_gold_comes_back_only_well_above_it(mission: str, number: int) -> None:
    """Moved below 500 and back above 500, he moved 14 times in 35 minutes (the review, Rise of Rome 6)."""
    mine = _rules(mission, number)
    for source, short in (("food", "wood"), ("food", "gold")):
        backs = [r for r in mine if f"(goal gl-moved-{source}-{short} 1)" in r and f"({short}-amount > " in r]
        (hard,) = (r for r in backs if HARD in r)
        assert f"({short}-amount > 800)" in hard
        assert any("(difficulty >= 2)" in r and f"({short}-amount > 500)" in r for r in backs)
