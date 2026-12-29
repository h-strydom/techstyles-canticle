"""When Lower Egypt has its 2000 food, by arithmetic: its economy and attacks second by second.

What it saves and where its villagers gather comes from its own script, whose rules run here on what lies in store.
The game showed about 27 food a minute for each farmer (try 58, Moderate, 2026-12-29), with one or two villagers at the
berries. That a villager brings 18 wood a minute, a Farm eats 75 wood for each 250 food and a soldier takes 26 seconds
is our assumption, and nobody has measured it.
"""

import operator
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import NamedTuple, final

from mission_reading import rules

from ror_missions.food_race import RICH, SINKS
from ror_missions.settings import Settings, numbers
from ror_missions.trickle import FEW

FOOD, WOOD, FARM_WOOD_A_FOOD = 27 / 60, 18 / 60, 75 / 250
VILLAGER, SOLDIER, FARM, MARKET, GRANARY = 50, 50, 75, 150, 120  # Food, food, and wood for the others.
RESEARCH = 100  # Food for Battle Axe, which the Gutians ask for at once.
VILLAGER_SECONDS, SOLDIER_SECONDS, BUILD_SECONDS, WALK = 25, 26, 40, 30
HOUSE, BARRACKS = 30, 125  # Wood.
BY_HAND, THERE = 2, 600.0  # Who works at what grows beside the town, and the food that lies there.


