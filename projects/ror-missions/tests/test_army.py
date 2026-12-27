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
from mission_reading import picking, rules
from test_trainable import taker

from ror_missions.army import BUSY
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.limits import studied, trainable
from ror_missions.names import object_name
from ror_missions.opponents import RESEARCHES, general, script_for
from ror_missions.settings import SHARES, Settings, all_settings, numbers, rome_id
from ror_missions.waves import leader

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
BY_HAND = [("ascent-of-egypt-12", 2), ("glory-of-greece-2", 2)]
# What the army is made of at the end, and what must be researched on the way.
LATE = {
    "ascent-of-egypt-12": {
        *("Improved Bowman", "Short Swordsman", "Chariot", "Chariot Archer", "War Elephant", "Stone Thrower"),
    },
    "glory-of-greece-2": {"Scout", "Short Swordsman", "Hoplite"},
}
UPGRADED = {"ascent-of-egypt-12": {492, 77}, "glory-of-greece-2": {75}}  # Composite Bowman, Long and Broad Swordsman.
ARMOUR = {
    "ascent-of-egypt-12": ("Battle Axe", "Metalworking", "Scale Armor for Infantry", "Scale Armor for Archers"),
    "glory-of-greece-2": ("Toolworking", "Metalworking", "Scale Armor for Infantry", "Bronze Shield"),
}
MAKERS = {
    **{"Bowman": "Archery Range", "Improved Bowman": "Archery Range", "Chariot Archer": "Archery Range"},
    **{"Stone Thrower": "Siege Workshop", "Hoplite": "Academy", "Scout": "Stable"},
    **{"Clubman": "Barracks", "Short Swordsman": "Barracks", "Chariot": "Stable", "War Elephant": "Stable"},
}
DIFFICULTY = {"standard": 3, "moderate": 2, "hard": 1}
COMPARE: dict[str, Callable[[int, int], bool]] = {
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
    "==": operator.eq,
}
SPARE = "(up-compare-goal gl-ready g:>= gl-wave-size)"
TREE = cast(
    "dict[str, dict[str, dict[str, object]]]",
    json.loads(files("ror_missions").joinpath("tree.json").read_text(encoding="utf-8")),
)
each_army = pytest.mark.parametrize(("mission", "number"), BY_HAND)


def _his(mission: str, number: int) -> Settings:
    return all_settings()[mission][str(number)]


def _text(mission: str, number: int) -> str:
    return script_for(load(MISSIONS[mission]), mission, number)


def _names(mission: str, number: int) -> set[str]:
    steps = _his(mission, number).get("army", [])
    found = set(_his(mission, number).get("trains", {}))
    return found.union(*({*each.get("instead", {}), *each.get("trains", {})} for each in steps))


@dataclass
class Army:
    """What the script trains and has researched in a second of the game on a level."""

    kinds: set[str] = field(default_factory=set)
    researches: set[int] = field(default_factory=set)
    siege: int = 0

    def forms(self) -> set[int]:
        """Give the form that each kind has with these upgrades."""
        found = set[int]()
        for name in self.kinds:
            form = rome_id(name)
            for number in sorted(self.researches):
                upgrades = cast("list[list[int]]", TREE["techs"][str(number)].get("upgrades", []))
                form = next((new for old, new in upgrades if old == form), form)
            found.add(form)
        return found


def _parts(text: str) -> list[str]:
    """Give the facts in a list such as that of `or`."""
    found, depth, start = list[str](), 0, 0
    for place, mark in enumerate(text):
        if mark == "(":
            start = place + 1 if depth == 0 else start
            depth += 1
        elif mark == ")":
            depth -= 1
            if depth == 0:
                found.append(text[start:place])
    return found


def _holds(fact: str, level: str, second: int, goals: dict[str, int]) -> bool:
    """Say whether a fact holds when nothing is short: money, buildings, and soldiers for the next wave."""
    words = fact.split()
    if words[0] in {"or", "not"}:
        parts = [_holds(part, level, second, goals) for part in _parts(fact)]
        return any(parts) if words[0] == "or" else not any(parts)
    if words[0] == "difficulty":
        return COMPARE[words[1]](DIFFICULTY[level], int(words[2]))
    if words[0] != "up-compare-goal":
        return words[0] not in {"up-research-status", "event-detected", "timer-triggered"}
    name, how, value = words[1:]
    if name in {"gl-time", "gl-step"} and how.startswith("c:"):
        return COMPARE[how[2:]](second if name == "gl-time" else goals["gl-step"], int(value))
    return not value.startswith("gl-wanted-") or goals.get(value, 0) > 0


