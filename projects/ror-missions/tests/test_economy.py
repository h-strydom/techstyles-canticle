"""Attacks that come more often must not become smaller: every town pays for as much of them as before.

The owner of the Luwians, 2026-12-28: "Attacks are small". With shorter pauses their wood paid for two ships of five.
"""

import re
from typing import final

import pytest
from mission_reading import MISSIONS, rules
from stand_in import COMPARE

from ror_missions.army_defaults import with_army
from ror_missions.economy import settle, short
from ror_missions.gatherers import feeding
from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.originals import Player
from ror_missions.our_scripts import NUMBERS
from ror_missions.settings import MINUTE, SHARES, Settings, all_settings, numbers, presses

BUSH_CLASS = 907
TOWNS = [
    (mission, number)
    for mission, players in all_settings().items()
    for number, his in players.items()
    if presses(his) and (his.get("attack") or "landing" in his)
]


def _his(mission: str, number: str) -> tuple[Player, Settings]:
    return load(MISSIONS[mission]).players[int(number) - 1], all_settings()[mission][number]


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_no_attack_shrinks_for_coming_more_often(mission: str, number: str) -> None:
    player, his = _his(mission, number)
    settled = with_army(settle(player, his), player)
    for level in SHARES:
        assert not short(player, settled, level), level


def test_the_luwians_get_the_villagers_or_the_pause_for_their_ships() -> None:
    player, his = _his("glory-of-greece-5", "2")
    assert "wood" in short(player, with_army(his, player), "hard")
    assert (
        settle(player, his).get("paid", {}).get("hard", {}).get("villagers", 0)
        > numbers("hard", his)["gl-villagers-wanted"]
    )


@pytest.mark.parametrize(("mission", "number"), TOWNS)
def test_no_pause_is_longer_than_that_of_the_sheet_and_nobody_gets_fewer_villagers(mission: str, number: str) -> None:
    player, his = _his(mission, number)
    settled = with_army(settle(player, his), player)
    for level, share in SHARES.items():
        sheet = his.get("attack", {}).get("pause", 5) * share.minutes
        own = his.get("levels", {}).get(level, {}).get("pause", sheet)
        assert numbers(level, settled)["gl-pause"] <= own * MINUTE + 1, level
        villagers = numbers(level, with_army(his, player))["gl-villagers-wanted"]
        assert numbers(level, settled)["gl-villagers-wanted"] >= villagers, level


@final
class _Town:
    """A town of the script with so many Farms standing and so much wild food near home."""

    def __init__(self, farms: int, bushes: int) -> None:
        self.farms, self.bushes = farms, bushes
        self.goals = {"gl-villagers": 30, "gl-farms": farms}
        self.found = list[int]()

    def holds(self, words: list[str]) -> bool:
        match words:
            case ["up-compare-goal", name, how, other]:
                value = self.goals.get(other, 0) if how.startswith("g:") else int(other)
                return COMPARE[how.rpartition(":")[2]](self.goals.get(name, 0), value)
            case ["dropsite-min-distance", "food", how, value]:  # The game counts Farms as food.
                return COMPARE[how](1 if self.farms or self.bushes else -1, int(value))
            case ["wood-amount", how, value]:
                return COMPARE[how](1000, int(value))
            case _:
                return True  # Whether it can be built, and no other Farm is on its way.

    def do(self, words: list[str]) -> None:
        match words:
            case ["up-modify-goal", name, how, other]:
                kind, sign = how.split(":")
                value = self.goals.get(other, 0) if kind == "g" else int(other) if kind == "c" else 50
                old = self.goals.get(name, 0)
                self.goals[name] = {
                    "=": value,
                    "*": old * value,
                    "/": (old + value // 2) // max(value, 1),
                    "-": old - value,
                    "max": max(old, value),
                }[sign]
            case ["up-full-reset-search"]:
                self.found = []
            case ["up-find-resource", "c:", "food", *_]:
                # Bushes, and the Farms too, if the game finds them.
                self.found = [NUMBERS["farm-class"]] * self.farms + [BUSH_CLASS] * self.bushes
            case ["up-remove-objects", "search-remote", "object-data-class", "==", "farm-class"]:
                self.found = [each for each in self.found if each != NUMBERS["farm-class"]]
            case ["up-get-search-state", _]:
                self.goals["gl-found-others"] = len(self.found)
            case ["build", "farm-first"]:
                self.farms += 1
            case _:
                pass


def _holds(town: _Town, condition: str) -> bool:
    """Say whether a condition holds. `or` holds when one of its two parts does."""
    if condition.startswith("or "):
        return any(town.holds(str(part[1]).split()) for part in re.finditer(r"\(([^()]*)\)", condition))
    return town.holds(condition.split())


def _builds_a_farm(farms: int, bushes: int) -> bool:
    his = all_settings()["ascent-of-egypt-12"]["2"]
    town = _Town(farms, bushes)
    text = feeding(his, [])
    for rule in rules(text):
        facts, _, actions = rule.partition("=>")
        conditions = [str(found[1]) for found in re.finditer(r"^\s+\((.*)\)$", facts, re.MULTILINE)]
        if all(_holds(town, each) for each in conditions if each != "true"):
            for action in re.finditer(r"^\s+\((.*)\)$", actions.partition("(def")[0], re.MULTILINE):
                town.do(str(action[1]).split())
    return town.farms > farms


def test_food_gatherers_get_farms_while_farms_are_standing() -> None:
    """The sum counts every gatherer of food. With Farms for a third of the villagers, most of them stood idle."""
    assert _builds_a_farm(farms=3, bushes=0)
    assert _builds_a_farm(farms=0, bushes=0)


def test_no_farm_is_added_for_who_picks_berries_or_has_one() -> None:
    assert not _builds_a_farm(farms=3, bushes=20)
    assert not _builds_a_farm(farms=20, bushes=0)


def test_who_does_not_press_keeps_his_farms() -> None:
    assert "gl-farms-fed" not in script_for(load(MISSIONS["ascent-of-egypt-7"]), "ascent-of-egypt-7", 3)
