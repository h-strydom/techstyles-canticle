"""The owner, 2026-12-28, of "A village has joined you": "Never in normal chat, make it a notification - a message in
the middle of the screen." It names what becomes the person's, by a trigger or by the game's own way.

The tests play the triggers of the lines second by second, with the things that are the person's from each second on.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache
from itertools import count, pairwise

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import ended

from ror_missions.joined import Screen, lines
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name
from ror_missions.names import object_name
from ror_missions.originals import Object
from scenarios.library import Trigger, blank

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
MIDDLE = 1  # The panel of a message, between the top of the screen and its centre.
SET, ADD, SUBTRACT = 1, 2, 3  # Operations on a variable.
EQUAL, AT_LEAST = 0, 4  # Comparisons of a variable.
LATER = 8  # A second after the start of a mission: what joins from then on is news.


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
        ("A Blind Lame Priest has joined you", "A Blind Lame Priest has joined you"),
        ("A Blind Lame Priest has joined you", "A Blind Lame Priest has joined you"),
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
        ("Villagers have joined you", "A Villager has joined you"),
    ],
    "the-first-punic-war-1": [("Cavalry have joined you", "A Cavalryman has joined you")],
    "the-first-punic-war-3": [("Soldiers have joined you", "A soldier has joined you")],
}


@cache
def _triggers(mission: str) -> list[Trigger]:
    scenario, _ = ended(mission, MISSIONS[mission])
    triggers: list[Trigger] = scenario.trigger_manager.triggers
    return triggers


OURS = (
    "joined: ",
    "looks for: ",
    "joining",
    "counts for joined",
    "no more: ",
    "the screen is free again",
    "yours from the start",
    "what joins from now on is news",
)
CAMP = "you come to what belongs to nobody"


def _ours(trigger: Trigger) -> bool:
    return trigger.name.startswith(OURS)


def _says(mission: str) -> list[Trigger]:
    return [each for each in _triggers(mission) if each.name.startswith("joined: ")]


def _groups(mission: str) -> list[list[Trigger]]:
    """Give the lines of each group: those that end each other."""
    every, found, seen = _triggers(mission), list[list[Trigger]](), set[int]()
    for line in _says(mission):
        if line.trigger_id in seen:
            continue
        others = {each.trigger_id for each in line.effects if each.effect_type == EffectId.DEACTIVATE_TRIGGER}
        others |= {line.trigger_id}
        group = [every[number] for number in sorted(others) if every[number].name.startswith("joined: ")]
        seen |= {each.trigger_id for each in group}
        found.append(group)
    return found


@dataclass(frozen=True)
class Has:
    """What the person has: things by their number, and tiles with a building of his. And what is dead."""

    numbers: frozenset[int] = frozenset()
    tiles: frozenset[tuple[int, int]] = frozenset()
    dead: frozenset[int] = frozenset()


def _holds(trigger: Trigger, has: Has, waited: int, variables: dict[int, int]) -> bool:
    """Say whether the conditions hold, as the game was seen to do it.

    A condition that asks who has a dead object spoils the whole trigger, also in another branch of an OR.
    """
    branches: list[list[bool]] = [[]]
    for each in trigger.conditions:
        if each.condition_type == ConditionId.OR:
            branches.append([])
        elif each.condition_type == ConditionId.TIMER:
            branches[-1].append(waited >= each.timer)
        elif each.condition_type == ConditionId.CAPTURE_OBJECT:
            assert each.source_player == 1
            if each.unit_object in has.dead:
                return False
            branches[-1].append(each.unit_object in has.numbers)
        elif each.condition_type == ConditionId.VARIABLE_VALUE:
            value = variables.get(each.variable, 0)
            branches[-1].append(value == each.quantity if each.comparison == EQUAL else value >= each.quantity)
            assert each.comparison in {EQUAL, AT_LEAST}
        else:
            assert (each.condition_type, each.source_player, each.object_type) == (ConditionId.OBJECTS_IN_AREA, 1, 2)
            branches[-1].append(
                any(each.area_x1 <= x <= each.area_x2 and each.area_y1 <= y <= each.area_y2 for x, y in has.tiles)
            )
    return any(all(branch) for branch in branches)


def _timed(mission: str, story: Mapping[int, Has], started: tuple[Trigger, ...] = ()) -> list[tuple[int, str]]:
    """Give the lines that come to the screen in 150 seconds, with their second. `story` says from when he has what.

    `started` are those that a camp's trigger switches on at the start.
    """
    every = _triggers(mission)
    since = {each.trigger_id: 0 for each in every if _ours(each) and (each.enabled or each in started)}
    has, said, variables = Has(), list[tuple[int, str]](), dict[int, int]()
    for second in range(150):
        has = story.get(second, has)
        for trigger in every:
            number = trigger.trigger_id
            if number not in since or not _holds(trigger, has, second - since[number], variables):
                continue
            if trigger.looping:
                since[number] = second
            else:
                del since[number]
            for effect in trigger.effects:
                if effect.effect_type == EffectId.DISPLAY_INSTRUCTIONS:
                    said.append((second, effect.message))
                elif effect.effect_type == EffectId.ACTIVATE_TRIGGER:
                    since[effect.trigger_id] = second
                elif effect.effect_type == EffectId.DEACTIVATE_TRIGGER:
                    _ = since.pop(effect.trigger_id, None)
                else:
                    assert effect.effect_type == EffectId.CHANGE_VARIABLE
                    old, by = variables.get(effect.variable, 0), int(effect.quantity)
                    variables[effect.variable] = {SET: by, ADD: old + by, SUBTRACT: old - by}[effect.operation]
    return said


def _played(mission: str, story: Mapping[int, Has], started: tuple[Trigger, ...] = ()) -> list[str]:
    return [text for _, text in _timed(mission, story, started)]


Thing = tuple[str, int]


def _wanted(mission: str, group: list[Trigger]) -> list[Thing]:
    """Give each thing that the lines of a group ask for: a number, or the first tile of its ground.

    A line that counts asks a variable, and the triggers that count into it name the things. A line for which one of
    several is enough is started by a trigger that looks for them.
    """
    counted = {
        each.variable for line in group for each in line.conditions if each.condition_type == ConditionId.VARIABLE_VALUE
    }
    counters = [
        each
        for each in _triggers(mission)
        if each.name.startswith("counts for joined") and {effect.variable for effect in each.effects} <= counted
    ]
    found = list[Thing]()
    for each in (
        condition for trigger in (*_looking(mission, group), *group, *counters) for condition in trigger.conditions
    ):
        if each.condition_type == ConditionId.CAPTURE_OBJECT:
            found.append(("number", each.unit_object))
        elif each.condition_type == ConditionId.OBJECTS_IN_AREA:
            found.append(("tile", each.area_x1 * 1000 + each.area_y1))
    return list(dict.fromkeys(found))


def _looking(mission: str, group: list[Trigger]) -> list[Trigger]:
    """Give the triggers that look for the things of a group and then start a line of it."""
    mine = {each.trigger_id for each in group}
    return [
        each
        for each in _triggers(mission)
        if each.name.startswith("looks for: ") and {effect.trigger_id for effect in each.effects} <= mine
    ]


def _having(things: list[Thing], dead: list[Thing] | None = None) -> Has:
    return Has(
        frozenset(value for kind, value in things if kind == "number"),
        frozenset(divmod(value, 1000) for kind, value in things if kind == "tile"),
        frozenset(value for kind, value in dead or [] if kind == "number"),
    )


def _switched(mission: str, group: list[Trigger]) -> tuple[Trigger, ...]:
    """Give the triggers of a group that a camp's trigger starts, and nothing for a group that watches by itself."""
    every, mine = _triggers(mission), {each.trigger_id for each in (*group, *_looking(mission, group))}
    for camp in every:
        if camp.name.startswith(CAMP):
            started = [e.trigger_id for e in camp.effects if e.effect_type == EffectId.ACTIVATE_TRIGGER]
            if mine & set(started):
                return tuple(every[number] for number in started if _ours(every[number]))
    return ()


