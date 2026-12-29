"""The Wonders of the last mission of Greece: each at its own minute, with its price there and a place for it.

In version 716 on Hard the site of the Persians came 9 minutes late. Nobody has seen why.
"""

import math
import re
from dataclasses import dataclass, field
from itertools import pairwise
from typing import override

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from test_begun import PASS, _Stand  # pyright: ignore[reportPrivateUsage] it plays the rules of a script

from ror_missions.comfort import Comfort, switched_on
from ror_missions.conversion import left_out, new_object
from ror_missions.ending import end
from ror_missions.grid import on_grid
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.objectives import write
from ror_missions.opponents import script_for
from ror_missions.originals import Original
from ror_missions.reach import footprint
from ror_missions.settings import all_settings, numbers
from ror_missions.wonder_sites import sites
from scenarios.library import Scenario, Trigger, blank

GREECE = "glory-of-greece-8"
EBER_NARI, PERSIA = 3, 4
WOOD, STONE, GOLD = 1, 2, 3
PRICE = 1000  # Of each, by the tree of the game.
LEVELS = {"standard": 3, "moderate": 2, "hard": 1}  # As the commands count them.
BEGUN, FALLEN = 50, 20  # The signals about a Wonder, and what a script is told. Plus the number of the player.
AT_LEAST = 4


def _mission(name: str) -> Original:
    (found,) = (each for each in all_missions(KEPT) if short_name(each) == name)
    return wanted(load(found), name, switched_on())


def _ended(name: str) -> Scenario:
    original, scenario = _mission(name), blank()
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    _ = end(scenario, original, {thing.id: thing.id for thing in things}, name, switched_on())
    return scenario


@dataclass
class _Money:
    """The triggers about the price of one Wonder, played second by second for one opponent."""

    scenario: Scenario
    number: int
    level: int
    stock: dict[int, int] = field(default_factory=dict[int, int])
    begun: bool = False
    second: int = 0
    _all: list[Trigger] = field(init=False)
    _on: set[int] = field(init=False)
    _waited: dict[int, int] = field(init=False)
    _values: dict[int, int] = field(init=False)

    def __post_init__(self) -> None:
        mine = f"({self.number}): the price of his Wonder"
        self._all = [each for each in self.scenario.trigger_manager.triggers if mine in each.name]
        self._on = {each.trigger_id for each in self._all if each.enabled}
        self._waited = {}
        self._values = {}

    def until(self, second: int) -> None:
        while self.second < second:
            self.second += 1
            for number in self._on:
                self._waited[number] = self._waited.get(number, 0) + 1
            for trigger in self._all:
                if trigger.trigger_id in self._on and self._holds(trigger):
                    self._on.discard(trigger.trigger_id)
                    self._do(trigger)

    def _holds(self, trigger: Trigger) -> bool:
        for each in trigger.conditions:
            match each.condition_type:
                case ConditionId.TIMER:
                    true = self._waited.get(trigger.trigger_id, 0) >= each.timer
                case ConditionId.DIFFICULTY_LEVEL:
                    true = (self.level == each.quantity) != (each.inverted == 1)
                case ConditionId.ACCUMULATE_ATTRIBUTE:
                    true = (self.stock.get(each.attribute, 0) >= each.quantity) != (each.inverted == 1)
                case ConditionId.VARIABLE_VALUE:
                    true = self._values.get(each.variable, 0) == each.quantity
                case ConditionId.AI_SIGNAL:
                    true = self.begun and each.ai_signal == BEGUN + self.number
                case _:
                    raise AssertionError(trigger.name)
            if not true:
                return False
        return True

    def _do(self, trigger: Trigger) -> None:
        for each in trigger.effects:
            match each.effect_type:
                case EffectId.ACTIVATE_TRIGGER:
                    self._on.add(each.trigger_id)
                case EffectId.DEACTIVATE_TRIGGER:
                    self._on.discard(each.trigger_id)
                case EffectId.CHANGE_VARIABLE:
                    self._values[each.variable] = int(each.quantity)
                case EffectId.MODIFY_RESOURCE:
                    self.stock[each.tribute_list] = int(each.quantity)
                case _:
                    raise AssertionError(trigger.name)

    def can_pay(self) -> bool:
        return all(self.stock.get(each, 0) >= PRICE for each in (WOOD, STONE, GOLD))


def _latest(number: int, level: str) -> int:
    return numbers(level, all_settings()[GREECE][str(number)])["gl-wonder-latest"]


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize(("number", "minute"), [(PERSIA, 20), (EBER_NARI, 25)])
def test_he_begins_at_his_minute_on_every_level(number: int, minute: int, level: str) -> None:
    """The owner, 2026-12-29: "Have wonders build at predetermined times, not after destroying one"."""
    found = numbers(level, all_settings()[GREECE][str(number)])
    assert found["gl-wonder-latest"] == minute * 60
    assert "gl-wonder-wait" not in found
    was_saving = {PERSIA: (560, 373, 140), EBER_NARI: (560, 373, 269)}[number][list(LEVELS).index(level)]
    assert 0 < found["gl-wonder-lead"] <= was_saving  # Until then he trains and attacks.


