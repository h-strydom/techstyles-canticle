"""Villagers change over to what is short while plenty of another lies unused.

In Siege in Canaan on Hard the game showed under 100 food until minute 21, while wood and gold grew to 3000 each.
"""

import itertools
import random
import re
from pathlib import Path
from typing import final

import pytest
from mission_reading import MISSIONS, rules

from ror_missions.kept import load
from ror_missions.opponents import script_for
from ror_missions.settings import all_settings

CANAAN = "ascent-of-egypt-12"
MODERATE = 2  # As the game numbers the level.
SHEETS = Path(__file__).parent.parent / "rules"
WEAK = "- **Does** (assumed): Weak town. It keeps the shares of its settings."  # In these words, so that it is read.


@final
class Town:
    """The rules of the script that move villagers, run on what lies in store."""

    def __init__(self, mission: str = CANAAN, number: int = 2) -> None:
        self.rules = [
            rule
            for rule in rules(script_for(load(MISSIONS[mission]), mission, number))
            if "gl-moved-" in rule.partition("=>")[0]
        ]
        self.share = {"food": 45, "wood": 30, "gold": 25, "stone": 0}
        self.store = {"food": 0, "wood": 0, "gold": 0}
        self.goals = dict[str, int]()
        # How far the nearest source lies from where it is brought to, and -1 without one. So the game gives it.
        self.distance = {"food": 3, "wood": 3, "gold": 3}
        self.changes = list[int]()
        self.farms = 9

    def _holds(self, fact: str) -> bool:
        match fact.split():
            case ["goal", name, value]:
                return self.goals.get(name, 0) == int(value)
            case ["up-compare-goal", "gl-time", _, name]:
                return self.goals["gl-time"] >= self.goals.get(name, 0)
            case [amount, how, value] if amount.endswith("-amount"):
                have = self.store[amount.removesuffix("-amount")]
                return {"<": have < int(value), ">": have > int(value), ">=": have >= int(value)}[how]
            case ["dropsite-min-distance", kind, how, value]:
                away = self.distance[kind]
                return {"<": away < int(value), "<=": away <= int(value), ">": away > int(value)}[how]
            case ["strategic-number", name, _, value]:
                return self.share[name.split("-")[1]] >= int(value)
            case words:
                return self._room_for_a_farm(words)

    def _room_for_a_farm(self, words: list[str]) -> bool:
        match words:
            case ["difficulty", how, level]:
                return {"<=": int(level) >= MODERATE, ">=": int(level) <= MODERATE}[how]
            case ["up-compare-goal", "gl-farms", "g:<", "gl-farmers"]:
                return False  # More Farms than farmers is stopped on Hard alone (test_glut.py).
            case ["up-compare-goal", "gl-farms", "g:<", "gl-farms-short"]:
                return self.farms < 18  # Two thirds of the 27 villagers on Hard.
            case ["up-pending-objects", "c:", "farm-first", "<", _] | ["can-build", "farm-first"]:
                return True  # A Farm finds a place at once.
            case _:
                raise AssertionError(f"The town of this test does not know the fact `{words}`.")

    def run(self, second: int) -> None:
        self.goals["gl-time"] = second
        for rule in self.rules:
            facts, _, actions = rule.partition("=>")
            if all(self._met(line) for line in _lines(facts)):
                for action in _lines(actions):
                    self._do(action.split(), second)

    def _met(self, line: str) -> bool:
        if line.startswith("or "):
            return any(self._holds(str(one[1])) for one in re.finditer(r"\(([^()]*)\)", line))
        return self._holds(line)

    def _do(self, words: list[str], second: int) -> None:
        match words:
            case ["up-modify-sn", name, how, value]:
                self.share[name.split("-")[1]] += int(value) * (1 if how == "c:+" else -1)
                self.changes.append(second)
            case ["set-goal", name, value]:
                self.goals[name] = int(value)
            case ["build", "farm-first"]:
                self.farms += 1
                self.store["wood"] -= 75
            case ["up-modify-goal", "gl-balance-at", how, _]:
                self.goals["gl-balance-at"] = second + (60 if how == "c:+" else 0)
            case _:
                pass


def _lines(part: str) -> list[str]:
    """Give the facts or actions of one half of a rule."""
    return [str(line[1]) for line in re.finditer(r"^\s*\((.*)\)\s*$", part, re.MULTILINE)]


def test_villagers_leave_what_piles_up_for_the_food_and_come_back() -> None:
    town = Town()
    town.store = {"food": 40, "wood": 3000, "gold": 3000}
    for second in range(600):
        town.run(second)
    assert town.share == {"food": 70, "wood": 15, "gold": 15, "stone": 0}
    town.store = {"food": 1300, "wood": 3000, "gold": 3000}
    for second in range(600, 1200):
        town.run(second)
    assert town.share == {"food": 45, "wood": 30, "gold": 25, "stone": 0}


def test_it_moves_no_more_than_once_a_minute() -> None:
    town = Town()
    for second in range(600):
        town.store = {"food": 40 if second % 2 else 900, "wood": 900, "gold": 100}
        town.run(second)
    times = sorted(set(town.changes))
    assert times
    assert all(later - sooner >= 60 for sooner, later in itertools.pairwise(times))


