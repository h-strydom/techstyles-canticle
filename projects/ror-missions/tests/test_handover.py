"""Buildings of nobody that the person is meant to get: a trigger hands them over, with their people.

The owner, 2026-12-27, on Crete: "it has the wrong architecture - it's egyptian, should be greek, the buildings are
also in the wrong age". A building that changes hands keeps the look of nobody for ever. One that is removed and made
anew for the person looks like his (measured in the game, the same day).
"""

from collections import defaultdict
from functools import cache

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none

from ror_missions.camps import BUILDINGS, CAPTURED, NATURE, WALLS, gaia
from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.goals import you
from ror_missions.held import FLAG
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import laid_out, short_name, wanted
from ror_missions.names import object_name
from ror_missions.originals import Object
from ror_missions.reach import footprint
from scenarios.library import Scenario, Trigger, blank

MISSIONS = {short_name(mission): load(mission) for mission in all_missions(KEPT)}
CRETE = "glory-of-greece-3"
# The missions with a camp of nobody that has a building, and how many such camps each has.
CAMPS = {
    **{CRETE: 1, "reign-of-the-hittites-2": 4, "glory-of-greece-5": 1},
    **{"voices-of-babylon-2": 1, "voices-of-babylon-5": 1, "voices-of-babylon-6": 5},
    **{"yamato-1": 1, "yamato-3": 4, "yamato-6": 1, "the-rise-of-rome-4": 3, "ave-caesar-1": 1},
    **{"imperium-romanum-2": 8, "imperium-romanum-3": 2},
}
WAITING = {"voices-of-babylon-3": 2}  # Your groups without a building that we make wait (test_babylon.py).
# The camps without a building that have a trigger because flags stand for their people (held.py).
FLAGGED = {
    **{CRETE: 4, "glory-of-greece-7": 1, "voices-of-babylon-3": 2, "voices-of-babylon-5": 3, "voices-of-babylon-7": 1},
    **{"voices-of-babylon-8": 1, "yamato-5": 1, "reign-of-the-hittites-2": 1, "the-rise-of-rome-5": 3},
    **{"ave-caesar-1": 1, "imperium-romanum-2": 1, "enemies-of-rome-1": 2},
    **{"the-first-punic-war-1": 1, "the-first-punic-war-3": 1},
}
NEAR = 4
BEACH = 2  # A terrain.
DOCK = 45
DOCKS = {CRETE, "ave-caesar-1", "imperium-romanum-2"}  # The camps with a Dock of nobody.
# Grass, shrubs and other plants of the ground. Nothing of them moves or is in the way.
GROWTH = frozenset({301, 396, 1351, 1359, 1362})


def _made(mission: str) -> tuple[Scenario, dict[int, int], list[Trigger]]:
    original = MISSIONS[mission]
    scenario, ids = laid_out(original, mission)
    _ = end(scenario, original, ids, mission, Comfort())
    found = [
        trigger
        for trigger in scenario.trigger_manager.triggers
        if trigger.name.startswith("you come to what belongs to nobody")
    ]
    return scenario, ids, found


_camp = cache(_made)


def _handed(mission: str) -> tuple[Scenario, dict[int, int], list[Trigger]]:
    """Share the missions that several tests read. All of them together would take more than 1 GB."""
    return _camp(mission) if mission in CAMPS else _made(mission)


def _areas(trigger: Trigger) -> list[set[tuple[int, int]]]:
    """Give the tiles of each area that a trigger looks at, once, though it asks each for three kinds of people."""
    areas = dict.fromkeys(
        (each.area_x1, each.area_y1, each.area_x2, each.area_y2)
        for each in trigger.conditions
        if each.condition_type == ConditionId.OBJECTS_IN_AREA
    )
    return [{(x, y) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)} for x1, y1, x2, y2 in areas]


def _started(scenario: Scenario, camp: Trigger) -> list[Trigger]:
    """Give the triggers that the trigger of a camp switches on, in their order."""
    every: list[Trigger] = scenario.trigger_manager.triggers
    started = [every[each.trigger_id] for each in camp.effects if each.effect_type == EffectId.ACTIVATE_TRIGGER]
    return [each for each in started if each.name.endswith("is made anew")]


def _named(scenario: Scenario, camps: list[Trigger], kind: EffectId) -> list[int]:
    """Give the numbers of the objects that the effects of a kind name, of each camp and what it switches on."""
    return [
        number
        for camp in camps
        for trigger in (camp, *_started(scenario, camp))
        for effect in trigger.effects
        if effect.effect_type == kind
        for number in effect.selected_object_ids
    ]


