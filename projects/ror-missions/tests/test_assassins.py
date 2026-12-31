"""The Assassins: the two Priests and the Transport are nobody's until something of yours comes near.

The owner: "The transport and 2 priests should be gaia units as well".
"""

from functools import cache

from alliance_reading import built_of
from AoE2ScenarioParser.datasets.conditions import ConditionId  # pyright: ignore[reportMissingTypeStubs] it has none
from AoE2ScenarioParser.datasets.effects import EffectId  # pyright: ignore[reportMissingTypeStubs] it has none
from built_missions import readings
from mission_reading import MISSIONS

from ror_missions.changes import ALLY, NEUTRAL
from ror_missions.comfort import Comfort
from ror_missions.ending import end
from ror_missions.goals import ENEMY
from ror_missions.kept import load
from ror_missions.layout import laid_out, wanted
from ror_missions.names import object_name
from ror_missions.opponents import script_for
from ror_missions.originals import Object
from ror_missions.our_scripts import script
from ror_missions.reach import Ground, pieces
from scenarios.library import Scenario, Trigger

NAME = "yamato-1"
ORIGINAL = load(MISSIONS[NAME])
RED, YELLOW = 2, 3
NEAR = 4  # Tiles around a Priest, as for all that waits (handover.py).


def _everything() -> list[Object]:
    return [*ORIGINAL.neutral, *(thing for player in ORIGINAL.players for thing in player.objects)]


def _waiting() -> list[Object]:
    return [each for each in _everything() if object_name(each.kind) in {"Blind Lame Priest", "Light Transport"}]


@cache
def _built() -> tuple[Scenario, dict[int, int]]:
    scenario, numbers = laid_out(wanted(ORIGINAL, NAME, Comfort()), NAME)
    _ = end(scenario, ORIGINAL, numbers, NAME, Comfort())
    return scenario, numbers


def _handing_over() -> list[tuple[Trigger, set[int]]]:
    """Give each trigger that hands something over, with the numbers that it gives."""
    triggers: list[Trigger] = _built()[0].trigger_manager.triggers
    return [
        (
            trigger,
            {
                number
                for each in trigger.effects
                if each.effect_type == EffectId.CHANGE_OWNERSHIP
                for number in each.selected_object_ids
            },
        )
        for trigger in triggers
        if trigger.name.startswith("you come to what belongs to nobody")
    ]


def test_the_priests_and_the_transport_belong_to_nobody_at_the_start() -> None:
    scenario, numbers = _built()
    owners = {unit.reference_id: owner for owner, units in enumerate(scenario.unit_manager.units) for unit in units}
    waiting = _waiting()
    assert len(waiting) == 3
    assert [owners[numbers[each.id]] for each in waiting] == [0, 0, 0]


def test_each_priest_joins_by_himself() -> None:
    numbers = _built()[1]
    priests = [numbers[each.id] for each in _waiting() if object_name(each.kind) == "Blind Lame Priest"]
    given = [each for _, each in _handing_over() if each & set(priests)]
    assert sorted(given, key=min) == sorted(({each} for each in priests), key=min)


def test_each_of_them_can_be_come_near_on_foot_or_is_on_the_far_island() -> None:
    """Xu Fu walks within the reach of the southern Priest and of the Transport. The other Priest is over the water."""
    scenario, numbers = _built()
    width = ORIGINAL.width
    terrain = bytes(scenario.map_manager.get_tile(x, y).terrain_id for y in range(width) for x in range(width))
    things = [(unit.unit_const, unit.x, unit.y) for units in scenario.unit_manager.units for unit in units]
    land = pieces(Ground("rome", width, terrain, things), "foot")
    (hero,) = (each for each in ORIGINAL.players[0].objects if object_name(each.kind) == "Xu Fu")
    home = land[int(hero.y) * width + int(hero.x)]
    near = {
        (int(each.x), int(each.y)): any(
            land[y * width + x] == home
            for x in range(int(each.x) - NEAR, int(each.x) + NEAR + 1)
            for y in range(int(each.y) - NEAR, int(each.y) + NEAR + 1)
        )
        for each in _waiting()
        if numbers[each.id]
    }
    assert near == {(61, 81): True, (61, 70): True, (12, 6): False}


def test_no_camp_takes_the_transport_along() -> None:
    """It waits for the game's own way: something of yours must see it."""
    (ship,) = (each for each in _waiting() if object_name(each.kind) == "Light Transport")
    number = _built()[1][ship.id]
    assert not [trigger.name for trigger, given in _handing_over() if number in given]
    conditions = [each for trigger, _ in _handing_over() for each in trigger.conditions]
    assert {each.source_player for each in conditions if each.condition_type == ConditionId.OBJECTS_IN_AREA} == {1}


def test_red_is_neutral_and_yellow_stays_your_enemy_and_its_ally() -> None:
    """The owner: "Red can be neutral"."""
    stances = built_of(readings({NAME: MISSIONS[NAME]})[NAME]).stances
    assert (stances[1, RED], stances[RED, 1]) == (NEUTRAL, NEUTRAL)
    assert (stances[1, YELLOW], stances[YELLOW, 1]) == (ENEMY, ENEMY)
    assert (stances[RED, YELLOW], stances[YELLOW, RED]) == (ALLY, ALLY)


def test_red_has_nobody_to_fight_with_and_orders_nothing() -> None:
    assert script_for(wanted(ORIGINAL, NAME, Comfort()), NAME, RED) == script("still")


def test_the_death_of_xu_fu_still_wins_for_red() -> None:
    triggers: list[Trigger] = _built()[0].trigger_manager.triggers
    (hero,) = (each for each in ORIGINAL.players[0].objects if object_name(each.kind) == "Xu Fu")
    number = _built()[1][hero.id]
    told = [
        each for each in triggers if any(c.unit_object == number for c in each.conditions) and " wins: " in each.name
    ]
    assert told
    for lost in told:
        assert [e.source_player for e in lost.effects if e.effect_type == EffectId.DECLARE_VICTORY] == [RED]
