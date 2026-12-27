"""Naval Warfare: the owner met at most 2 ships of the Libyans, and no fight at sea (2026-12-27).

The model is what their town gathers and pays, second by second, in the order of their script. The prices and the
times of training are those of the data of Return of Rome. What a villager brings is our own assumption, as in the
other models, and so is that all their ships and soldiers live until they are sent.
"""

from collections import Counter
from functools import cache
from typing import final

import pytest

from ror_missions.settings import MINUTE, SHARES, Settings, all_settings, numbers

MISSION = "ascent-of-egypt-10"
WOOD_A_SECOND, FOOD_A_SECOND = 0.4, 19 / 60  # What a villager brings.
VILLAGER, VILLAGER_TIME = 50, 20  # Food and seconds.
WOOD = {"Dock": 100, "Archery Range": 150, "Market": 150, "Government Center": 175, "Temple": 200}
FARM, HOUSE, PIT, WOODWORKING = 75, 30, 120, (120, 75)  # Wood, but the last is food and wood.
BUILDING_TIME = 45
# Food, wood, seconds, and where it is trained.
UNITS = {
    "Light Transport": (0, 150, 75, "Dock"),
    "Scout Ship": (0, 135, 70, "Dock"),
    "Bowman": (40, 20, 30, "Archery Range"),
    "Clubman": (50, 0, 26, "Barracks"),
}
SHIPS_AT_THE_START, BOWMEN_AT_THE_START, VILLAGERS_AT_THE_START = 2, 5, 3
SHIPS_BY_MINUTE_20 = {"standard": 5, "moderate": 7, "hard": 7}  # Hard wants 9.
ROOM_AT_THE_START, A_HOUSE = 20, 4  # The Town Center and four Houses.


def _his() -> Settings:
    return all_settings()[MISSION]["2"]


@final
class _Town:
    def __init__(self, level: str) -> None:
        self.his, self.found = _his(), numbers(level, _his())
        town = self.his.get("town", {})
        self.shares = tuple(part / 100 for part in town.get("gather", [100, 0])[:2])
        self.wanted = {
            name: self.found[f"gl-wanted-{place}"] for place, name in enumerate(self.his.get("trains", {}), start=1)
        }
        self.food, self.wood = 100.0 + town.get("food", 0), 100.0 + town.get("wood", 0)
        self.have = Counter({"villager": VILLAGERS_AT_THE_START, "Scout Ship": SHIPS_AT_THE_START, "Barracks": 1})
        self.have["Bowman"] = BOWMEN_AT_THE_START
        self.room, self.busy = ROOM_AT_THE_START, Counter[str]()
        self.coming = list[tuple[int, str]]()  # Buildings and people, with the second in which each is done.
        self.size, self.due, self.away = self.found["gl-wave-size"], self.found["gl-first"], 0
        self.waves = list[tuple[int, int]]()

    def on_the_way(self, what: str) -> int:
        return sum(each == what for _, each in self.coming)

    def alive(self) -> int:
        return sum(self.have[name] + self.on_the_way(name) for name in ("villager", *UNITS))

    def ready(self) -> int:
        return self.have["Scout Ship"] - self.away - self.his.get("guards", 0)

    def gather(self) -> None:
        food, wood = self.shares
        self.food += self.have["villager"] * food * FOOD_A_SECOND
        self.wood += self.have["villager"] * wood * WOOD_A_SECOND

    def finish(self, now: int) -> None:
        for done, what in [each for each in self.coming if each[0] <= now]:
            self.coming.remove((done, what))
            self.have[what] += 1
            self.room += A_HOUSE if what == "House" else 0

    def build(self, now: int) -> None:
        """In the order of the script: each rule pays for its building when its turn comes."""
        houses, farms = self.on_the_way("House"), self.on_the_way("farm")
        orders = [("House", HOUSE, self.room - self.alive() < A_HOUSE and houses < 2)]
        orders.append(("pit", PIT, not self.have["pit"]))
        builds = self.his.get("town", {}).get("builds", {})
        orders += [(name, WOOD[name], self.have[name] < count) for name, count in builds.items()]
        short = self.have["farm"] + farms < self.found["gl-farms-wanted"]
        orders.append(("farm", FARM, self.have["villager"] >= 8 and short and farms < 2))
        for name, price, due in orders:
            if due and self.wood >= price and (name in {"House", "farm"} or not self.on_the_way(name)):
                self.wood -= price
                self.coming.append((now + BUILDING_TIME, name))

    def research(self) -> bool:
        """Research Woodworking, and say whether everything else still waits for it."""
        food, wood = WOODWORKING
        if self.have["Market"] and not self.have["Woodworking"] and self.food >= food and self.wood >= wood:
            self.food, self.wood, self.have["Woodworking"] = self.food - food, self.wood - wood, 1
        return self.have["Market"] > 0 and not self.have["Woodworking"]

    def villager(self, now: int) -> None:
        saving = self.due - 4 * MINUTE < now <= self.due and self.ready() < self.size
        missing = self.have["villager"] + self.on_the_way("villager") < self.found["gl-villagers-wanted"]
        free = self.busy["Town Center"] <= now and self.alive() < self.room
        if not saving and missing and free and self.food >= VILLAGER:
            self.food, self.busy["Town Center"] = self.food - VILLAGER, now + VILLAGER_TIME
            self.coming.append((now + VILLAGER_TIME, "villager"))

    def train(self, now: int, name: str) -> None:
        eats, burns, time, at = UNITS[name]
        kept = self.his.get("landing", {}).get("wood", 0)
        transport = self.have["Light Transport"] + self.on_the_way("Light Transport")
        if self.have["villager"] < 6 or (name == "Scout Ship" and not transport and self.wood < kept):
            return
        for each in range(self.have[at]):
            slot = f"{at} {each}"
            missing = self.have[name] + self.on_the_way(name) < self.wanted[name]
            free = self.busy[slot] <= now and self.alive() < self.room
            if missing and free and self.food >= eats and self.wood >= burns:
                self.food, self.wood, self.busy[slot] = self.food - eats, self.wood - burns, now + time
                self.coming.append((now + time, name))

    def attack(self, now: int) -> None:
        if now >= self.due and self.ready() >= self.size:
            self.waves.append((now, self.size))
            self.away += self.size
            grows = self.his.get("attack", {}).get("grows", 1)
            self.due, self.size = now + self.found["gl-pause"], min(self.size + grows, self.found["gl-largest"])


