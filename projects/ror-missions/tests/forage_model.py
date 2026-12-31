"""A town that looks for food (forage.py): its villagers, what they have seen, and what stands in their way.

Only the rules of its script that are about this run here. A villager goes a tile a second, straight ahead, and stands
where water begins. What comes within four tiles of one is seen from then on.
"""

import math
import re
from dataclasses import dataclass, field
from typing import cast

from rule_facts import COMPARE, of_goals, sides

from ror_missions.settings import rome_id

SIGHT = 4
VILLAGER, TOWN_CENTER = "904", str(rome_id("Town Center"))
BUSH, FISH = str(rome_id("Berry Bush")), str(rome_id("Shore Fish"))
STORES = {"granary-first": "granary", "storage-pit-first": "pit", TOWN_CENTER: "center"}
HOLDINGS = {"difficulty": "level", "food-amount": "food", "wood-amount": "wood"}
COUNTS = {"unit-type-count-total", "building-type-count-total"}
MINE = re.compile(r"gl-forage|food-amount 0 gl-")
type Spot = tuple[float, float]


@dataclass
class Villager:
    at: Spot
    idle: bool = False
    to: Spot | None = None


@dataclass
class Food:
    kind: str
    at: Spot
    seen: bool = False


@dataclass
class Town:
    text: str
    home: Spot
    level: int = 1
    food: int = 15
    wood: int = 1000
    villagers: list[Villager] = field(default_factory=list)
    things: list[Food] = field(default_factory=list)
    water: set[tuple[int, int]] = field(default_factory=set)
    buildings: list[tuple[str, Spot]] = field(default_factory=list)
    time: int = 0
    goals: dict[str, int] = field(default_factory=dict)
    points: dict[str, Spot] = field(default_factory=dict)
    off: set[int] = field(default_factory=set)
    local: list[int] = field(default_factory=list)
    local_buildings: list[tuple[str, Spot]] = field(default_factory=list)
    remote: list[Food] = field(default_factory=list)
    group: list[int] = field(default_factory=list)
    centre: Spot = (0, 0)
    radius: float = 999
    chosen: Food | None = None
    gathered: list[tuple[int, Spot]] = field(default_factory=list)  # When villagers were sent to food, and where.
    walked: list[tuple[int, int, Spot]] = field(default_factory=list)  # When, who and where to look.

    def __post_init__(self) -> None:
        self.villagers = self.villagers or [Villager((self.home[0] + 2, self.home[1] + n % 4)) for n in range(8)]
        self.buildings.append(("center", self.home))
        self.goals = {"gl-time": 0, "gl-goal-x": 7, "gl-goal-y": 7} | self.goals
        self.points["gl-home-x"] = self.home

    def _rules(self) -> list[tuple[list[str], list[str]]]:
        bodies = [rule.split("\n)")[0] for rule in self.text.split("(defrule")[1:]]
        return [sides(body) for body in bodies if MINE.search(body)]

    def _value(self, word: str) -> int:
        if word.startswith("gl-"):
            return self.goals.get(word, 0)
        return int(word)

    def _true(self, fact: str) -> bool:
        words = fact.split()
        if (held := of_goals(words, self._value)) is not None:
            return held
        match words:
            case [name, how, value] if name in HOLDINGS:
                return COMPARE[how](cast("int", getattr(self, HOLDINGS[name])), int(value))
            case [name, kind, how, value] if name in COUNTS:
                count = len(self.villagers) if name == "unit-type-count-total" else self._count(kind)
                return COMPARE[how](count, int(value))
            case _:
                return self._able(words)

    def _count(self, kind: str) -> int:
        return sum(name == STORES[kind] for name, _ in self.buildings)

    def _able(self, words: list[str]) -> bool:
        match words:
            case ["true"] | ["up-pending-objects", "c:", _, "<", "1"]:
                return True
            case ["can-build", _]:
                return self.wood >= 120
            case ["up-set-target-object", "2", "c:", "0"]:
                self.chosen = self.remote[0] if self.remote else None
                return bool(self.remote)
            case _:
                raise ValueError(words)

    def _search(self, words: list[str]) -> None:
        match words:
            case ["up-full-reset-search"]:
                self.local, self.local_buildings, self.remote, self.radius = [], [], [], 999
            case ["up-find-local" | "up-set-group", *_]:
                self._find_ours(words)
            case ["up-set-target-point", name]:
                self.centre = self.points.get(name, (self._value(name), self.goals.get(f"{name[:-2]}-y", 0)))
            case ["up-filter-distance", "c:", "-1", "c:", far]:
                self.radius = int(far)
            case ["up-filter-status", *_]:
                pass
            case ["up-find-resource", "c:", "food", "c:", _]:
                near = [f for f in self.things if f.seen and math.dist(f.at, self.centre) <= self.radius]
                self.remote += [f for f in near if f not in self.remote]
            case ["up-clean-search", "2", *_]:
                self.remote.sort(key=lambda each: math.dist(each.at, self.centre))
            case ["up-get-search-state", "gl-found"]:
                self.goals["gl-found"] = len(self.local) + len(self.local_buildings)
                self.goals["gl-found-others"] = len(self.remote)
            case _:
                raise ValueError(words)

    def _find_ours(self, words: list[str]) -> None:
        match words:
            case ["up-find-local", "c:", "904", "c:", most]:
                self.local += [n for n in range(len(self.villagers)) if n not in self.local][: int(most)]
            case ["up-find-local", "c:", kind, "c:", _]:
                self.local_buildings += [each for each in self.buildings if each[0] == STORES[kind]]
            case ["up-set-group", "1", "c:", _]:
                self.local += self.group
            case _:
                raise ValueError(words)

    def _remove(self, words: list[str]) -> None:
        match words:
            case ["2", "1", "==", kind]:
                self.remote = [each for each in self.remote if each.kind != kind]
            case ["2", "2", "==", _]:  # Farms: the town has none.
                pass
            case ["1", "-1", "c:>=", place]:
                self.local = self.local[: int(place)]
            case ["1", "-1", "c:<", place]:
                self.local = self.local[int(place) :]
            case ["1", "-1", how, name]:
                assert how == "g:>="
                self.local = self.local[: self._value(name)]
            case ["1", "20", "!=", _]:  # Who changed sides (turned.py): nobody here does.
                pass
            case ["1", "5", "!=", "-1"]:
                self.local = [n for n in self.local if self.villagers[n].idle]
            case ["1", "44", "c:>", far]:
                self.local_buildings = [e for e in self.local_buildings if math.dist(e[1], self.centre) <= int(far)]
            case _:
                raise ValueError(words)

    def _set(self, words: list[str]) -> None:
        match words:
            case ["set-goal", name, value]:
                self.goals[name] = self._value(value)
                _ = self.points.pop(f"{name[:-2]}-x", None)
            case ["up-modify-goal", name, how, value]:
                held, other = self.goals.get(name, 0), self._value(value)
                kind = how.partition(":")[2]
                changed = {"=": lambda: other, "+": lambda: held + other, "-": lambda: held - other}
                changed |= {"*": lambda: held * other, "max": lambda: max(held, other), "mod": lambda: held % other}
                self.goals[name] = changed[kind]()
            case ["up-get-fact", "food-amount", _, name]:
                self.goals[name] = self.food
            case ["up-get-point", "12", name]:
                assert self.chosen
                self.points[name] = self.chosen.at
            case ["up-get-object-data", "1", name]:
                assert self.chosen
                self.goals[name] = int(self.chosen.kind)
            case _:
                raise ValueError(words)

    def _spot(self, name: str) -> Spot:
        return self._value(name), self.goals[f"{name[:-2]}-y"]

    def _do(self, action: str, rule: int) -> None:
        words = action.split()
        match words:
            case ["set-goal" | "up-modify-goal" | "up-get-fact" | "up-get-point" | "up-get-object-data", *_]:
                self._set(words)
            case ["up-remove-objects", *rest]:
                self._remove(rest)
            case ["up-target-objects", "0", *_]:
                for n in self.local:
                    self.villagers[n].to, self.villagers[n].idle = self.remote[0].at, False
                    self.gathered.append((self.time, self.remote[0].at))
            case ["up-target-point", name, *_]:
                for n in self.local:
                    self.villagers[n].to, self.villagers[n].idle = self._spot(name), False
                    self.walked.append((self.time, n, self._spot(name)))
            case ["up-create-group", "0", "0", "c:", _]:
                self.group = list(self.local)
            case ["up-build", _, "0", "c:", kind]:
                self.buildings.append((STORES[kind], self.points["gl-forage-spot-x"]))
                self.wood -= 120
            case ["disable-self"]:
                self.off.add(rule)
            case _:
                self._search(words)

    def _move(self) -> None:
        for villager in self.villagers:
            if not villager.to:
                continue
            far = math.dist(villager.at, villager.to)
            step = min(1.0, far)
            ahead = tuple(a + (b - a) * step / far if far else a for a, b in zip(villager.at, villager.to, strict=True))
            if (int(ahead[0]), int(ahead[1])) in self.water or step >= far:
                villager.to, villager.idle = None, True
            if (int(ahead[0]), int(ahead[1])) not in self.water:
                villager.at = cast("Spot", ahead)
        for thing in self.things:
            thing.seen = thing.seen or any(math.dist(v.at, thing.at) <= SIGHT for v in self.villagers)

    def run(self, until: int, income: int = 0) -> None:
        rules = self._rules()
        assert rules
        while self.time < until:
            self.food += income
            self.goals["gl-time"] = self.time
            self._move()
            for place, (facts, actions) in enumerate(rules):
                if place not in self.off and all(self._true(fact) for fact in facts):
                    for action in actions:
                        self._do(action, place)
            self.time += 1
