"""A town that may have a Market can farm with as few villagers as it wants, and its wood pays for the farms."""

import re
from functools import cache

import pytest
from campaign import rules_of
from wood_model import WOOD_A_MINUTE

from ror_missions import settings
from ror_missions.gatherers import NO_FARM
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.originals import Player
from ror_missions.settings import numbers

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
FARM_WOOD_A_MINUTE = 75 * 19 / 250  # A farm holds 250 food, and a villager brings 19 a minute from it.


@cache
def _player(mission: str, number: int) -> Player:
    return load(MISSIONS[mission]).players[number - 1]


def _standing(mission: str, number: int, name: str) -> int:
    return sum(object_name(thing.kind) == name for thing in _player(mission, number).objects)


def _may_farm(mission: str, number: int, his: settings.Settings) -> bool:
    off = {"Market", "Granary"} & set(_player(mission, number).switched_off)
    return not off and ("Market" in his.get("town", {}).get("builds", {}) or _standing(mission, number, "Market") > 0)


FARMS = [
    (mission, int(number), level)
    for mission, players in settings.all_settings().items()
    for number, his in players.items()
    if "town" in his and _may_farm(mission, int(number), his)
    for level in settings.SHARES
    if numbers(level, his)["gl-farms-wanted"]
]


@cache
def _script(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


@pytest.mark.parametrize(("mission", "number", "level"), FARMS)
def test_a_farm_can_be_built_with_the_villagers_that_he_wants(mission: str, number: int, level: str) -> None:
    wanted = numbers(level, settings.all_settings()[mission][str(number)])["gl-villagers-wanted"]
    farms = (rule for rule in rules_of(_script(mission, number)) if "(build farm-first)" in rule)
    # More come for those who move to the food, and two come early while food is short.
    basic = [
        each
        for each in farms
        if "gl-farms-" not in each.replace("gl-farms-wanted", "") and "food-amount" not in each.replace(NO_FARM[0], "")
    ]
    # Whose Farms do not wait for his villagers has a second such rule, without that condition (#4319).
    assert len(basic) == 1 + settings.all_settings()[mission][str(number)].get("town", {}).get("farms_at_once", False)
    assert any(_met(rule, wanted) for rule in basic)


def _met(rule: str, wanted: int) -> bool:
    """Say whether what a rule asks of his villagers holds when he has all of them."""
    for line in rule.partition("=>")[0].splitlines():
        asked: list[str] = re.findall(r"up-compare-goal gl-villagers (?:g:)?>= ([\w-]+)", line)
        if asked and not any(wanted >= (wanted if each == "gl-villagers-wanted" else int(each)) for each in asked):
            return False  # One line is one condition, and its parts are alternatives.
    return True


SMALL = [
    (mission, number, level)
    for mission, number, level in FARMS
    if numbers(level, settings.all_settings()[mission][str(number)])["gl-villagers-wanted"] < 8
    and _standing(mission, number, "Farm")
    < numbers(level, settings.all_settings()[mission][str(number)])["gl-farms-wanted"]
]


@pytest.mark.parametrize(("mission", "number", "level"), SMALL)
def test_the_farms_of_a_small_town_leave_it_wood(mission: str, number: int, level: str) -> None:
    """Farms take no villager from wood or gold, whose shares stay. They cost wood, at most half of what comes in."""
    his = settings.all_settings()[mission][str(number)]
    values, shares = numbers(level, his), his.get("town", {}).get("gather", [100, 0, 0, 0])
    income = values["gl-villagers-wanted"] * shares[1] / 100 * WOOD_A_MINUTE
    assert values["gl-farms-wanted"] * FARM_WOOD_A_MINUTE <= income / 2


@pytest.mark.parametrize(("mission", "number"), [("ascent-of-egypt-10", 2), ("glory-of-greece-5", 2)])
def test_whose_transport_is_in_time_anyway_does_not_wait_with_his_farms(mission: str, number: int) -> None:
    waiting = [rule for rule in rules_of(_script(mission, number)) if "wood-amount" in rule.partition("=>")[0]]
    assert waiting  # His warships still wait.
    builds = [rule for rule in waiting if "(build " in rule.partition("=>")[2]]
    builds = [rule for rule in builds if "gl-built" not in rule]  # One more that trains waits too (production.py).
    builds = [rule for rule in builds if "(build house-first)" not in rule]  # A House takes wood that lies unused.
    assert all("gl-farms-short" in rule or "gl-farms-fed" in rule for rule in builds)  # Only further Farms leave wood.