@pytest.mark.parametrize("mission", MISSIONS)
def test_each_group_says_one_line_for_all_that_join_and_one_for_one(mission: str) -> None:
    said = list[tuple[str, str]]()
    for group in _groups(mission):
        started, things = _switched(mission, group), _wanted(mission, group)
        (together,) = _played(mission, {LATER: _having(things)}, started)
        (alone,) = _played(mission, {LATER: _having(things[:1])}, started)
        said.append((together, alone))
    assert said == LINES.get(mission, [])


@pytest.mark.parametrize("mission", LINES)
def test_those_who_join_one_after_another_are_named_together_and_only_once(mission: str) -> None:
    for group in _groups(mission):
        started, things = _switched(mission, group), _wanted(mission, group)
        if len(things) < 2 or started:
            continue
        one_by_one = {LATER: _having(things[:1]), LATER + 1: _having(things)}
        assert len(_played(mission, one_by_one, started)) == 1
        later = {LATER: _having(things[:1]), LATER + 9: _having(things)}
        assert len(_played(mission, later, started)) == 1


@pytest.mark.parametrize("mission", MISSIONS)
def test_nothing_is_said_when_nothing_has_come(mission: str) -> None:
    for group in _groups(mission):
        assert _played(mission, {}, _switched(mission, group)) == []