def _pairs(pattern: str, text: str) -> list[tuple[str, str]]:
    return [(str(found[1]), str(found[2])) for found in re.finditer(pattern, text)]


def army(mission: str, number: int, level: str, second: int) -> Army:
    goals, asked, trained = dict[str, int](), set[int](), set[int]()
    for rule in rules(_text(mission, number)):
        facts, _, actions = rule.partition("=>")
        if not all(_holds(fact, level, second, goals) for fact in _parts(facts)):
            continue
        for name, value in _pairs(r"\(set-goal (gl-[\w-]+) (-?\d+)\)", actions):
            goals[name] = int(value)
        asked |= {int(str(found[1])) for found in re.finditer(r"\(research (\d+)\)", actions)}
        trained |= {int(str(found[1])) for found in re.finditer(r"\(train (\d+)\)", actions)}
    kinds = {name for name in _names(mission, number) if rome_id(name) in trained}
    return Army(kinds, asked - {101, 102, 103}, goals.get("gl-siege", 0))


def _minutes(mission: str, number: int, level: str) -> tuple[int, int]:
    """Give the second of the first wave on a level, and one long after the last step."""
    return numbers(level, _his(mission, number))["gl-first"], 120 * 60


@each_army
@pytest.mark.parametrize("level", SHARES)
def test_the_first_wave_is_the_army_of_the_start(mission: str, number: int, level: str) -> None:
    first = army(mission, number, level, _minutes(mission, number, level)[0])
    assert first.kinds == set(_his(mission, number).get("trains", {}))
    assert first.researches == {RESEARCHES[name] for name in _his(mission, number).get("researches", [])}
    assert not first.siege


@each_army
@pytest.mark.parametrize("level", SHARES)
def test_a_late_wave_is_of_better_kinds_and_upgrades(mission: str, number: int, level: str) -> None:
    late = army(mission, number, level, _minutes(mission, number, level)[1])
    assert late.kinds == LATE[mission]
    assert UPGRADED[mission] <= late.forms()
    assert {RESEARCHES[name] for name in ARMOUR[mission]} <= late.researches


@each_army
@pytest.mark.parametrize("level", SHARES)
def test_the_army_gets_better_step_by_step(mission: str, number: int, level: str) -> None:
    stages = list[tuple[int, int]]()
    for second in range(*_minutes(mission, number, level), 30):
        now = army(mission, number, level, second)
        stage = (
            len(now.researches),
            len(now.forms() - {rome_id(name) for name in _his(mission, number).get("trains", {})}),
        )
        if not stages or stage != stages[-1]:
            stages.append(stage)
    assert len(stages) >= 4
    assert [each[0] for each in stages] == sorted(each[0] for each in stages)


@each_army
@pytest.mark.parametrize("level", SHARES)
def test_he_can_train_and_research_each_step_in_time(mission: str, number: int, level: str) -> None:
    player, his = taker(mission, number), _his(mission, number)
    standing = [rome_id(object_name(thing.kind)) for thing in load(MISSIONS[mission]).players[number - 1].objects]
    town = his.get("town", {})
    builds = {*town.get("builds", {}), "House", "Storage Pit", "Granary", "Farm"}
    asked = set(his.get("researches", []))
    for step in his.get("army", []):
        second = round(step.get("minute", 0) * 60 * SHARES[level].minutes)
        now = army(mission, number, level, second)
        builds |= set(step.get("builds", {}))
        asked |= set(step.get("researches", []))
        ages = [name for name, due in town.get("ages", {}).items() if level == "hard" or _due(level, due) <= second]
        ids = [RESEARCHES[name] for name in (*asked, *ages)]
        built = [rome_id(name) for name in builds]
        can = trainable(player, standing, built, ids)
        assert not {name for name in now.kinds if rome_id(name) not in can}, step
        assert set(ids) <= studied(player, standing, built, ids), step


def _due(level: str, minute: float) -> int:
    return round((minute + SHARES[level].ages_later) * 60)


