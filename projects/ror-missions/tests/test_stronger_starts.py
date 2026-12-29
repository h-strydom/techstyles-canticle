"""The enemies whom the owner named as too poor at the start (#4287): all of the list of Ionia's like, but Greece 1.

One rule for all. He starts with half the villagers that he wants on Moderate, at least 8, and never more than he wants
on Easy. He has a Storage Pit and a Granary where he may, 3 Farms where he can have Farms, Houses for his people, and at
least 20 food and 25 wood for each villager that he wants on Moderate.
"""

import math

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from mission_reading import ended

from ror_missions.camps import BUILDINGS
from ror_missions.comfort import switched_on
from ror_missions.conversion import new_object
from ror_missions.economy import settle
from ror_missions.grid import on_grid
from ror_missions.kept import KEPT, all_missions, load
from ror_missions.layout import short_name, wanted
from ror_missions.names import object_name
from ror_missions.originals import Object, Player
from ror_missions.reach import footprint
from ror_missions.settings import all_settings, numbers

MISSIONS = {short_name(mission): mission for mission in all_missions(KEPT)}
NAMED = {
    "ascent-of-egypt-6": (2,),
    "ascent-of-egypt-7": (3,),
    "ascent-of-egypt-8": (2,),
    "glory-of-greece-8": (2, 3, 4),
    "voices-of-babylon-1": (3,),
    "voices-of-babylon-7": (2, 3),
    "reign-of-the-hittites-1": (2,),
    "reign-of-the-hittites-2": (3, 4),
    "yamato-4": (3, 4),
    "yamato-6": (2,),
}
THEIRS = [(mission, number) for mission, numbers_of in NAMED.items() for number in numbers_of]
FARMS_ALONE = ("ascent-of-egypt-6", 2)  # His farmers bring more food than he spends, so he gets none.
WATER = {1, 2, 4, 22}  # And the beach and the shallows, where nothing is built.


def _built(mission: str):
    return wanted(load(MISSIONS[mission]), mission, switched_on())


def _wants(mission: str, number: int, level: str) -> dict[str, int]:
    player = _built(mission).players[number - 1]
    return numbers(level, settle(player, all_settings()[mission][str(number)]))


def _names(player: Player) -> list[str]:
    return [object_name(thing.kind) for thing in player.objects]


def _added(mission: str, number: int) -> list[Object]:
    before = {thing.id for thing in load(MISSIONS[mission]).players[number - 1].objects}
    return [thing for thing in _built(mission).players[number - 1].objects if thing.id not in before]


