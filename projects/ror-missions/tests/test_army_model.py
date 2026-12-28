"""A model of what an opponent with a growing army gathers, trains and pays, second by second.

It reads the wanted numbers from his script, and follows the rules of the steps: what army.py asks before it trains a
kind on top. The incomes and the times of training are our own assumption. Nobody has measured them.
"""

import re
from dataclasses import dataclass, field
from functools import cache
from typing import final

import pytest
from mission_reading import rules

from ror_missions.army import PRICES, on_level, price
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.settings import SHARES, Settings, all_settings, numbers

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
BY_HAND = [("ascent-of-egypt-12", 2), ("glory-of-greece-2", 2)]
AGE_FOOD = 1000  # Of the Iron Age.
EXTRA_TIME = 40  # Seconds for one of a kind on top. He has a second building for those that share one with his line.
TRAINING = 26  # Seconds for one soldier. The model has one building for all of them, which is the worst case.
SOLDIER = 50  # Food.
FOOD_A_MINUTE = 19  # What one villager brings from a farm, as test_races.py reckons.
INCOMES = (0.4, 0.7, 1.0, 1.5, 2.5)  # So much of that.
LIVES = (60, 150, 400)  # So long a wave lives.
HOUR = 3600


@cache
def _wanted(mission: str, number: int, level: str) -> int:
    """Give how many soldiers of the start kinds he wants, as his script sets it on a level."""
    text = script_for(load(MISSIONS[mission]), mission, number)
    difficulty = {"standard": "difficulty >= 3", "moderate": "difficulty == 2", "hard": "difficulty <= 1"}[level]
    (first,) = (rule for rule in rules(text) if difficulty in rule and "gl-wanted-1 " in rule)
    return sum(int(str(found[1])) for found in re.finditer(r"set-goal gl-wanted-\d+ (\d+)", first))


def _posts(mission: str, number: int) -> int:
    """Give how many of those stand where they never leave from."""
    found = numbers("moderate", all_settings()[mission][str(number)])
    return _wanted(mission, number, "moderate") - found["gl-wanted-1"] - found.get("gl-wanted-2", 0)


@dataclass(frozen=True)
class Play:
    """One hour: how much he gathers, how long a wave lives, and whether his army grows."""

    income: float
    life: int
    grows: bool = True
    start: int | None = None  # So many soldiers stand at home, and without it those of the map.


@dataclass
class Town:
    food: float
    home: int  # Soldiers who can leave.
    away: list[tuple[int, int]] = field(default_factory=list)  # When they die, and how many.
    waves: list[tuple[int, int]] = field(default_factory=list)  # When each left, and how many.
    bought: dict[str, int] = field(default_factory=dict)  # So many of each kind on top.
    pending: dict[str, int] = field(default_factory=dict)  # When the one in training is done.
    busy: int = 0
    queued: bool = False


@final
class _Player:
    def __init__(self, mission: str, number: int, level: str, play: Play) -> None:
        self.his: Settings = all_settings()[mission][str(number)]
        found = numbers(level, self.his)
        player = load(MISSIONS[mission]).players[number - 1]
        standing = sum(object_name(thing.kind) in self.his.get("trains", {}) for thing in player.objects)
        self.level, self.play = level, play
        ages = self.his.get("town", {}).get("ages", {})
        self.age: int | None = None
        if ages:
            self.age = found["gl-iron-age"]
        self.cap = _wanted(mission, number, level) - _posts(mission, number)
        start = standing - _posts(mission, number) if play.start is None else play.start
        self.town = Town(player.food, start)
        self.size, self.due = found["gl-wave-size"], found["gl-first"]
        self.largest, self.pause, self.smallest = found["gl-largest"], found["gl-pause"], found["gl-smallest"]
        share = self.his.get("town", {}).get("gather", [100])[0]
        self.per_second = found["gl-villagers-wanted"] * share / 100 * FOOD_A_MINUTE / 60 * play.income
        self.steps = [
            (second, name, count)
            for step in self.his.get("army", [])
            for second, wanted, _ in (on_level(level, step),)
            for name, count in wanted.items()
        ]

    def alive(self) -> int:
        return self.town.home + sum(count for _, count in self.town.away)

    def pay(self, second: int) -> None:
        """Pay for one kind on top, when the rules of the script would. Triggers give the technologies for nothing."""
        town = self.town
        if self.age is not None and second >= self.age and town.food >= AGE_FOOD:
            town.food, self.age = town.food - AGE_FOOD, None
        for when, name, count in self.steps if self.play.grows else []:
            if second < when or town.pending.get(name, 0) > second or town.bought.get(name, 0) >= count:
                continue
            if town.food >= price(name, self.level, self.his):
                town.food -= PRICES[name]
                town.bought[name] = town.bought.get(name, 0) + 1
                town.pending[name] = second + EXTRA_TIME

    def train(self, second: int) -> None:
        town = self.town
        if town.queued and second >= town.busy:
            town.home, town.queued = town.home + 1, False
        if not town.queued and second >= town.busy and self.alive() < self.cap and town.food >= SOLDIER:
            town.food -= SOLDIER
            town.queued, town.busy = True, second + TRAINING

    def attack(self, second: int) -> None:
        town, ready = self.town, self.town.home - self.his.get("guards", 0)
        if second >= self.due + self.pause and self.size > ready >= self.smallest:
            self.size = ready
        if second >= self.due and not town.away and ready >= self.size:
            town.home -= self.size
            town.away.append((second + self.play.life, self.size))
            town.waves.append((second, self.size))
            grows = self.his.get("attack", {}).get("grows", 1)
            self.due, self.size = second + self.pause, min(self.size + grows, self.largest)


@cache
def _play(mission: str, number: int, level: str, play: Play) -> Town:
    player = _Player(mission, number, level, play)
    for second in range(HOUR):
        player.town.food += player.per_second
        player.town.away = [each for each in player.town.away if each[0] > second]
        player.train(second)
        player.pay(second)
        player.attack(second)
    return player.town


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize(("mission", "number"), BY_HAND)
def test_no_wave_is_later_or_smaller_for_the_steps(mission: str, number: int, level: str) -> None:
    """A wave may leave sooner: what he pays for a kind on top can put off his last age, which holds food back too."""
    for income in INCOMES:
        for life in LIVES:
            without = _play(mission, number, level, Play(income, life, grows=False)).waves
            with_steps = _play(mission, number, level, Play(income, life))
            assert len(with_steps.waves) >= len(without), (income, life, with_steps.bought)
            for before, after in zip(without, with_steps.waves, strict=False):
                assert after[0] <= before[0], (income, life, before, after, with_steps.bought)
                assert after[1] >= before[1], (income, life, before, after, with_steps.bought)


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize(("mission", "number"), BY_HAND)
def test_each_new_kind_comes_from_the_income_we_assume_on(mission: str, number: int, level: str) -> None:
    """Wood and gold are not in the model. Technologies are not either: triggers give them, whatever he has."""
    named = {name for step in all_settings()[mission][str(number)].get("army", []) for name in step.get("trains", {})}
    for income in INCOMES[2:]:
        for life in LIVES:
            assert set(_play(mission, number, level, Play(income, life)).bought) == named, (income, life)


@pytest.mark.parametrize("level", SHARES)
@pytest.mark.parametrize(("mission", "number"), BY_HAND)
def test_waves_still_come_when_the_first_army_is_gone(mission: str, number: int, level: str) -> None:
    """The soldiers of the outposts counted against his numbers, so he never replaced those who can leave."""
    assert len(_play(mission, number, level, Play(1.5, 60, start=0)).waves) >= 3
