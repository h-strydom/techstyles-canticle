"""The army of an opponent grows better: read from his script, as the game would run it, on each level."""

import json
import math
import operator
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from importlib.resources import files
from typing import cast

import pytest
from mission_reading import rules
from test_trainable import taker

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.limits import studied, trainable
from ror_missions.names import object_name
from ror_missions.opponents import RESEARCHES, script_for
from ror_missions.settings import SHARES, all_settings, rome_id

MISSION = "ascent-of-egypt-12"
MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
CANAANITES = load(MISSIONS[MISSION]).players[1]
HIS = all_settings()[MISSION]["2"]
WEAK = {"Bowman", "Clubman"}
NAMES = (
    *("Bowman", "Improved Bowman", "Clubman", "Short Swordsman", "Chariot", "Chariot Archer", "War Elephant"),
    "Stone Thrower",
)
DIFFICULTY = {"standard": 3, "moderate": 2, "hard": 1}
COMPARE: dict[str, Callable[[int, int], bool]] = {">=": operator.ge, "<=": operator.le, "==": operator.eq}
MAKERS = {
    **{"Bowman": "Archery Range", "Improved Bowman": "Archery Range", "Chariot Archer": "Archery Range"},
    **{"Stone Thrower": "Siege Workshop"},
    **{"Clubman": "Barracks", "Short Swordsman": "Barracks", "Chariot": "Stable", "War Elephant": "Stable"},
}
TREE = cast(
    "dict[str, dict[str, dict[str, object]]]",
    json.loads(files("ror_missions").joinpath("tree.json").read_text(encoding="utf-8")),
)


@dataclass
class Army:
    """What the script wants in a second of the game on a level."""

    wanted: dict[str, int] = field(default_factory=dict)  # By the name of a kind, without those that he wants none of.
    researches: set[int] = field(default_factory=set)
    siege: int = 0

    def forms(self) -> set[int]:
        """Give the form that each wanted kind has with these upgrades."""
        found = set[int]()
        for name in self.wanted:
            form = rome_id(name)
            for number in sorted(self.researches):
                upgrades = cast("list[list[int]]", TREE["techs"][str(number)].get("upgrades", []))
                form = next((new for old, new in upgrades if old == form), form)
            found.add(form)
        return found


def _pairs(pattern: str, text: str) -> list[tuple[str, str]]:
    return [(str(found[1]), str(found[2])) for found in re.finditer(pattern, text)]


def _holds(fact: str, level: str, second: int, goals: dict[str, int]) -> bool:
    words = fact.split()
    if words[0] == "true":
        return True
    if words[0] == "difficulty":
        return bool(COMPARE[words[1]](DIFFICULTY[level], int(words[2])))
    if words[:3] == ["up-compare-goal", "gl-time", "c:>="]:
        return second >= int(words[3])
    if words[:2] == ["up-compare-goal", "gl-step"]:
        return goals["gl-step"] >= int(words[3])
    return words[0] in {"can-research", "can-train", "goal"}  # Money and buildings are there.


def army(level: str, second: int) -> Army:
    text = script_for(load(MISSIONS[MISSION]), MISSION, 2)
    goals, trains, asked = dict[str, int](), dict[str, str](), set[int]()
    kinds = {str(rome_id(name)): name for name in NAMES}
    for rule in rules(text):
        facts, _, actions = rule.partition("=>")
        for kind, place in _pairs(r"unit-type-count-total (\d+) gl-count-(\d+)", actions):
            if kind in kinds:
                trains[kinds[kind]] = f"gl-wanted-{place}"
        asks = [line.strip()[1:-1] for line in facts.strip().splitlines()]
        if not all(_holds(fact, level, second, goals) for fact in asks):
            continue
        for name, value in _pairs(r"\(set-goal (gl-[\w-]+) (-?\d+)\)", actions):
            goals[name] = int(value)
        asked |= {int(str(found[1])) for found in re.finditer(r"\(research (\d+)\)", actions)}
    wanted = {name: goals[goal] for name, goal in trains.items() if goals.get(goal, 0) > 0}
    return Army(wanted, asked - {101, 102, 103}, goals.get("gl-siege", 0))


def _minutes(level: str) -> tuple[int, int]:
    """Give the second of the first wave on a level, and one long after the last step."""
    return round(12 * 60 * SHARES[level].minutes), 90 * 60


