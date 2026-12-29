"""Opponents who gather for a goal of their own: the Wonder in Alexander the Great, and the food in Farming.

The rates of the game in here are our own assumption. Nobody has measured them.
"""

import re

import pytest

from ror_missions.comfort import switched_on
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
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
VILLAGER_SECONDS, WALK = 25, 60  # To train a villager, and to get to the stone.
FOOD_A_MINUTE = 19  # What one farmer brings in from his farm, with sources that last longer.
SOLDIER = 50  # Food of a Clubman.
# The second at which his own villagers have the stone, as approved with the villagers of the file (#4287). It is no
# longer when his Wonder is begun: that is its latest minute, where he is given what he lacks (test_wonder_start.py).
APPROVED = {
    "3": {"standard": 2340, "moderate": 1560, "hard": 1169},
    "4": {"standard": 1260, "moderate": 840, "hard": 777},
}


def _rules(text: str) -> list[str]:
    return text.split("(defrule")[1:]


def _there(begins: int, has: int, wanted: int) -> float:
    """Give the second at which the stone is there, when he begins to save at this one.

    He has the villagers that he had time to train by then, and hardly any come while he saves.
    """
    miners = min(wanted, has + begins // VILLAGER_SECONDS) * 40 // 100
    return begins + WALK + STONE_OF_A_WONDER / (max(1, miners) * STONE_A_SECOND)


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize(("mission", "number"), WONDERS)
def test_a_wonder_is_saved_for_by_the_villagers_that_he_can_have_then(mission: str, number: str, level: str) -> None:
    """He was reckoned with all the villagers that he wants, and on Hard the Persians have half of them by then."""
    his = all_settings()[mission][number]
    has = int(his.get("town", {}).get("wonder", {})["starts_with"])
    theirs = wanted(MISSIONS[mission], mission, switched_on()).players[int(number) - 1].objects
    assert has == sum(object_name(thing.kind) == "Villager" for thing in theirs)
    found = numbers(level, his)
    minute, wished = found["gl-wonder-latest"], found["gl-villagers-wanted"]
    begins = minute - found["gl-wonder-lead"]
    assert begins >= 0
    there = _there(begins, has, wished)
    if mission == "glory-of-greece-8":
        assert abs(there - APPROVED[number][level]) <= 15
        return
    earliest = min(_there(second, has, wished) for second in range(minute))
    assert there <= minute or there <= earliest + 1  # On Hard no start is early enough, so he takes the best.
    if there <= minute:
        assert _there(begins + VILLAGER_SECONDS, has, wished) > minute  # And he does not begin long before he must.


@pytest.mark.parametrize(("mission", "number"), WONDERS)
def test_stone_and_gold_are_gathered_before_the_minute_of_the_wonder(mission: str, number: str) -> None:
    rules = _rules(script_for(MISSIONS[mission], mission, int(number)))
    (stone,) = (rule for rule in rules if "sn-stone-gatherer-percentage 40" in rule)
    assert "g:>= gl-wonder-saves" in stone
    (looks,) = (rule for rule in rules if "sn-total-number-explorers 2" in rule)
    assert "g:>= gl-wonder-looks" in looks
    assert "(up-modify-goal gl-wonder-looks c:- 180)" in "".join(rules)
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
