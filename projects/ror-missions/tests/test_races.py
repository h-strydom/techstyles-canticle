"""Opponents who gather for a goal of their own: the Wonder in Alexander the Great, and the food in Farming.

The rates of the game in here are our own assumption. Nobody has measured them.
"""

import re

import pytest

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.opponents import script_for
from ror_missions.settings import SHARES, all_settings, numbers

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
WONDERS = [
    (mission, number)
    for mission, players in all_settings().items()
    for number, his in players.items()
    if "wonder" in his.get("town", {})
]
STONE_OF_A_WONDER = 1000
STONE_A_SECOND = 0.4  # What one villager brings from a mine.
FOOD_A_MINUTE = 19  # What one farmer brings in from his farm, with sources that last longer.
SOLDIER = 50  # Food of a Clubman.


def _rules(text: str) -> list[str]:
    return text.split("(defrule")[1:]


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize(("mission", "number"), WONDERS)
def test_a_wonder_is_saved_for_long_enough_before_its_minute(mission: str, number: str, level: str) -> None:
    """In the game the Persians had gathered no stone at their minute, and had no Wonder 5 minutes later."""
    his = all_settings()[mission][number]
    found = numbers(level, his)
    miners = found["gl-villagers-wanted"] * 30 // 100
    assert found["gl-wonder-lead"] * miners * STONE_A_SECOND >= STONE_OF_A_WONDER


@pytest.mark.parametrize(("mission", "number"), WONDERS)
def test_stone_and_gold_are_gathered_before_the_minute_of_the_wonder(mission: str, number: str) -> None:
    rules = _rules(script_for(MISSIONS[mission], mission, int(number)))
    (stone,) = (rule for rule in rules if "sn-stone-gatherer-percentage 30" in rule)
    assert "g:>= gl-wonder-saves" in stone
    (built,) = (rule for rule in rules if "(build 276)" in rule)
    assert "g:>= gl-wonder-at" in built
    assert "(up-modify-goal gl-wonder-saves g:- gl-wonder-lead)" in "".join(rules)
    (spares,) = (rule for rule in rules if "g:< gl-wonder-reserve" in rule)
    assert "(set-goal gl-holding 1)" in spares


@pytest.mark.parametrize("level", SHARES)
def test_lower_egypt_can_have_its_food_in_time_and_still_attack(level: str) -> None:
    """With a farm for a third of its villagers, its attacks ate all that came in."""
    his = all_settings()["ascent-of-egypt-6"]["2"]
    found = numbers(level, his)
    food = his.get("town", {}).get("keeps_food", [0, 0, 0])[0]
    comes_in = found["gl-farms-wanted"] * FOOD_A_MINUTE
    attacks = found["gl-largest"] * SOLDIER / (found["gl-pause"] / 60)
    assert attacks < comes_in
    done = found["gl-keeps-from"] / 60 + food / (comes_in - attacks)
    assert done <= 1.2 * found["gl-keeps-end"] / 60
    script = script_for(MISSIONS["ascent-of-egypt-6"], "ascent-of-egypt-6", 2)
    assert re.search(r"set-goal gl-farms-wanted " + str(found["gl-farms-wanted"]), script)