def test_nothing_moves_while_nothing_is_short_or_nothing_piles_up() -> None:
    town = Town()
    for store in ({"food": 40, "wood": 500, "gold": 500}, {"food": 400, "wood": 3000, "gold": 3000}):
        town.store = store
        for second in range(300):
            town.run(second)
    assert town.changes == []


def test_there_are_farms_for_those_who_come_to_the_food() -> None:
    text = script_for(load(MISSIONS[CANAAN]), CANAAN, 2)
    (farms,) = (rule for rule in rules(text) if "gl-farms-short" in rule.partition("=>")[0])
    assert "gl-moved-wood-food" in farms
    assert "(can-build farm-first)" in farms or "(can-build 50)" in farms
    assert "up-modify-goal gl-farms-short c:* 2" in text


def test_nobody_leaves_the_wood_where_a_wonder_is_built_again() -> None:
    assert Town("voices-of-babylon-8", 2).rules == []


def _hour(town: Town, store: dict[str, int], start: int = 0, seconds: int = 600) -> None:
    town.store = store
    for second in range(start, start + seconds):
        town.run(second)


@pytest.mark.parametrize("away", [-1, 31, 43, 90])
def test_nobody_moves_to_gold_that_is_not_there(away: int) -> None:
    """The nearest mine of the second of Egypt 7 lies 90 tiles from his town."""
    town = Town("ascent-of-egypt-7")
    town.distance["gold"] = away
    start = dict(town.share)
    _hour(town, {"food": 850, "wood": 850, "gold": 0})
    _hour(town, {"food": 350, "wood": 350, "gold": 350}, 600, 3000)
    assert town.share == start


def test_they_come_back_when_the_gold_runs_out() -> None:
    town = Town()
    start = dict(town.share)
    _hour(town, {"food": 900, "wood": 900, "gold": 0})
    assert town.share["gold"] > start["gold"]
    town.distance["gold"] = -1
    _hour(town, {"food": 350, "wood": 350, "gold": 0}, 600)
    assert town.share == start


def test_nobody_moves_to_the_food_without_wood_for_a_farm() -> None:
    town = Town()
    _hour(town, {"food": 0, "wood": 90, "gold": 3000})
    assert town.share["food"] == 45  # Wood is short himself, so gold goes there alone.


def test_a_gold_share_of_a_fifth_can_be_left() -> None:
    town = Town("ascent-of-egypt-10")
    town.share = {"food": 45, "wood": 35, "gold": 20, "stone": 0}
    _hour(town, {"food": 40, "wood": 400, "gold": 3000})
    assert town.share == {"food": 55, "wood": 45, "gold": 0, "stone": 0}  # His Farms take the wood.


@pytest.mark.parametrize("seed", range(20))
def test_no_share_goes_below_nothing(seed: int) -> None:
    town, chance = Town(), random.Random(seed)
    for turn in range(200):
        town.store = {kind: chance.choice((0, 350, 900)) for kind in ("food", "wood", "gold")}
        town.distance["gold"] = chance.choice((-1, 3))
        for second in range(turn * 60, turn * 60 + 60):
            town.run(second)
        assert min(town.share.values()) >= 0, town.share
        assert sum(town.share.values()) == 100
        # Nobody passes on what was passed to him, so each can give back all that he got.
        moved = [name.split("-")[2:] for name, value in town.goals.items() if "moved" in name and value]
        assert not {source for source, _ in moved} & {short for _, short in moved}, moved


def test_farms_leave_the_wood_that_ships_wait_for() -> None:
    text = script_for(load(MISSIONS[CANAAN]), CANAAN, 2)
    (farms,) = (rule for rule in rules(text) if "gl-farms-short" in rule.partition("=>")[0])
    assert "(wood-amount >= 100)" in farms  # More never lay there with a town that presses.


def test_food_that_he_saves_for_an_age_or_a_dearer_kind_keeps_its_villagers() -> None:
    """In the model he lost his food gatherers at 800 food, on the way to the 1000 that the Iron Age costs."""
    town = Town()
    _hour(town, {"food": 1130, "wood": 40, "gold": 40})
    assert town.share["food"] == 45


def test_wood_comes_first_when_food_and_wood_are_short_as_wood_makes_the_farms() -> None:
    """So stood Canaan in the match: the gold went to the food, and nothing was left for the wood of the Farms."""
    town = Town()
    town.share = {"food": 45, "wood": 35, "gold": 20, "stone": 0}
    _hour(town, {"food": 40, "wood": 50, "gold": 3000})
    assert town.share == {"food": 45, "wood": 45, "gold": 10, "stone": 0}
    _hour(town, {"food": 40, "wood": 600, "gold": 3000}, 600)
    assert town.share == {"food": 55, "wood": 45, "gold": 0, "stone": 0}