@pytest.mark.parametrize("level", SHARES)
def test_the_first_wave_is_the_army_of_the_start(level: str) -> None:
    first = army(level, _minutes(level)[0])
    assert set(first.wanted) == WEAK
    assert first.researches == {RESEARCHES["Woodworking"]}
    assert not first.siege


@pytest.mark.parametrize("level", SHARES)
def test_a_late_wave_is_of_better_kinds_and_upgrades(level: str) -> None:
    late = army(level, _minutes(level)[1])
    assert set(late.wanted) == set(NAMES) - WEAK
    assert late.siege >= 1
    upgraded = {"Composite Bowman": 492, "Long Swordsman": 77}
    assert set(upgraded.values()) <= late.forms()
    named = ("Metalworking", "Scale Armor for Infantry", "Scale Armor for Archers", "Battle Axe")
    assert {RESEARCHES[name] for name in named} <= late.researches


@pytest.mark.parametrize("level", SHARES)
def test_the_army_gets_better_step_by_step(level: str) -> None:
    stages = list[tuple[int, int]]()
    for second in range(_minutes(level)[0], _minutes(level)[1], 30):
        now = army(level, second)
        stage = (len(now.researches), len(now.forms()))
        if not stages or stage != stages[-1]:
            stages.append(stage)
    assert len(stages) >= 5
    assert [each[0] for each in stages] == sorted(each[0] for each in stages)


@pytest.mark.parametrize("level", SHARES)
def test_he_can_train_and_research_each_step_in_time(level: str) -> None:
    player = taker(MISSION, 2)
    standing = [rome_id(object_name(thing.kind)) for thing in CANAANITES.objects]
    town = HIS.get("town", {})
    builds = {*town.get("builds", {}), "House", "Storage Pit", "Granary", "Farm"}
    asked = set(HIS.get("researches", []))
    for step in HIS.get("army", []):
        second = round(step.get("minute", 0) * 60 * SHARES[level].minutes)
        now = army(level, second)
        builds |= set(step.get("builds", {}))
        asked |= set(step.get("researches", []))
        ages = [name for name, due in town.get("ages", {}).items() if level == "hard" or _due(level, due) <= second]
        ids = [RESEARCHES[name] for name in (*asked, *ages)]
        built = [rome_id(name) for name in builds]
        can = trainable(player, standing, built, ids)
        assert not {name for name in now.wanted if rome_id(name) not in can}, step
        assert set(ids) <= studied(player, standing, built, ids), step


def _due(level: str, minute: float) -> int:
    return round((minute + SHARES[level].ages_later) * 60)


def test_whoever_leaves_can_have_been_trained() -> None:
    """A soldier who stands farther from home than `within` never leaves, also a new one beside his building."""
    far = HIS.get("attack", {}).get("within", 0)
    (home,) = (thing for thing in CANAANITES.objects if object_name(thing.kind) == "Town Center")
    built = set(HIS.get("town", {}).get("builds", {}))
    for step in HIS.get("army", []):
        built |= set(step.get("builds", {}))
    for name in NAMES:
        places = [thing for thing in CANAANITES.objects if object_name(thing.kind) == MAKERS[name]]
        assert MAKERS[name] in built or any(math.dist((each.x, each.y), (home.x, home.y)) <= far for each in places)


def test_an_age_comes_before_upgrades() -> None:
    text = script_for(load(MISSIONS[MISSION]), MISSION, 2)
    upgrades = [rule for rule in rules(text) if "gl-step c:>=" in rule and "(research " in rule]
    assert upgrades
    assert all("(goal gl-aging 0)" in rule for rule in upgrades)
    (waits,) = (rule for rule in rules(text) if "(set-goal gl-aging 1)" in rule)
    assert f"(up-research-status c: {RESEARCHES['Iron Age']} == 1)" in waits


def test_the_waves_take_his_siege_weapons() -> None:
    text = script_for(load(MISSIONS[MISSION]), MISSION, 2)
    (leaves,) = (rule for rule in rules(text) if "up-create-group" in rule)
    assert "g: gl-siege" in leaves


def test_nobody_else_has_an_army_that_grows() -> None:
    for mission, players in all_settings().items():
        for number in players:
            if (mission, number) != (MISSION, "2"):
                text = script_for(load(MISSIONS[mission]), mission, int(number))
                assert not re.search(r"gl-step|gl-aging|gl-age-due|gl-form", text), (mission, number)
