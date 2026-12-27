"""Asks of every opponent whether his army gets better, and who is left as he is."""

import re
from typing import cast

import pytest
from mission_reading import rules
from test_army import ARMIES, MISSIONS, army, every_army

from ror_missions.army_defaults import with_army
from ror_missions.kept import load
from ror_missions.opponents import general
from ror_missions.originals import AGES
from ror_missions.settings import Settings, all_settings, numbers
from ror_missions.waves import leader

# Opponents with a town who attack, and whose army stays as it is, with the reason.
STAY = {
    "their sheet keeps them weak or small": {
        *(("imperium-romanum-2", 3), ("reign-of-the-hittites-3", 2), ("voices-of-babylon-2", 3)),
        ("voices-of-babylon-3", 4),
    },
    "a race for food, in a mission that teaches": {("ascent-of-egypt-6", 2)},
    "in the Stone Age for good": {("glory-of-greece-1", 3)},
    "after the Iron Age they have every upgrade": {("the-rise-of-rome-2", 2), ("the-rise-of-rome-6", 3)},
}


def _his(mission: str, number: int) -> Settings:
    return with_army(all_settings()[mission][str(number)], load(MISSIONS[mission]).players[number - 1])


def test_every_town_that_attacks_gets_better_or_is_named() -> None:
    attacks = {
        (mission, int(number))
        for mission, players in all_settings().items()
        for number, his in players.items()
        if {"town", "attack", "trains"} <= his.keys() and "follows" not in his.get("attack", {})
    }
    assert attacks - set(ARMIES) == set[tuple[str, int]]().union(*STAY.values())
    assert set(ARMIES) <= attacks


@every_army
def test_the_late_army_is_better_than_the_early_one(mission: str, number: int) -> None:
    start = numbers("moderate", _his(mission, number))["gl-first"]
    early, late = army(mission, number, "moderate", start), army(mission, number, "moderate", 120 * 60)
    assert late.researches > early.researches or late.forms() != early.forms()


@every_army
def test_the_table_costs_him_no_food_beside_his_soldiers(mission: str, number: int) -> None:
    """It gives technologies by triggers, and kinds in place of older ones. So no wave can be later or smaller."""
    if "army" in all_settings()[mission][str(number)]:
        pytest.skip("its own steps, which the model holds")
    for step in _his(mission, number).get("army", []):
        assert not {"trains", "builds", "siege", "gather"} & step.keys()


@every_army
def test_what_is_free_after_the_iron_age_is_not_asked_for(mission: str, number: int) -> None:
    assert AGES.index(load(MISSIONS[mission]).players[number - 1].age) < len(AGES) - 1


@every_army
def test_what_training_waited_for_still_holds(mission: str, number: int) -> None:
    """The steps write the rules that train anew, and whatever held a soldier back before must do so still."""
    original, his = load(MISSIONS[mission]), _his(mission, number)
    without = cast("Settings", cast("object", {name: value for name, value in his.items() if name != "army"}))
    leads = leader(original, original.players[number - 1], mission)
    after = general(his, leads)
    for before in rules(general(without, leads)):
        if not (train := re.search(r"\(train \d+\)", before)):
            continue
        (now,) = (rule for rule in rules(after) if train[0] in rule)
        for fact in before.partition("=>")[0].strip().split("\n"):
            assert fact.strip() in now, (train[0], fact)