@pytest.mark.parametrize("number", [EBER_NARI, PERSIA])
def test_no_other_wonder_moves_his_minute(number: int) -> None:
    text = script_for(_mission(GREECE), GREECE, number)
    assert f"(event-detected trigger {FALLEN + number})" not in text
    assert "gl-wonder-sooner g:+" not in text
    triggers = _ended(GREECE).trigger_manager.triggers
    told = [
        each.name
        for each in triggers
        for one in each.effects
        if one.effect_type == EffectId.AI_SCRIPT_GOAL and one.ai_script_goal == FALLEN + number
    ]
    assert told == []
    assert [each.name for each in triggers if "after the one before" in each.name] == []


@pytest.mark.parametrize("level", LEVELS)
@pytest.mark.parametrize("number", [EBER_NARI, PERSIA])
def test_he_can_pay_for_his_wonder_at_his_minute(number: int, level: str) -> None:
    latest = _latest(number, level)
    money = _Money(_ended(GREECE), number, LEVELS[level])
    money.until(latest - 1)
    assert money.stock == {}  # Until then his villagers bring it.
    money.until(latest + 1)
    assert money.can_pay()
    money.stock = {}  # He has paid.
    money.until(latest + 600)
    assert money.stock == {}  # Only once.


def test_nobody_pays_for_a_wonder_that_he_has_begun_from_his_own_stock() -> None:
    money = _Money(_ended(GREECE), PERSIA, LEVELS["hard"])
    money.until(100)
    money.begun = True
    money.until(3000)
    assert money.stock == {}


def test_a_stock_that_is_full_gets_nothing_later() -> None:
    latest = _latest(PERSIA, "hard")
    money = _Money(_ended(GREECE), PERSIA, LEVELS["hard"])
    money.stock = {STONE: 5000}
    money.until(latest + 30)
    money.stock = {}
    money.until(latest + 600)
    assert money.stock == {}


def _orders(number: int, passes: int) -> list[tuple[int, int] | None]:
    """Give where he orders his Wonder while the game finds no place: a spot, or wherever the game likes."""
    stand = _Stand(script_for(_mission(GREECE), GREECE, number), 0)
    found = list[tuple[int, int] | None]()
    for _ in range(passes):
        _ = stand.goals.pop(457 + 2, None)
        if "builds" in stand.turn(0):
            x = stand.goal("gl-wonder-x")
            found.append((x, stand.goal("gl-wonder-y")) if x >= 0 else None)
    return found


@pytest.mark.parametrize("number", [EBER_NARI, PERSIA])
def test_he_does_not_order_it_at_the_same_place_again_and_again(number: int) -> None:
    orders = _orders(number, 10)
    spots = {each for each in orders if each}
    assert None in orders  # The free order stays one of them.
    assert len(spots) >= 3
    assert all(one != other for one, other in pairwise(orders))
    original = _mission(GREECE)
    player = original.players[number - 1]
    (home,) = (each for each in player.objects if object_name(each.kind) == "Town Center")
    things = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    for x, y in spots:
        assert max(abs(x - home.x), abs(y - home.y)) <= 25
        for thing in things:
            if not left_out(thing.kind) and (size := footprint(kind := new_object(thing.kind))):
                at_x, at_y = on_grid(kind, thing.x, thing.y)
                assert not (abs(at_x - x - 0.5) < size[0] + 2.5 and abs(at_y - y - 0.5) < size[1] + 2.5)
    assert min(math.dist(one, other) for one in spots for other in spots if one != other) >= 5


class _Waiting(_Stand):
    """His order for a Wonder waits for a place, while `waits` is true."""

    waits: bool = True

    @override
    def holds(self, fact: list[str]) -> bool:
        return (self.waits and fact[0] == "up-pending-placement") or super().holds(fact)


def test_an_order_that_waits_for_a_place_is_no_begun_wonder() -> None:
    stand = _Waiting(script_for(_mission(GREECE), GREECE, PERSIA), 0)
    assert [each for _ in range(8) for each in stand.turn(1) if each == str(BEGUN + PERSIA)] == []