@cache
def _play(level: str, seconds: int) -> tuple[Counter[str], list[tuple[int, int]]]:
    """Give what he has after so long, and when each wave of ships left with how many."""
    town = _Town(level)
    for now in range(seconds):
        town.gather()
        town.finish(now)
        town.build(now)
        holding = town.research()
        if not holding:
            town.villager(now)
            for name in town.wanted:
                town.train(now, name)
        town.attack(now)
    return town.have, town.waves


@pytest.mark.parametrize("level", SHARES)
def test_the_first_wave_of_ships_leaves_at_its_minute(level: str) -> None:
    first = numbers(level, _his())["gl-first"]
    _, waves = _play(level, first + MINUTE)
    assert waves
    assert waves[0][0] <= first + 30


@pytest.mark.parametrize("level", SHARES)
def test_the_fleet_grows_by_minute_20(level: str) -> None:
    have, _ = _play(level, 20 * MINUTE)
    assert have["Scout Ship"] >= SHIPS_BY_MINUTE_20[level]
    assert numbers(level, _his())["gl-wanted-2"] >= SHIPS_BY_MINUTE_20[level]


def test_no_first_wave_is_a_single_ship() -> None:
    assert min(numbers(level, _his())["gl-wave-size"] for level in SHARES) == 2


@pytest.mark.parametrize("level", SHARES)
def test_the_ships_do_not_starve_the_landing(level: str) -> None:
    found = numbers(level, _his())
    have, _ = _play(level, found["gl-landing-starts"])
    assert have["Light Transport"] == 1
    soldiers = have["Bowman"] + have["Clubman"]
    assert soldiers - _his().get("landing", {}).get("guards", 0) >= found["gl-landing-holds"]


def test_he_has_two_or_three_docks() -> None:
    assert _his().get("town", {}).get("builds", {}).get("Dock", 0) in {2, 3}