def _taken_away(scenario: Scenario, camps: list[Trigger]) -> list[int]:
    """Give the numbers of the buildings that a camp takes away. The flags of who waits are not among them (held.py)."""
    flags = {each.reference_id for each in scenario.unit_manager.units[0] if each.unit_const == FLAG}
    return [number for number in _named(scenario, camps, EffectId.REMOVE_OBJECT) if number not in flags]


def _given(scenario: Scenario, camps: list[Trigger]) -> set[int]:
    return {
        *_named(scenario, camps, EffectId.CHANGE_OWNERSHIP),
        *_named(scenario, camps, EffectId.REMOVE_OBJECT),
    }


def _made_anew(thing: Object) -> bool:
    """A Farm looks the same for everybody, and walls change hands."""
    return object_name(thing.kind) in BUILDINGS - WALLS - {"Farm"}


@pytest.mark.parametrize("mission", MISSIONS)
def test_only_the_missions_with_a_camp_of_nobody_hand_one_over(mission: str) -> None:
    _, _, triggers = _handed(mission)
    assert len(triggers) == CAMPS.get(mission, WAITING.get(mission, 0)) + FLAGGED.get(mission, 0)


@pytest.mark.parametrize("mission", CAMPS)
def test_the_person_gets_every_building_of_nobody_and_nothing_else_of_nature(mission: str) -> None:
    scenario, ids, triggers = _handed(mission)
    neutral = MISSIONS[mission].neutral
    given = _given(scenario, triggers)
    assert {ids[thing.id] for thing in neutral if object_name(thing.kind) in BUILDINGS} <= given
    assert given <= {ids[thing.id] for thing in gaia(neutral)[0]}
    owned = _named(scenario, triggers, EffectId.CHANGE_OWNERSHIP)
    removed = _named(scenario, triggers, EffectId.REMOVE_OBJECT)
    assert len(owned) + len(removed) == len(given)  # Nothing twice, and nothing in both ways.
    names = {object_name(thing.kind) for thing in neutral if ids.get(thing.id) in given}
    assert not names & (NATURE | CAPTURED)


@pytest.mark.parametrize("mission", CAMPS)
def test_a_camp_comes_from_4_tiles_beside_each_of_its_things_and_from_no_farther(mission: str) -> None:
    """One rectangle round the camp of Crete gave it from 17 tiles away, before the person had found it."""
    scenario, ids, triggers = _handed(mission)
    original = MISSIONS[mission]
    places = {ids[thing.id]: (int(thing.x), int(thing.y)) for thing in original.neutral if thing.id in ids}
    for trigger in triggers:
        camp = [places[number] for number in _given(scenario, [trigger])]
        seen = {tile for area in _areas(trigger) for tile in area}
        farthest = max(min(max(abs(x - a), abs(y - b)) for a, b in camp) for x, y in seen)
        assert farthest == NEAR
        on_map = range(original.width)
        near = {
            (a + x, b + y)
            for a, b in camp
            for x in range(-NEAR, NEAR + 1)
            for y in range(-NEAR, NEAR + 1)
            if a + x in on_map and b + y in on_map
        }
        assert seen == near
        assert len(_areas(trigger)) <= 16


def test_the_town_of_crete_comes_whole() -> None:
    """Its villagers, soldiers, Priests and walls come with it."""
    scenario, ids, triggers = _handed(CRETE)
    town = [thing for thing in gaia(MISSIONS[CRETE].neutral)[0] if thing.x < 40 and thing.y > 94]
    triggers = [camp for camp in triggers if _given(scenario, [camp]) & {ids[thing.id] for thing in town}]
    assert {ids[thing.id] for thing in town} == _given(scenario, triggers)
    removed = set(_taken_away(scenario, triggers))
    assert {ids[thing.id] for thing in town if _made_anew(thing)} == removed
    assert {"Town Center", "Villager", "Priest", "Fortified Wall"} <= {object_name(thing.kind) for thing in town}


@pytest.mark.parametrize("mission", CAMPS)
def test_it_waits_for_the_person_to_come_near(mission: str) -> None:
    """It goes only from nobody to the person, and no thing of his stands near enough at the start."""
    _, _, triggers = _handed(mission)
    mine = MISSIONS[mission].players[0].objects
    for trigger in triggers:
        kinds = [each.condition_type for each in trigger.conditions]
        assert kinds[::2] == [ConditionId.OBJECTS_IN_AREA] * len(kinds[::2])
        assert kinds[1::2] == [ConditionId.OR] * len(kinds[1::2])
        assert {(each.source_player, each.quantity) for each in trigger.conditions[::2]} == {(1, 1)}
        assert not {(int(thing.x), int(thing.y)) for thing in mine} & set().union(*_areas(trigger))
        for effect in trigger.effects:
            if effect.effect_type == EffectId.CHANGE_OWNERSHIP:
                assert (effect.source_player, effect.target_player) == (0, 1)
            else:  # The flags of who waits go (held.py).
                assert effect.effect_type in {EffectId.ACTIVATE_TRIGGER, EffectId.REMOVE_OBJECT}