@pytest.mark.parametrize(("mission", "number"), THEIRS)
def test_he_starts_with_villagers_who_have_work(mission: str, number: int) -> None:
    player = _built(mission).players[number - 1]
    names = _names(player)
    moderate = _wants(mission, number, "moderate")
    start = min(
        max(8, moderate["gl-villagers-wanted"] // 2), _wants(mission, number, "standard")["gl-villagers-wanted"]
    )
    assert names.count("Villager") == start
    for site in ("Storage Pit", "Granary"):
        assert site in names or site in player.switched_off
    if player.age != "Stone Age" and "Market" not in player.switched_off:
        assert names.count("Farm") >= min(3, moderate["gl-farms-wanted"])


@pytest.mark.parametrize(("mission", "number"), THEIRS)
def test_he_has_room_for_those_who_start(mission: str, number: int) -> None:
    names = _names(_built(mission).players[number - 1])
    scenery = BUILDINGS | {"Flag", "Flare"}
    people = [name for name in names if name not in scenery and not name.endswith(("Wall", "Tower"))]
    assert len(people) <= 4 * (names.count("House") + names.count("Town Center"))


@pytest.mark.parametrize(("mission", "number"), THEIRS)
def test_he_has_stock_for_the_villagers_that_he_wants(mission: str, number: int) -> None:
    player = _built(mission).players[number - 1]
    town = all_settings()[mission][str(number)].get("town", {})
    wants = _wants(mission, number, "moderate")["gl-villagers-wanted"]
    assert player.wood + town.get("wood", 0) >= 25 * wants
    if (mission, number) == FARMS_ALONE:
        assert "food" not in town
    else:
        assert player.food + town.get("food", 0) >= 20 * wants


def _tiles(thing: Object) -> set[tuple[int, int]]:
    """Give the tiles that a thing takes. A soldier or a villager takes the one that he stands on."""
    try:
        kind = new_object(thing.kind)
    except KeyError:
        return set()
    size = footprint(kind) or ((1.5, 1.5) if object_name(thing.kind) == "Farm" else None)
    if size is None:
        return {(int(thing.x), int(thing.y))}
    x, y = on_grid(kind, thing.x, thing.y)
    return {
        (i, j)
        for i in range(math.floor(x - size[0]), math.ceil(x + size[0]))
        for j in range(math.floor(y - size[1]), math.ceil(y + size[1]))
    }


@pytest.mark.parametrize("mission", NAMED)
def test_what_is_added_stands_on_free_ground_at_its_height(mission: str) -> None:
    built = _built(mission)
    added = [thing for number in NAMED[mission] for thing in _added(mission, number)]
    others = [*built.neutral, *(thing for player in built.players for thing in player.objects)]
    solid = [t for t in others if t not in added and footprint(_kind(t)) is not None]
    men = [t for t in others if t not in added and object_name(t.kind) not in BUILDINGS | {None} and _walks(t)]
    taken = {tile for thing in (*solid, *men) for tile in _tiles(thing)}
    for thing in added:
        tiles = _tiles(thing)
        assert not tiles & taken, (object_name(thing.kind), thing.x, thing.y)
        assert not {built.terrain[y * built.width + x] for x, y in tiles} & WATER
        assert thing.z == built.heights[int(thing.y) * built.width + int(thing.x)]
        taken |= tiles


def _kind(thing: Object) -> int:
    try:
        return new_object(thing.kind)
    except KeyError:
        return -1


def _walks(thing: Object) -> bool:
    name = object_name(thing.kind)
    return name in {"Villager", "Clubman", "Axeman", "Short Swordsman", "Bowman", "Scout"}


@pytest.mark.parametrize(("mission", "number"), THEIRS)
def test_nothing_of_the_original_is_moved(mission: str, number: int) -> None:
    before = load(MISSIONS[mission]).players[number - 1].objects
    after = {thing.id: thing for thing in _built(mission).players[number - 1].objects}
    for thing in before:
        if thing.id in after:  # What waits to be found is nobody's from the start.
            assert (after[thing.id].x, after[thing.id].y) == (thing.x, thing.y)


CLEAR = 6  # Tiles. So far from what a way to win or lose names, nothing of ours stands.


@pytest.mark.parametrize("mission", NAMED)
def test_what_is_added_keeps_away_from_what_wins_or_loses(mission: str) -> None:
    """The Stone Thrower that you have to fetch in Religion, your Wonder in Egypt, the Temple on the mountain."""
    original = load(MISSIONS[mission])
    things = {thing.id: thing for player in original.players for thing in player.objects}
    conditions = [condition for player in original.players for condition in player.conditions]
    named = {number for condition in conditions for number in (condition.target, condition.moved) if number in things}
    for thing in (each for number in NAMED[mission] for each in _added(mission, number)):
        for number in named:
            assert math.dist((thing.x, thing.y), (things[number].x, things[number].y)) >= CLEAR, (thing.x, thing.y)
        for left, bottom, right, top in (each.area for each in conditions if any(each.area)):
            assert not (left - CLEAR <= thing.x <= right + CLEAR and bottom - CLEAR <= thing.y <= top + CLEAR)


# What difficulty_level asks: 4 is Easiest, 3 is Easy, 2 is Moderate, and Hard is none of them.
EASY, NOT_EASY = (4, 3), (2, 1, 0)


def _removed(mission: str, number: int, difficulty: int) -> int:
    """Count what triggers take from him at the start on a difficulty."""
    scenario, _ = ended(mission, load(MISSIONS[mission]))
    found = 0
    for trigger in scenario.trigger_manager.triggers:
        asked = [c for c in trigger.conditions if c.condition_type == ConditionId.DIFFICULTY_LEVEL]
        if asked and all((difficulty == c.quantity) != (c.inverted == 1) for c in asked):
            for effect in trigger.effects:
                if effect.effect_type == EffectId.REMOVE_OBJECT and effect.source_player == number:
                    found += len(effect.selected_object_ids)
    return found


@pytest.mark.parametrize(("mission", "number"), THEIRS)
def test_on_easy_nobody_starts_with_all_the_villagers_that_he_wants(mission: str, number: int) -> None:
    easy = _wants(mission, number, "standard")["gl-villagers-wanted"]
    start = _names(_built(mission).players[number - 1]).count("Villager")
    for difficulty in EASY:
        left = start - _removed(mission, number, difficulty)
        assert left == (easy * 2 // 3 if start >= easy else start)
    assert not any(_removed(mission, number, difficulty) for difficulty in NOT_EASY)
