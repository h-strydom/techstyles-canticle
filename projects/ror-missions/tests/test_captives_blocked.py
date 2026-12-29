"""A computer player can build on the tile of a flag (F-0006: flags block no building). The one who waits there must
still come, once. The tests play the triggers of those who wait, second by second, with a building over a flag.

That nobody is created on a tile with a building is assumed, and not seen. So is whether an area sees a building that
only covers the tile, and the tests play both.
"""

from collections.abc import Iterator

import pytest
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from test_captives import DANGER, MISSIONS, made_triggers

from ror_missions.camps import BUILDINGS, WALLS
from ror_missions.comfort import Comfort
from ror_missions.conversion import left_out, new_object
from ror_missions.goals import you
from ror_missions.held import held
from ror_missions.layout import wanted
from ror_missions.names import object_name
from ror_missions.reach import Ground, pieces
from ror_missions.standing import tiles
from scenarios.library import Trigger

ROCK = 396
type Tile = tuple[int, int]


def _chains(triggers: list[Trigger]) -> list[Trigger]:
    """Give the triggers that the camps switch on for those who wait, and all that these switch on."""
    found = {
        effect.trigger_id
        for camp in triggers
        if camp.name.startswith("you come to")
        for effect in camp.effects
        if effect.effect_type == EffectId.ACTIVATE_TRIGGER and " stands up" in triggers[effect.trigger_id].name
    }
    todo = list(found)
    while todo:
        for effect in triggers[todo.pop()].effects:
            if effect.effect_type == EffectId.ACTIVATE_TRIGGER and effect.trigger_id not in found:
                found.add(effect.trigger_id)
                todo.append(effect.trigger_id)
    return [triggers[number] for number in found]


def _first(triggers: list[Trigger]) -> set[int]:
    return {
        effect.trigger_id
        for camp in triggers
        if camp.name.startswith("you come to")
        for effect in camp.effects
        if effect.effect_type == EffectId.ACTIVATE_TRIGGER and " stands up" in triggers[effect.trigger_id].name
    }


def _holds(trigger: Trigger, waited: int, person: int, mine: set[Tile], covered: set[Tile]) -> bool:
    """`covered` are the tiles where an area sees a building of another."""
    holds = True
    for each in trigger.conditions:
        if each.condition_type == ConditionId.TIMER:
            holds &= waited >= each.timer
            continue
        assert each.condition_type == ConditionId.OBJECTS_IN_AREA
        tile = (each.area_x1, each.area_y1)
        there = (each.source_player == person and tile in mine) or (
            each.source_player not in {person, 0} and tile in covered
        )
        holds &= there != (each.inverted == 1)
    return holds


def _played(
    triggers: list[Trigger], person: int, building: set[Tile], seen: bool, *, walks: bool = False
) -> Iterator[tuple[int, Tile]]:
    """Give each who is made: what he is and where. `seen` says whether an area sees a building that covers it."""
    chains = {trigger.trigger_id: trigger for trigger in _chains(triggers)}
    since = dict.fromkeys(_first(triggers), 0)
    mine, covered = set[Tile](), building if seen else set[Tile]()
    for second in range(30):  # The last spare tile is tried after 9 seconds.
        for number in sorted(chains):
            if number not in since or not _holds(chains[number], second - since[number], person, mine, covered):
                continue
            del since[number]
            for effect in chains[number].effects:
                if effect.effect_type == EffectId.ACTIVATE_TRIGGER:
                    since[effect.trigger_id] = second
                elif effect.effect_type == EffectId.DEACTIVATE_TRIGGER:
                    _ = since.pop(effect.trigger_id, None)
                else:
                    assert (effect.effect_type, effect.source_player) == (EffectId.CREATE_OBJECT, person)
                    place = (effect.location_x, effect.location_y)
                    if place not in building:
                        mine.add(place)
                        yield effect.object_list_unit_id, place
        if walks:  # A new man is seen in the pass that makes him, and is gone a second later.
            mine.clear()


@pytest.mark.parametrize("taken", [False, True])
@pytest.mark.parametrize("mission", DANGER)
def test_each_comes_once_who_walks_off_at_once(mission: str, taken: bool) -> None:
    """Soldiers ride at an enemy the moment they are there."""
    person, triggers = you(MISSIONS[mission]).number, made_triggers(mission)
    for thing in held(MISSIONS[mission], mission):
        building = {(int(thing.x), int(thing.y))} if taken else set[Tile]()
        came = list(_played(triggers, person, building, seen=False, walks=True))
        assert sorted(kind for kind, _ in came) == _wanted(mission), (thing.x, thing.y)


