"""The owner, 2026-12-28, of "A village has joined you": "Never in normal chat, make it a notification - a message in
the middle of the screen." It names what becomes the person's, by a trigger or by the game's own way.

The tests play the triggers of the lines second by second, with the things that are the person's from each second on.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import ended

from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from scenarios.library import Trigger

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
MIDDLE = 1  # The panel of a message, between the top of the screen and its centre.


# For each mission: what each group says when all of it joins at once, and when only one of it does.
LINES: dict[str, list[tuple[str, str]]] = {
    "glory-of-greece-3": [
        ("A town has joined you", "A town has joined you"),
        ("Soldiers have joined you", "A soldier has joined you"),
        ("Soldiers have joined you", "A soldier has joined you"),
        ("Improved Bowmen have joined you", "An Improved Bowman has joined you"),
        ("Cavalry have joined you", "A Cavalryman has joined you"),
    ],
    "glory-of-greece-5": [("A House and a Priest have joined you", "A House has joined you")],
    "glory-of-greece-7": [("Soldiers have joined you", "A soldier has joined you")],
    "voices-of-babylon-2": [("A village has joined you", "A village has joined you")],
    "voices-of-babylon-3": [
        ("Composite Bowmen have joined you", "A Composite Bowman has joined you"),
        ("Soldiers have joined you", "A soldier has joined you"),
        ("Soldiers have joined you", "A soldier has joined you"),
    ],
    "voices-of-babylon-5": [
        ("A camp has joined you", "A camp has joined you"),
        ("Cavalry have joined you", "A Cavalryman has joined you"),
        ("Villagers have joined you", "A Villager has joined you"),
        ("Ships have joined you", "A ship has joined you"),
        ("Soldiers have joined you", "A soldier has joined you"),
    ],
    "voices-of-babylon-6": [
        ("A village has joined you", "A village has joined you"),
        ("A Storage Pit has joined you", "A Storage Pit has joined you"),
        ("A Market has joined you", "A Market has joined you"),
        ("A Temple has joined you", "A Temple has joined you"),
        ("Catapults have joined you", "A Catapult has joined you"),
    ],
    "voices-of-babylon-7": [
        ("Soldiers have joined you", "A soldier has joined you"),
        ("A Heavy Transport has joined you", "A Heavy Transport has joined you"),
    ],
    "voices-of-babylon-8": [("Soldiers have joined you", "A soldier has joined you")],
    "yamato-1": [
        ("A village has joined you", "A village has joined you"),
        ("Axemen have joined you", "An Axeman has joined you"),
        ("A Light Transport has joined you", "A Light Transport has joined you"),
    ],
    "yamato-3": [
        ("A House, a Heavy Transport and a Priest have joined you", "A camp has joined you"),
        ("A House and a Priest have joined you", "A House has joined you"),
        ("A Scout has joined you", "A Scout has joined you"),
        ("A Heavy Transport has joined you", "A Heavy Transport has joined you"),
        ("A Heavy Transport has joined you", "A Heavy Transport has joined you"),
        ("A Light Transport has joined you", "A Light Transport has joined you"),
    ],
    "yamato-5": [
        ("Soldiers have joined you", "A soldier has joined you"),
        ("Heavy Transports have joined you", "A Heavy Transport has joined you"),
    ],
    "yamato-6": [("A town has joined you", "A town has joined you")],
    "reign-of-the-hittites-2": [
        ("A camp has joined you", "A camp has joined you"),
        ("A camp has joined you", "A camp has joined you"),
        ("A camp has joined you", "A camp has joined you"),
        ("Villagers have joined you", "A Villager has joined you"),
        ("Cavalry have joined you", "A Cavalryman has joined you"),
    ],
    "the-rise-of-rome-4": [
        ("A camp has joined you", "A camp has joined you"),
        ("A camp has joined you", "A camp has joined you"),
        ("A camp has joined you", "A camp has joined you"),
    ],
    "the-rise-of-rome-5": [
        ("Heavy Horse Archers have joined you", "A Heavy Horse Archer has joined you"),
        ("Heavy Horse Archers have joined you", "A Heavy Horse Archer has joined you"),
        ("Heavy Horse Archers have joined you", "A Heavy Horse Archer has joined you"),
    ],
    "ave-caesar-1": [
        ("A town has joined you", "A town has joined you"),
        ("A Villager has joined you", "A Villager has joined you"),
    ],
    "imperium-romanum-2": [
        ("A village has joined you", "A village has joined you"),
        ("A village has joined you", "A village has joined you"),
        ("A camp has joined you", "A camp has joined you"),
        ("A village has joined you", "A village has joined you"),
        ("Houses have joined you", "A House has joined you"),
        ("A House has joined you", "A House has joined you"),
        ("A Storage Pit has joined you", "A Storage Pit has joined you"),
        ("A Dock has joined you", "A Dock has joined you"),
        ("Villagers have joined you", "A Villager has joined you"),
        ("Priests have joined you", "A Priest has joined you"),
    ],
    "imperium-romanum-3": [
        ("A village has joined you", "A village has joined you"),
        ("A Granary has joined you", "A Granary has joined you"),
    ],
    "enemies-of-rome-1": [
        ("Broad Swordsmen have joined you", "A Broad Swordsman has joined you"),
        ("Broad Swordsmen have joined you", "A Broad Swordsman has joined you"),
    ],
    "the-first-punic-war-1": [("Cavalry have joined you", "A Cavalryman has joined you")],
    "the-first-punic-war-3": [("Soldiers have joined you", "A soldier has joined you")],
}


@cache
def _triggers(mission: str) -> list[Trigger]:
    scenario, _ = ended(mission, MISSIONS[mission])
    triggers: list[Trigger] = scenario.trigger_manager.triggers
    return triggers


def _ours(trigger: Trigger) -> bool:
    return trigger.name.startswith(("joined: ", "joining at ", "no more: "))


def _says(mission: str) -> list[Trigger]:
    return [each for each in _triggers(mission) if each.name.startswith("joined: ")]


def _groups(mission: str) -> list[list[Trigger]]:
    """Give the lines of each group: those that end each other."""
    every, found, seen = _triggers(mission), list[list[Trigger]](), set[int]()
    for line in _says(mission):
        if line.trigger_id in seen:
            continue
        others = {each.trigger_id for each in line.effects if each.effect_type == EffectId.DEACTIVATE_TRIGGER} | {
            line.trigger_id
        }
        group = [every[number] for number in sorted(others) if every[number].name.startswith("joined: ")]
        seen |= {each.trigger_id for each in group}
        found.append(group)
    return found


@dataclass(frozen=True)
class Has:
    """What the person has: things by their number, and tiles with a building of his."""

    numbers: frozenset[int] = frozenset()
    tiles: frozenset[tuple[int, int]] = frozenset()


def _holds(trigger: Trigger, has: Has, waited: int) -> bool:
    branches: list[list[bool]] = [[]]
    for each in trigger.conditions:
        if each.condition_type == ConditionId.OR:
            branches.append([])
        elif each.condition_type == ConditionId.TIMER:
            branches[-1].append(waited >= each.timer)
        elif each.condition_type == ConditionId.CAPTURE_OBJECT:
            assert each.source_player == 1
            branches[-1].append(each.unit_object in has.numbers)
        else:
            assert (each.condition_type, each.source_player, each.object_type) == (ConditionId.OBJECTS_IN_AREA, 1, 2)
            branches[-1].append(
                any(each.area_x1 <= x <= each.area_x2 and each.area_y1 <= y <= each.area_y2 for x, y in has.tiles)
            )
    return any(all(branch) for branch in branches)


def _played(mission: str, story: Mapping[int, Has], started: tuple[Trigger, ...] = ()) -> list[str]:
    """Give the lines that stand on the screen in 20 seconds. `story` says from which second on he has what.

    `started` are those that a camp's trigger switches on at the start.
    """
    every = _triggers(mission)
    since = {each.trigger_id: 0 for each in every if _ours(each) and (each.enabled or each in started)}
    has, said = Has(), list[str]()
    for second in range(20):
        has = story.get(second, has)
        for trigger in every:
            number = trigger.trigger_id
            if number not in since or not _holds(trigger, has, second - since[number]):
                continue
            del since[number]
            for effect in trigger.effects:
                if effect.effect_type == EffectId.DISPLAY_INSTRUCTIONS:
                    said.append(effect.message)
                elif effect.effect_type == EffectId.ACTIVATE_TRIGGER:
                    since[effect.trigger_id] = second
                else:
                    assert effect.effect_type == EffectId.DEACTIVATE_TRIGGER
                    _ = since.pop(effect.trigger_id, None)
    return said


def _wanted(group: list[Trigger]) -> list[tuple[str, int]]:
    """Give each thing that the lines of a group ask for: a number, or the first tile of its ground."""
    found = list[tuple[str, int]]()
    for each in (condition for line in group for condition in line.conditions):
        if each.condition_type == ConditionId.CAPTURE_OBJECT:
            found.append(("number", each.unit_object))
        elif each.condition_type == ConditionId.OBJECTS_IN_AREA:
            found.append(("tile", each.area_x1 * 1000 + each.area_y1))
    return list(dict.fromkeys(found))


def _having(things: list[tuple[str, int]]) -> Has:
    return Has(
        frozenset(value for kind, value in things if kind == "number"),
        frozenset(divmod(value, 1000) for kind, value in things if kind == "tile"),
    )


def _switched(mission: str, group: list[Trigger]) -> tuple[Trigger, ...]:
    """Give the triggers of a group that a camp's trigger starts, and nothing for a group that watches by itself."""
    every, mine = _triggers(mission), {each.trigger_id for each in group}
    for camp in every:
        if camp.name.startswith("you come to what belongs to nobody"):
            started = [e.trigger_id for e in camp.effects if e.effect_type == EffectId.ACTIVATE_TRIGGER]
            if mine & set(started):
                return tuple(every[number] for number in started if _ours(every[number]))
    return ()