_COMPARE: dict[str, Callable[[int, int], bool]] = {
    **{"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge, "==": operator.eq},
}
_CHANGE: dict[str, Callable[[int, int], int]] = {
    **{"=": lambda _, new: new, "+": operator.add, "-": operator.sub, "*": operator.mul},
    "/": lambda old, new: old // new,
    **{"max": max, "min": min},
}


@final
class Saving:
    """The rules of a script that say what he saves for and where his villagers gather, run on what lies in store."""

    def __init__(self, script: str, level: dict[str, int]) -> None:
        named = [rule for rule in rules(script) if "gl-keeps" in rule or "gatherer-percentage" in rule]
        # The numbers of the level are given. Nobody here has wood, so the emergency of a weak town (#4326) stays out.
        self.rules = [rule for rule in named if "(difficulty" not in rule and "gl-starved" not in rule]
        self.goals = dict(level)
        self.share = [100, 0]  # Food and wood.
        self._done = set[int]()

    def run(self, second: int, food: float, villagers: int) -> bool:
        """Run one pass, and say whether he saves."""
        self.goals |= {"gl-time": second, "gl-villagers": villagers, "gl-saving": 0, "gl-holding": 0}
        for place, rule in enumerate(self.rules):
            facts, _, actions = rule.partition("=>")
            if place not in self._done and all(self._holds(line.split(), food) for line in _lines(facts)):
                for action in _lines(actions):
                    self._do(action.split(), food, place)
        return bool(self.goals["gl-saving"])

    def _value(self, how: str, word: str) -> int:
        if how.startswith("s:"):  # A share of his gatherers.
            return self.share[0 if "food" in word else 1]
        return self.goals.get(word, 0) if how.startswith("g:") else int(word)

    def _holds(self, words: list[str], food: float) -> bool:
        match words:
            case ["or", *rest]:
                return any(self._holds(str(each).split(), food) for each in re.findall(r"\(([^()]*)\)", " ".join(rest)))
            case ["true"]:
                return True
            case ["goal", name, value]:
                return self.goals.get(name, 0) == int(value)
            case ["up-compare-goal", name, how, value]:
                against = self._value(how, value)
                return _COMPARE[how.removeprefix("g:").removeprefix("c:")](self.goals.get(name, 0), against)
            case ["strategic-number", name, how, value]:
                return _COMPARE[how](self.share[0 if "food" in name else 1], int(value))
            case ["food-amount", how, value]:
                return _COMPARE[how](int(food), int(value))
            case _:
                raise AssertionError(f"The town of this test does not know the fact `{words}`.")

    def _do(self, words: list[str], food: float, place: int) -> None:
        match words:
            case ["set-goal", name, value]:
                self.goals[name] = int(value)
            case ["up-get-fact", "food-amount", "0", name]:
                self.goals[name] = int(food)
            case ["up-modify-goal", name, how, value]:
                change = _CHANGE[how.partition(":")[2]]
                self.goals[name] = change(self.goals.get(name, 0), self._value(how, value))
            case ["up-modify-sn", name, how, value]:
                side = 0 if "food" in name else 1
                self.share[side] = _CHANGE[how.partition(":")[2]](self.share[side], self._value(how, value))
            case ["set-strategic-number", name, value] if "food" in name or "wood" in name:
                self.share[0 if "food" in name else 1] = int(value)
            case ["set-strategic-number", _, _]:
                pass
            case ["up-get-fact", *_]:
                pass  # The time and his villagers are given, and his Farms are not asked for here.
            case ["disable-self"]:
                self._done.add(place)
            case _:
                raise AssertionError(f"The town of this test does not know the action `{words}`.")


def _lines(part: str) -> list[str]:
    """Give the facts or actions of one half of a rule."""
    return [str(line[1]) for line in re.finditer(r"^\s*\((.*)\)\s*$", part.partition("(defconst")[0], re.MULTILINE)]


@dataclass
class _Town:
    found: dict[str, int]
    script: Saving
    amount: float  # The food of his goal.
    food: float
    wood: float
    villagers: list[int]  # Since which second each is there.
    farms: int
    markets: int
    soldiers: int
    size: int  # Of the next wave.
    wave_at: int
    lies: float = THERE
    second: int = 0
    saving: bool = False
    market_asked: bool = True
    granaries: int = 1
    guards: int = 0  # Soldiers who stay at home, and leave in no wave.
    farms_bound: bool = False  # No further Farm before each one has its farmer.
    free_of_villagers: bool = False  # His soldiers do not wait for 6 villagers.
    trickle: tuple[float, float] = (0.0, 0.0)  # Food a second from his buildings, and the stock at which it stops.
    raid: tuple[int, int, int] | None = None  # From and to which second a player is at his town, and how many live.
    had: list[tuple[float, int, int]] = field(default_factory=list[tuple[float, int, int]])  # Food, villagers, Farms.
    farms_at_once: bool = False  # His Farms do not wait for 8 villagers.
    sinks: list[int] = field(default_factory=list[int])  # Wood for what he builds when he is rich (food_race.py).
    sent: list[tuple[float, int]] = field(default_factory=list[tuple[float, int]])
    villager_at: int = 0
    soldier_at: int = 0
    building: list[tuple[int, str]] = field(default_factory=list[tuple[int, str]])

    def finish(self) -> None:
        if self.villager_at == self.second:
            self.villagers.append(self.second)
            self.villager_at = 0
        if self.soldier_at == self.second:
            self.soldiers += 1
            self.soldier_at = 0
        for done in [each for each in self.building if each[0] <= self.second]:
            self.building.remove(done)
            self.farms += done[1] == "farm"
            self.markets += done[1] == "market"
            self.granaries += done[1] == "granary"

    def keep(self) -> None:
        self.saving = self.script.run(self.second, self.food, len(self.villagers))

    def train(self) -> None:
        wanted = self.found["gl-villagers-wanted"]
        if not (self.villager_at or self.saving) and len(self.villagers) < wanted and self.food >= VILLAGER:
            self.food -= VILLAGER
            self.villager_at = self.second + VILLAGER_SECONDS
        army = self.size + self.guards if self.saving and not self.raided() else self.found["gl-wanted-1"]
        may = self.free_of_villagers or len(self.villagers) >= 6 or self.raided()
        if not self.soldier_at and may and self.soldiers < army and self.food >= SOLDIER:
            self.food -= SOLDIER
            self.soldier_at = self.second + SOLDIER_SECONDS

    def build(self) -> None:
        if self.sinks and self.wood > RICH:
            self.wood -= self.sinks.pop()
        kinds = [kind for _, kind in self.building]
        if not self.granaries and "granary" not in kinds and self.wood >= GRANARY:  # town.per builds one by itself,
            self.wood -= GRANARY  # and no Market can be built without it.
            self.building.append((self.second + BUILD_SECONDS, "granary"))
        if self.market_asked and self.granaries and not self.markets and "market" not in kinds and self.wood >= MARKET:
            self.wood -= MARKET
            self.building.append((self.second + BUILD_SECONDS, "market"))
        enough = self.farms_at_once or len(self.villagers) >= min(8, self.found["gl-villagers-wanted"])
        farms = self.farms + kinds.count("farm")
        short = farms < self.found["gl-farms-wanted"] and kinds.count("farm") < 2
        if self.farms_bound:
            short = short and farms < max(1, len(self.villagers) * self.script.share[0] // 100)
        if self.markets and enough and short and self.wood >= FARM:
            self.wood -= FARM
            self.building.append((self.second + BUILD_SECONDS, "farm"))

    def raided(self) -> bool:
        return self.raid is not None and self.raid[0] <= self.second < self.raid[1]

    def suffer(self) -> None:
        """Whoever comes early kills his soldiers as they come, and his villagers but a few."""
        if self.raid and self.raided():
            self.soldiers = 0
            del self.villagers[self.raid[2] :]

    def attack(self) -> None:
        if self.second >= self.wave_at and self.soldiers - self.guards >= self.size and not self.raided():
            self.soldiers -= self.size
            self.sent.append((self.second / 60, self.size))
            self.size = min(self.size + 1, self.found["gl-largest"])
            self.wave_at = self.second + self.found["gl-pause"]

    def gather_in(self) -> None:
        working = sum(self.second - since >= WALK for since in self.villagers)
        working = max(0, working - len(self.building))  # Whoever builds gathers nothing.
        share = self.script.share
        on_food = working * share[0] / 100
        farmed = min(on_food, self.farms) * FOOD
        picked = min(self.lies, max(0.0, min(on_food - self.farms, BY_HAND)) * FOOD)
        self.lies -= picked
        self.food += farmed + picked
        if self.food < self.trickle[1] and len(self.villagers) <= FEW:
            self.food += self.trickle[0]
        self.wood = max(0.0, self.wood + working * share[1] / 100 * WOOD - farmed * FARM_WOOD_A_FOOD)


def course(his: Settings, level: str, start: dict[str, int], script: str) -> list[float]:
    """Give the food that he has at each second, from what stands and is in store at the start until he has it all."""
    return course_and_shares(his, level, start, script)[0]


def course_and_shares(
    his: Settings, level: str, start: dict[str, int], script: str
) -> tuple[list[float], list[int], list[float]]:
    """Give with the food of `course` the share of his villagers on food, and his wood, at each second."""
    found, town = numbers(level, his), his.get("town", {})
    model = _Town(
        found,
        Saving(script, found),
        town.get("keeps_food", [0.0])[0],
        start["food"],
        start["wood"],
        [-WALK] * start["villagers"],
        start["farms"],
        start["markets"],
        start["soldiers"],
        found["gl-wave-size"],
        found["gl-first"],
    )
    model.sinks = [HOUSE] * (SINKS["House"] - 3) + [BARRACKS] * (SINKS["Barracks"] - 1)  # What stands at the start.
    had, shares, wood = [model.food], [model.script.share[0]], [model.wood]
    while model.food < model.amount and model.second < 7200:
        model.second += 1
        model.finish()
        model.keep()
        model.train()
        model.build()
        model.attack()
        model.gather_in()
        had.append(model.food)
        shares.append(model.script.share[0])
        wood.append(model.wood)
    return had, shares, wood


MINUTES = 40  # So long a town is played.


class Around(NamedTuple):
    """What a town has beside what it gathers, and whoever comes to it."""

    trickle: tuple[float, float] = (0.0, 0.0)  # Food a second from his buildings, and the stock at which it stops.
    raid: tuple[int, int, int] | None = None  # From and to which second a player is there, and how many live.


def town_life(
    his: Settings,
    level: str,
    start: dict[str, int],
    script: str,
    around: Around,
) -> tuple[list[tuple[float, int]], list[tuple[float, int, int]]]:
    """Play a town that finds no food of its own, so only its Farms and its buildings feed it.

    Gives the minute and size of each wave, and his food, villagers and Farms at each second. `start` holds his soldiers
    as they stand, those who guard included.
    """
    found = numbers(level, his)
    farm_rules = [rule for rule in rules(script) if "(build farm-first)" in rule and "gl-villagers" not in rule]
    model = _Town(
        found,
        Saving(script, found),
        0.0,
        start["food"],
        start["wood"],
        [-WALK] * start["villagers"],
        start["farms"],
        start["markets"],
        start["soldiers"],
        found["gl-wave-size"],
        found["gl-first"],
        lies=0.0,
        granaries=start["granaries"],
        market_asked="(build 84)" in script,
        farms_at_once=any("gl-farms-wanted" in rule for rule in farm_rules),
        farms_bound=any("gl-farms-wanted" in rule and "gl-farmers" in rule for rule in farm_rules),
        free_of_villagers=any("(train 281)" in rule and "gl-villagers >=" not in rule for rule in rules(script)),
        guards=his.get("guards", 0),
        trickle=around.trickle,
        raid=around.raid,
    )
    if "(research 63)" in script:
        model.food -= RESEARCH
    had = list[tuple[float, int, int]]()
    while model.second < MINUTES * 60:
        model.second += 1
        model.finish()
        model.suffer()
        model.keep()
        model.train()
        model.build()
        model.attack()
        model.gather_in()
        had.append((model.food, len(model.villagers), model.farms))
    return model.sent, had