def _wanted(mission: str) -> list[int]:
    return sorted(new_object(thing.kind) for thing in held(MISSIONS[mission], mission))


@pytest.mark.parametrize("mission", DANGER)
def test_each_comes_once_on_his_own_tile(mission: str) -> None:
    person = you(MISSIONS[mission]).number
    came = list(_played(made_triggers(mission), person, set(), seen=True))
    assert sorted(kind for kind, _ in came) == _wanted(mission)
    assert len({place for _, place in came}) == len(came)
    homes = {(int(thing.x), int(thing.y)) for thing in held(MISSIONS[mission], mission)}
    assert sum(place not in homes for _, place in came) <= _on_rocks(mission)


@pytest.mark.parametrize("seen", [True, False])
@pytest.mark.parametrize("mission", DANGER)
def test_each_comes_once_also_with_a_building_on_his_flag(mission: str, seen: bool) -> None:
    person, triggers = you(MISSIONS[mission]).number, made_triggers(mission)
    for thing in held(MISSIONS[mission], mission):
        x, y = int(thing.x), int(thing.y)
        for left, up in ((0, 0), (-1, 0), (0, -1), (-1, -1)):  # A House is 2 by 2 (seen on a flag in version 775).
            building = {(x + left + a, y + up + b) for a in (0, 1) for b in (0, 1)}
            came = list(_played(triggers, person, building, seen))
            assert sorted(kind for kind, _ in came) == _wanted(mission), (x, y, building)


def _rocks(mission: str) -> set[Tile]:
    original = MISSIONS[mission]
    things = [*original.neutral, *original.ownerless, *(t for player in original.players for t in player.objects)]
    return {
        (int(thing.x), int(thing.y)) for thing in things if not left_out(thing.kind) and new_object(thing.kind) == ROCK
    }


def _on_rocks(mission: str) -> int:
    return sum((int(t.x), int(t.y)) in _rocks(mission) for t in held(MISSIONS[mission], mission))


@pytest.mark.parametrize("mission", DANGER)
def test_nobody_is_made_on_a_tile_with_rocks(mission: str) -> None:
    """Whether the game makes somebody there is not known."""
    made = {
        (effect.location_x, effect.location_y)
        for trigger in _chains(made_triggers(mission))
        for effect in trigger.effects
        if effect.effect_type == EffectId.CREATE_OBJECT
    }
    assert not made & _rocks(mission)


def test_some_who_wait_stand_on_rocks() -> None:
    assert sum(_on_rocks(mission) for mission in DANGER) >= 2


@pytest.mark.parametrize("mission", DANGER)
def test_each_comes_once_also_with_two_spare_tiles_taken_as_well(mission: str) -> None:
    original, person, triggers = MISSIONS[mission], you(MISSIONS[mission]).number, made_triggers(mission)
    waiting = held(original, mission)
    spots = tiles(wanted(original, mission, Comfort()), waiting)
    lacking = [thing.id for thing in waiting if len(spots[thing.id]) < 4]
    for thing in waiting:
        if thing.id not in lacking:
            came = list(_played(triggers, person, set(spots[thing.id][:3]), seen=False))
            assert sorted(kind for kind, _ in came) == _wanted(mission), spots[thing.id]
    assert len(lacking) <= 3  # A pocket behind walls (Babylon 6) or a close rank has no room for so many.


@pytest.mark.parametrize("mission", DANGER)
def test_a_spare_tile_is_near_on_the_same_side_and_nobody_elses(mission: str) -> None:
    original = wanted(MISSIONS[mission], mission, Comfort())
    spots = tiles(original, held(MISSIONS[mission], mission))
    every = [tile for each in spots.values() for tile in each]
    assert len(every) == len(set(every)) or len(spots) > len({each[0] for each in spots.values()})
    things = [*original.neutral, *original.ownerless, *(t for player in original.players for t in player.objects)]
    walls = BUILDINGS | WALLS  # A wall is no side of a cliff or a water: a spare tile may lie behind one.
    ground = [(t.kind, t.x, t.y) for t in things if not left_out(t.kind) and object_name(t.kind) not in walls]
    piece = pieces(Ground("original", original.width, original.terrain, ground), "foot")
    for home, *spares in spots.values():
        own = {piece[b * original.width + a] for a, b in _around(home, original.width)} - {-1}
        for x, y in spares:
            assert max(abs(x - home[0]), abs(y - home[1])) <= 3
            assert piece[y * original.width + x] in own


def _around(tile: Tile, size: int) -> list[Tile]:
    every = [(tile[0] + a, tile[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    return [(x, y) for x, y in every if 0 <= x < size and 0 <= y < size]