@pytest.mark.parametrize("mission", MISSIONS)
def test_what_is_built_later_on_the_ground_of_a_camp_says_nothing(mission: str) -> None:
    for group in _groups(mission):
        started, things = _switched(mission, group), _wanted(mission, group)
        if started:
            assert _played(mission, {140: _having(things)}, started) == []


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


@pytest.mark.parametrize("mission", LINES)
def test_a_line_comes_also_when_one_of_its_group_is_dead(mission: str) -> None:
    """Tested in the game on 2026-12-28: with one of two Catapults dead, the other joined and no line came."""
    for group in _groups(mission):
        started, things = _switched(mission, group), _wanted(mission, group)
        for lost in things if len(things) < 8 else things[::7]:
            left = [each for each in things if each != lost]
            if left:
                assert len(_played(mission, {LATER: _having(left, [lost])}, started)) == 1, lost


@pytest.mark.parametrize("mission", LINES)
def test_each_line_waits_until_the_one_before_it_has_gone(mission: str) -> None:
    """Only the last of two on one panel shows. In The Caravan the Temple and the village join in the same seconds."""
    groups = _groups(mission)
    things = [thing for group in groups for thing in _wanted(mission, group)]
    started = tuple(trigger for group in groups for trigger in _switched(mission, group))
    seconds = [second for second, _ in _timed(mission, {LATER: _having(things)}, started)]
    assert len(seconds) == len(groups)
    assert all(later - earlier >= 10 for earlier, later in pairwise(seconds))


@pytest.mark.parametrize("mission", MISSIONS)
def test_no_trigger_asks_about_objects_in_one_branch_of_an_or(mission: str) -> None:
    """A dead one would spoil the other branches."""
    for trigger in _triggers(mission):
        kinds = [each.condition_type for each in trigger.conditions]
        if ConditionId.OR in kinds:
            assert not [each for each in trigger.conditions if each.unit_object not in {-1, None}], trigger.name


@pytest.mark.parametrize("mission", MISSIONS)
def test_each_branch_of_an_or_is_one_condition(mission: str) -> None:
    """A long list of pairs joined by "or" never came true in the game (tries.md)."""
    for trigger in _triggers(mission):
        kinds = [each.condition_type for each in trigger.conditions]
        if _ours(trigger) and ConditionId.OR in kinds:
            assert kinds[1::2] == [ConditionId.OR] * len(kinds[1::2]), trigger.name
            assert ConditionId.OR not in kinds[::2], trigger.name


def _group_of(mission: str, text: str) -> tuple[list[Thing], tuple[Trigger, ...]]:
    """Give the things of the group of a mission that says the text, and what a camp switches on for it."""
    group = next(each for each in _groups(mission) if any(line.effects[0].message.startswith(text) for line in each))
    return _wanted(mission, group), _switched(mission, group)


@pytest.mark.parametrize(("mission", "text"), [("imperium-romanum-2", "Villagers")])
def test_what_is_yours_from_the_start_is_not_news(mission: str, text: str) -> None:
    """Villagers near a tower of yours are yours at once, and their line stood there before any move."""
    things, started = _group_of(mission, text)
    for second in range(5):
        assert _played(mission, {second: _having(things)}, started) == []


def test_those_who_join_after_one_who_was_yours_at_the_start_are_still_named() -> None:
    mission = "imperium-romanum-2"  # Villagers near a tower of yours.
    things, started = _group_of(mission, "Villagers")
    for rest, said in ((things, "Villagers have joined you"), (things[:2], "A Villager has joined you")):
        assert _played(mission, {2: _having(things[:1]), 30: _having(rest)}, started) == [said]


def test_men_whom_a_change_makes_wait_do_not_see_themselves() -> None:
    """Holy Man of Babylon: its Composite Bowmen are the person's in the file only, and are news when found."""
    names = [each.name for each in _triggers("voices-of-babylon-3")]
    assert not [name for name in names if name.startswith("yours from the start")]


def test_a_pair_of_two_kinds_near_the_start_is_refused() -> None:
    """Its late line could name the one who was the person's from the start, when the other one comes."""
    mission = next(each for each in all_missions(KEPT) if short_name(each) == "yamato-1")
    kinds = {object_name(thing.kind): thing.kind for thing in load(mission).neutral}
    ship, other = kinds.pop("Light Transport"), next(iter(kinds.values()))
    pair = (Object(1, ship, 10, 10), Object(2, other, 11, 10))
    screen = Screen(blank(), 1, count().__next__)
    with pytest.raises(ValueError, match="pair of two kinds"):
        _ = screen.say(lines(pair, "yamato-1"), {1: 1, 2: 2}, handed=False, seen=frozenset({1}))