def test_an_order_that_waits_after_the_wonder_was_begun_loses_nothing() -> None:
    """It would tell the triggers that the Wonder is lost: Nineveh would be won at once."""
    for mission, number in ((GREECE, PERSIA), ("voices-of-babylon-8", 2)):
        stand = _Waiting(script_for(_mission(mission), mission, number), 0)
        stand.waits = False
        told = [each for _ in range(8) for each in stand.turn(1) if each == str(BEGUN + number)]
        assert told == [str(BEGUN + number)]
        stand.waits = True
        assert [each for _ in range(8) for each in stand.turn(1) if each != "builds"] == []


def _builds_something_else(rule: str) -> bool:
    actions = rule.partition("=>")[2]
    return bool(re.search(r"\((?:build |up-build [^()]*? c: )(?!276\b)", actions))


@pytest.mark.parametrize("number", [EBER_NARI, PERSIA])
def test_the_wood_is_held_until_he_has_begun_and_not_for_ever(number: int) -> None:
    text = script_for(_mission(GREECE), GREECE, number)
    others = [rule for rule in text.split("(defrule")[1:] if _builds_something_else(rule)]
    assert len(others) >= 5
    assert all("(goal gl-wonder-keeps 0)" in rule.partition("=>")[0] for rule in others)
    latest = _latest(number, "moderate")
    stand = _Stand(text, 0)

    def held(second: int, wonders: int = 0) -> int:
        stand.clock = second - PASS
        _ = stand.turn(wonders)
        return stand.goal("gl-wonder-keeps")

    assert [held(latest - 60), held(latest + 5), held(latest + 100)] == [0, 1, 1]
    assert held(latest + 200) == 0  # A place that he never finds does not stop his town for good.
    assert held(latest + 120, wonders=1) == 0


@pytest.mark.parametrize(("mission", "number"), [(GREECE, EBER_NARI), (GREECE, PERSIA), ("imperium-romanum-5", 2)])
def test_his_places_are_on_ground_that_takes_a_building(mission: str, number: int) -> None:
    """Shallows and beach carry feet, and no building. One place of the Huns lay in a ford."""
    original = _mission(mission)
    places = sites(original, original.players[number - 1])
    assert places
    for x, y in places:
        ground = {
            original.terrain[(y + down) * original.width + x + across]
            for across in range(-3, 4)
            for down in range(-3, 4)
        }
        assert not ground & {1, 2, 4, 22}, (x, y)  # Water, beach, shallows and deep water.


@pytest.mark.parametrize(
    ("mission", "number", "who"),
    [
        (GREECE, EBER_NARI, "The Satrapy of Eber-Nari"),
        (GREECE, PERSIA, "The Persian Army"),
        ("imperium-romanum-5", 2, "The Huns"),  # More than one, so "have".
        ("voices-of-babylon-8", 2, "Nineveh"),
    ],
)
def test_the_screen_says_who_has_begun_a_wonder(mission: str, number: int, who: str) -> None:
    triggers = _ended(mission).trigger_manager.triggers
    heard = [
        each
        for each in triggers
        if [one.ai_signal for one in each.conditions if one.condition_type == ConditionId.AI_SIGNAL] == [BEGUN + number]
    ]
    said = [
        (one.effect_type, one.message, one.instruction_panel_position)
        for each in heard
        for one in each.effects
        if one.effect_type in (EffectId.DISPLAY_INSTRUCTIONS, EffectId.SEND_CHAT)
    ]
    verb = "have" if who.endswith("Huns") else "has"
    assert said == [(EffectId.DISPLAY_INSTRUCTIONS, f"{who} {verb} begun a Wonder.", 1)]


def test_the_enemies_are_not_done_while_one_of_them_will_still_build_a_wonder() -> None:
    mission = _mission(GREECE)
    scenario = blank()
    things = [*mission.neutral, *(thing for player in mission.players for thing in player.objects)]
    reader = end(scenario, mission, {thing.id: thing.id for thing in things}, GREECE, Comfort())
    write(scenario, reader, mission, GREECE, "Objectives:\n• Defeat them\n• Build a Wonder")
    triggers = scenario.trigger_manager.triggers
    had = dict[int, int]()  # For each builder, the variable that is 1 once he has begun one or is gone.
    for number in (EBER_NARI, PERSIA):
        (heard,) = (each for each in triggers if each.name == f"player {number} has had his Wonder, he has begun it")
        (beaten,) = (each for each in triggers if each.name == f"player {number} has had his Wonder, he is defeated")
        assert [one.ai_signal for one in heard.conditions] == [BEGUN + number]
        ((variable, value),) = ((one.variable, one.quantity) for one in heard.effects)
        assert [(one.variable, one.quantity) for one in beaten.effects] == [(variable, value)] == [(variable, 1)]
        had[number] = variable
    looks = [
        each
        for each in triggers
        if set(had.values())
        <= {
            one.variable
            for one in each.conditions
            if one.condition_type == ConditionId.VARIABLE_VALUE and one.comparison == AT_LEAST
        }
    ]
    assert looks