def _creations(scenario: Scenario, camp: Trigger) -> list[tuple[int, int, int]]:
    return [
        (effect.object_list_unit_id, effect.location_x, effect.location_y)
        for trigger in (camp, *_started(scenario, camp))
        for effect in trigger.effects
        if effect.effect_type == EffectId.CREATE_OBJECT
    ]


@pytest.mark.parametrize("mission", CAMPS)
def test_each_building_is_made_anew_for_you_where_it_stood(mission: str) -> None:
    scenario, ids, triggers = _handed(mission)
    stood = {each.reference_id: each for each in scenario.unit_manager.units[0]}
    neutral = MISSIONS[mission].neutral
    assert set(_taken_away(scenario, triggers)) == {
        ids[thing.id] for thing in neutral if thing.id in ids and _made_anew(thing)
    }
    for trigger in triggers:
        buildings = [stood[number] for number in _taken_away(scenario, [trigger])]
        kinds = {each.unit_const for each in buildings}
        made = [each for each in _creations(scenario, trigger) if each[0] in kinds]
        assert sorted(made) == sorted((each.unit_const, int(each.x), int(each.y)) for each in buildings)
        centers = [place for place, (kind, _, _) in enumerate(made) if kind == 109]
        assert centers == list(range(len(centers)))  # The room for the people first.


@pytest.mark.parametrize("mission", CAMPS)
def test_each_building_has_a_trigger_of_its_own_that_frees_its_ground_first(mission: str) -> None:
    scenario, _, triggers = _handed(mission)
    stood = {each.reference_id: each for each in scenario.unit_manager.units[0]}
    for camp in triggers:
        for trigger in _started(scenario, camp):
            assert not trigger.enabled
            assert not trigger.looping
            removes, creates = trigger.effects
            assert (removes.effect_type, removes.source_player) == (EffectId.REMOVE_OBJECT, 0)
            assert (creates.effect_type, creates.source_player) == (EffectId.CREATE_OBJECT, 1)
            (number,) = removes.selected_object_ids
            building = stood[number]
            assert (creates.object_list_unit_id, creates.location_x, creates.location_y) == (
                building.unit_const,
                int(building.x),
                int(building.y),
            )
            assert {each.unit_object for each in trigger.conditions} == {number}


DESTROYED = None


def _runs(trigger: Trigger, owner: int | None) -> bool:
    """Say whether a trigger's conditions hold when its building has this owner, or is destroyed."""
    held = list[bool]()
    for each in trigger.conditions:
        assert each.inverted == 1
        if each.condition_type == ConditionId.DESTROY_OBJECT:
            held.append(owner is not DESTROYED)
        else:
            assert each.condition_type == ConditionId.CAPTURE_OBJECT
            held.append(owner != each.source_player)
    return all(held)


@pytest.mark.parametrize("mission", CAMPS)
def test_a_building_comes_anew_only_while_it_stands_and_no_opponent_has_it(mission: str) -> None:
    """A Stone Thrower shoots farther than 4 tiles. What it destroyed must not come back, nor what an enemy took.

    One that is the person's already comes anew too: a building that changed hands keeps the look of nobody for ever.
    """
    scenario, _, triggers = _handed(mission)
    others = [player.number for player in MISSIONS[mission].players[1:]]
    buildings = [trigger for camp in triggers for trigger in _started(scenario, camp)]
    assert buildings
    for trigger in buildings:
        assert not _runs(trigger, DESTROYED)
        assert not [number for number in others if _runs(trigger, number)]
        assert _runs(trigger, 0)
        assert _runs(trigger, 1)


@pytest.mark.parametrize("mission", CAMPS)
def test_nothing_of_the_file_stands_where_a_building_is_made_anew(mission: str) -> None:
    """A new building comes also where a soldier stands, and he cannot get out of it any more."""
    scenario, _, triggers = _handed(mission)
    units = [each for owned in scenario.unit_manager.units for each in owned]
    stood = {each.reference_id: each for each in units}
    for number in _taken_away(scenario, triggers):
        building = stood[number]
        half = footprint(building.unit_const)
        assert half
        for other in units:
            if other.reference_id != number and other.unit_const not in GROWTH:
                its = footprint(other.unit_const) or (0, 0)
                apart = (abs(other.x - building.x), abs(other.y - building.y))
                assert apart[0] >= half[0] + its[0] or apart[1] >= half[1] + its[1], (number, other.unit_const)