@each_army
def test_the_waves_are_neither_later_nor_smaller(mission: str, number: int) -> None:
    """Minutes, sizes and targets are as without the steps, and whoever can leave counts as before."""
    original, his = load(MISSIONS[mission]), _his(mission, number)
    without = cast("Settings", cast("object", {name: value for name, value in his.items() if name != "army"}))
    leads = leader(original, original.players[number - 1], mission)
    with_steps, plain = general(his, leads), general(without, leads)
    for level in SHARES:
        before, after = numbers(level, without), numbers(level, his)
        assert {name: after[name] for name in before} == before

    def waves(text: str) -> list[str]:
        """Give the rules that time, size, pick and aim a wave, without the line that finds its siege weapons."""
        marks = ("(up-create-group", "(up-find-remote", "gl-next-wave", "(up-modify-goal gl-wave-size")
        listed = [re.sub(r"\n[^\n]*g: gl-siege\)", "", rule.partition("\n;")[0]).strip() for rule in rules(text)]
        # A long pick stands in several rules with the same facts. Where it is cut depends on the line left out.
        whole: list[list[str]] = []
        for rule in listed:
            facts, _, actions = rule.partition("=>")
            if whole and whole[-1][0] == facts and "up-" in facts:
                whole[-1][1] = whole[-1][1].rstrip().removesuffix(")").rstrip() + actions
            else:
                whole.append([facts, actions])
        found = (f"{facts}=>{actions}" for facts, actions in whole)
        kept = (rule for rule in found if any(mark in rule for mark in marks) and "gl-step" not in rule)
        return [
            rule
            for rule in kept
            if not any(mark in rule for mark in ("(set-goal gl-holding", "gl-until-next", "(set-goal gl-reach"))
        ]

    assert waves(with_steps) == waves(plain)


@each_army
def test_upgrades_and_new_kinds_take_only_what_the_next_wave_leaves(mission: str, number: int) -> None:
    listed, his = rules(_text(mission, number)), _his(mission, number)
    upgrades = [rule for rule in listed if "gl-step c:>=" in rule and "(research " in rule]
    assert upgrades
    paid = ("(up-group-size c: wave < 1)", "(food-amount >= ")
    for rule in upgrades:
        assert all(each in rule for each in paid), rule
        assert "(goal gl-aging 0)" in rule
    for name, (_, seconds) in BUSY.items():
        for rule in (rule for rule in upgrades if f"(research {RESEARCHES.get(name)})" in rule):
            assert f"(up-compare-goal gl-until-next c:>= {seconds})" in rule, name
    for step in his.get("army", []):
        for name in step.get("trains", {}):
            for train in (rule for rule in listed if f"(train {rome_id(name)})" in rule):
                assert all(each in train for each in (*paid, SPARE)), name
    assert not [rule for rule in listed if "gl-step" in rule and "(set-goal gl-holding 1)" in rule]


@each_army
def test_a_newer_kind_takes_the_place_of_the_older_one(mission: str, number: int) -> None:
    """Both count against one number. When the newer one cannot be trained, the older one comes as before."""
    listed, his = rules(_text(mission, number)), _his(mission, number)
    for step in his.get("army", []):
        for new, old in step.get("instead", {}).items():
            (train,) = (rule for rule in listed if f"(train {rome_id(old)})" in rule)
            assert f"(not (can-train {rome_id(new)}))" in train
            (newer,) = (rule for rule in listed if f"(train {rome_id(new)})" in rule)
            count = re.search(r"up-compare-goal (gl-count-\d+) g:< (gl-wanted-\d+)", train)
            assert count
            assert f"up-compare-goal {count[1]} g:< {count[2]}" in newer
            assert any(f"(up-modify-goal {count[1]} g:+ gl-count-" in rule for rule in listed)


@each_army
def test_whoever_leaves_can_have_been_trained(mission: str, number: int) -> None:
    """A soldier who stands farther from home than `within` never leaves, also a new one beside his building."""
    his, player = _his(mission, number), load(MISSIONS[mission]).players[number - 1]
    if not (far := his.get("attack", {}).get("within", 0)):
        return
    (home,) = (thing for thing in player.objects if object_name(thing.kind) == "Town Center")
    built = set(his.get("town", {}).get("builds", {})).union(*(each.get("builds", {}) for each in his.get("army", [])))
    for name in _names(mission, number):
        places = [thing for thing in player.objects if object_name(thing.kind) == MAKERS[name]]
        assert MAKERS[name] in built or any(math.dist((each.x, each.y), (home.x, home.y)) <= far for each in places)


def test_an_age_comes_before_upgrades() -> None:
    (waits,) = (rule for rule in rules(_text("ascent-of-egypt-12", 2)) if "(set-goal gl-aging 1)" in rule)
    assert f"(up-research-status c: {RESEARCHES['Iron Age']} == 1)" in waits


def test_the_waves_take_his_siege_weapons() -> None:
    assert "g: gl-siege" in picking(_text("ascent-of-egypt-12", 2))