@pytest.mark.parametrize("mission", MISSIONS)
def test_each_group_says_one_line_for_all_that_join_and_one_for_one(mission: str) -> None:
    said = list[tuple[str, str]]()
    for group in _groups(mission):
        started, things = _switched(mission, group), _wanted(group)
        (together,) = _played(mission, {1: _having(things)}, started)
        (alone,) = _played(mission, {1: _having(things[:1])}, started)
        said.append((together, alone))
    assert said == LINES.get(mission, [])


@pytest.mark.parametrize("mission", LINES)
def test_those_who_join_one_after_another_are_named_together_and_only_once(mission: str) -> None:
    for group in _groups(mission):
        started, things = _switched(mission, group), _wanted(group)
        if len(things) < 2 or started:
            continue
        one_by_one = {1: _having(things[:1]), 2: _having(things)}
        assert len(_played(mission, one_by_one, started)) == 1
        later = {1: _having(things[:1]), 10: _having(things)}
        assert len(_played(mission, later, started)) == 1


@pytest.mark.parametrize("mission", MISSIONS)
def test_nothing_is_said_when_nothing_has_come(mission: str) -> None:
    for group in _groups(mission):
        assert _played(mission, {}, _switched(mission, group)) == []


@pytest.mark.parametrize("mission", MISSIONS)
def test_what_is_built_later_on_the_ground_of_a_camp_says_nothing(mission: str) -> None:
    for group in _groups(mission):
        started, things = _switched(mission, group), _wanted(group)
        if started:
            assert _played(mission, {12: _having(things)}, started) == []


@pytest.mark.parametrize("mission", MISSIONS)
def test_the_lines_stand_in_the_middle_and_none_of_ours_in_the_chat(mission: str) -> None:
    for trigger in _triggers(mission):
        assert not [effect for effect in trigger.effects if effect.effect_type == EffectId.SEND_CHAT]
    for line in _says(mission):
        (shown,) = (each for each in line.effects if each.effect_type == EffectId.DISPLAY_INSTRUCTIONS)
        assert (shown.source_player, shown.instruction_panel_position, shown.display_time) == (1, MIDDLE, 10)


@pytest.mark.parametrize("mission", MISSIONS)
def test_a_line_about_a_building_looks_at_all_of_its_ground(mission: str) -> None:
    """A House has its middle on a tile line. One tile beside the line was not seen to find it in every case."""
    for line in _says(mission):
        for each in line.conditions:
            if each.condition_type == ConditionId.OBJECTS_IN_AREA:
                width, height = each.area_x2 - each.area_x1 + 1, each.area_y2 - each.area_y1 + 1
                assert min(width, height) >= 2