def test_a_dock_that_is_made_anew_has_a_beach_under_it() -> None:
    """The owner's Dock of Crete came back. On water alone the Dock was removed and none came (measured, 2026-12-27)."""
    found = set[str]()
    for mission in CAMPS:
        scenario, _, triggers = _handed(mission)
        for trigger in triggers:
            for kind, x, y in _creations(scenario, trigger):
                if kind != DOCK:
                    continue
                tiles = [scenario.map_manager.get_tile(x + a, y + b).terrain_id for a in (-1, 0, 1) for b in (-1, 0, 1)]
                assert BEACH in tiles, (mission, x, y)
                found.add(mission)
    assert found == DOCKS


def test_the_triggers_are_counted_the_same_without_a_map() -> None:
    """The check of a written mission counts them on an empty scenario (layout.triggers_of)."""
    original = MISSIONS[CRETE]
    scenario, _, _ = _handed(CRETE)
    empty = blank()
    ids = {
        thing.id: thing.id for owned in (original.neutral, *(p.objects for p in original.players)) for thing in owned
    }
    _ = end(empty, original, ids, CRETE, Comfort())
    buildings = [each.name for each in scenario.trigger_manager.triggers if each.name.endswith("is made anew")]
    assert buildings
    assert [each.name for each in empty.trigger_manager.triggers if each.name.endswith("is made anew")] == buildings


def test_the_town_center_of_crete_is_one_that_the_pelasgians_wait_for() -> None:
    scenario, _, triggers = _handed(CRETE)
    given = _given(scenario, triggers)
    (center,) = (
        each for each in scenario.unit_manager.units[0] if each.reference_id in given and each.unit_const == 109
    )
    waited = {
        condition.object_list
        for trigger in scenario.trigger_manager.triggers
        if any(effect.ai_script_goal == 12 for effect in trigger.effects)
        for condition in trigger.conditions
    }
    assert center.unit_const in waited


# A civilian, a soldier, or a Priest, who may be neither to a condition. (object_type, object_group)
PEOPLE = {(3, -1), (4, -1), (-1, 18)}


@pytest.mark.parametrize("mission", [*CAMPS, *WAITING])
def test_only_your_people_hand_a_camp_over(mission: str) -> None:
    """In Vengeance two flags of yours did: you got your archers among the Looters at 0:00, and they died."""
    _, _, triggers = _handed(mission)
    for trigger in triggers:
        areas = defaultdict[tuple[int, int, int, int], set[tuple[int, int]]](set)
        for each in trigger.conditions:
            if each.condition_type == ConditionId.OBJECTS_IN_AREA:
                areas[each.area_x1, each.area_y1, each.area_x2, each.area_y2].add((each.object_type, each.object_group))
        assert areas
        assert all(kinds == PEOPLE for kinds in areas.values()), trigger.name


@pytest.mark.parametrize("mission", [*CAMPS, *WAITING])
def test_nobody_of_yours_stands_where_it_would_hand_a_camp_over_at_once(mission: str) -> None:
    _, _, triggers = _handed(mission)
    not_people = BUILDINGS | WALLS | {"Flag"}
    mine = you(wanted(MISSIONS[mission], mission, Comfort())).objects
    yours = {(int(each.x), int(each.y)) for each in mine if object_name(each.kind) not in not_people}
    assert not [trigger.name for trigger in triggers if any(area & yours for area in _areas(trigger))]


# Camps without a building that a computer player stands near (x, y of one of them, and how many stand there).
ALONE = [("reign-of-the-hittites-2", (113, 28), 4), ("voices-of-babylon-6", (20, 66), 2), ("yamato-3", (77, 91), 1)]


@pytest.mark.parametrize(("mission", "near", "members"), ALONE)
def test_a_camp_that_a_computer_player_stands_near_comes_by_a_trigger(
    mission: str, near: tuple[int, int], members: int
) -> None:
    """What belongs to nobody is for the player and not for a computer player (the owner, on Raid on Babylon)."""
    scenario, ids, triggers = _handed(mission)
    there = {
        ids[thing.id]
        for thing in gaia(MISSIONS[mission].neutral)[0]
        if thing.id in ids and abs(thing.x - near[0]) < 4 and abs(thing.y - near[1]) < 4
    }
    assert len(there) >= members
    assert there <= _given(scenario, triggers)


def test_the_light_transport_beside_the_izumo_comes_by_a_trigger() -> None:
    """A guard of the Izumo stands 6.6 tiles from it, as near as the one from the Heavy Transport that has a trigger."""
    scenario, ids, camps = _handed("yamato-3")
    (ship,) = (each for each in MISSIONS["yamato-3"].neutral if object_name(each.kind) == "Light Transport")
    assert ids[ship.id] in _given(scenario, camps)