def test_they_leave_the_food_when_there_is_none_to_gather_and_no_wood_for_a_farm() -> None:
    town = Town()
    town.farms = 18  # Built already, so that the wood here stays.
    start = dict(town.share)
    _hour(town, {"food": 40, "wood": 900, "gold": 900})
    assert town.share["food"] > start["food"]
    town.distance["food"] = -1
    _hour(town, {"food": 350, "wood": 90, "gold": 350}, 600)
    assert town.share == start


# Those who never attack, and those whom their sheet calls weak.
LEFT_ALONE = [
    ("ascent-of-egypt-7", 2),
    ("glory-of-greece-3", 3),
    ("glory-of-greece-3", 4),
    ("reign-of-the-hittites-1", 3),
    ("voices-of-babylon-1", 3),
    ("imperium-romanum-4", 4),
    ("reign-of-the-hittites-2", 5),
    ("reign-of-the-hittites-3", 2),
]


@pytest.mark.parametrize(("mission", "number"), LEFT_ALONE)
def test_a_weak_town_keeps_its_shares(mission: str, number: int) -> None:
    text = script_for(load(MISSIONS[mission]), mission, number)
    assert "gl-moved-" not in text
    assert "gl-farms-short" not in text


def _spend(moves: bool) -> tuple[Town, int]:
    """Let a town of 27 villagers gather and spend for half an hour. Give it, and the food that its army got."""
    town, army = Town(), 0
    if not moves:
        town.rules = []
    town.store = {"food": 200, "wood": 200, "gold": 200}
    for second in range(1800):
        if not second % 60:
            for kind in town.store:
                town.store[kind] += 27 * town.share[kind] * 13 // 100  # A minute of work.
            bought = min(town.store["food"], 250)  # His soldiers eat what there is, up to so much a minute.
            town.store["food"] -= bought
            town.store["wood"] -= min(town.store["wood"], 60)
            army += bought
        town.run(second)
        assert min(town.share.values()) >= 0, town.share
    return town, army


def test_a_town_that_spends_gets_more_food_from_the_gold_that_it_left_lying() -> None:
    town, army = _spend(moves=True)
    still, without = _spend(moves=False)
    assert army > without
    assert town.store["gold"] < still.store["gold"]
    assert town.farms > still.farms
    times = sorted(set(town.changes))
    assert all(later - sooner >= 60 for sooner, later in itertools.pairwise(times))


def test_the_sheets_and_the_settings_name_the_same_weak_towns() -> None:
    said = {
        (f"{sheet.parent.name}-{sheet.name.partition('-')[0]}", int(player[1]))
        for sheet in SHEETS.glob("*/[0-9]*.md")
        for block in sheet.read_text(encoding="utf-8").split("\n### ")[1:]
        if WEAK in block.partition("\n## ")[0]
        if (player := re.search(r"\((\d)\)", block.partition("\n")[0]))
    }
    named = {
        (mission, int(number))
        for mission, players in all_settings().items()
        for number, his in players.items()
        if his.get("town", {}).get("weak")
    }
    assert said == named


def test_gold_that_lies_unused_feeds_the_others() -> None:
    """Seen on the Acropolis on Hard, minute 9: gold 771, food 61 and wood 91. His waves cost no gold."""
    town = Town("glory-of-greece-2")
    town.share = {"food": 50, "wood": 30, "gold": 20, "stone": 0}
    town.store = {"food": 61, "wood": 91, "gold": 771}
    town.run(60)
    assert town.share["gold"] < 20, town.share


def test_gold_beyond_the_next_wave_sends_all_its_men_to_wood_and_food() -> None:
    """Seen in Siege in Canaan on Hard, minute 14: gold 1063, food under 43 and wood under 60.

    A move to the food waited for 300 wood, which never came.
    """
    town = Town()
    town.share = {"food": 45, "wood": 35, "gold": 20, "stone": 0}
    town.store = {"food": 20, "wood": 60, "gold": 1063}
    town.run(0)
    town.store["wood"] = 150  # More cut wood, so there is some for a Farm.
    town.run(60)
    assert town.share == {"food": 55, "wood": 45, "gold": 0, "stone": 0}


def test_soldiers_beyond_the_next_wave_wait_for_the_villagers() -> None:
    """They ate every bit of food: 18 villagers at minute 14, where 33 are wanted."""
    text = script_for(load(MISSIONS[CANAAN]), CANAAN, 2)
    wait = "(or (up-compare-goal gl-ready g:< gl-wave-size) (up-compare-goal gl-villagers g:>= gl-spare-at))"
    assert [rule for rule in rules(text) if "(train " in rule and wait in rule]
    assert "(up-modify-goal gl-spare-at g:= gl-villagers-wanted)" in text


def test_the_egyptians_of_kadesh_dig_no_gold_that_nothing_of_theirs_costs() -> None:
    """Seen on Hard: wood under 75 for a quarter of an hour, with 3232 food and 3298 gold lying (#4326)."""
    his = all_settings()["reign-of-the-hittites-3"]["2"]
    food, wood, gold, stone = his.get("town", {}).get("gather", [0, 0, 0, 0])
    assert (gold, stone) == (0, 0)  # Their Chariots, Bowmen, Wheel, Farms and buildings cost food and wood alone.
    assert wood > food  # A Chariot costs more wood than food.
