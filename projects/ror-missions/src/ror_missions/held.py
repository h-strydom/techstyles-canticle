"""Keeps the people of nobody who are meant for the person off the map until he comes (#4321).

The owner, 2026-12-29: "We should be able to use gaia units as either a "capture these" or as placeholder for buildings
we swap out." Seen the same day: the four captives of Raid on Babylon were gone when a wave with Stone Throwers had
walked by. Why is not known. So a flag of nobody stands on the tile of each, which nobody can attack as far as we know,
and the trigger of his camp takes the flag away and makes him for the person (handover.py).

Only where a computer player has or trains something that hits an area: elsewhere people of nobody were seen to stand
unharmed beside an enemy (Vengeance, tries.md). Buildings stay, they are made anew anyway. Ships stay: a flag on water
was never tried.
"""

from ror_missions.camps import BUILDINGS, WALLS, gaia
from ror_missions.changes import found_later
from ror_missions.conversion import left_out, new_object
from ror_missions.goals import you
from ror_missions.grid import on_grid
from ror_missions.joined import SHIPS, groups, seen_at_the_start
from ror_missions.names import object_name
from ror_missions.originals import Object, Original
from ror_missions.settings import all_settings
from scenarios.library import Scenario, Trigger, new_trigger

AREA = frozenset({"Stone Thrower", "Catapult", "Heavy Catapult", "Catapult Trireme", "Juggernaught"})
FLAG = 600  # The flag on one pole, as the flags of the originals come to Return of Rome.
NOBODY = 0


def _hits_an_area(original: Original, mission: str) -> bool:
    start = {object_name(thing.kind) for player in original.players[1:] for thing in player.objects}
    trained = {name for each in all_settings().get(mission, {}).values() for name in each.get("trains", {})}
    return bool(AREA & (start | trained))


def held(original: Original, mission: str) -> list[Object]:
    """Give the people and machines of nobody who are not on the map before the person comes."""
    if not _hits_an_area(original, mission):
        return []
    later = found_later(original, mission)
    meant = (*gaia(original.neutral)[0], *later)
    stays = BUILDINGS | WALLS | SHIPS
    # Who stands with one whom he sees at the start is his within seconds, also by the game's own way.
    near = seen_at_the_start(meant, [thing for thing in you(original).objects if thing not in later])
    seen = {thing.id for group in groups(meant) if near.intersection(t.id for t in group) for thing in group}
    return [
        thing
        for thing in meant
        if object_name(thing.kind) not in stays and not left_out(thing.kind) and thing.id not in seen
    ]


def plant_flags(scenario: Scenario, numbers: dict[int, int], things: list[Object]) -> None:
    """Put a flag where each of them would stand. It keeps his number, by which the trigger takes it away."""
    waiting = {numbers[thing.id] for thing in things}
    for units in scenario.unit_manager.units:
        for unit in units:
            if unit.reference_id in waiting:
                unit.unit_const = FLAG


def stands_up(scenario: Scenario, person: int, players: list[int], thing: Object) -> Trigger:
    """Write the trigger that makes one of them for the person, off at first.

    It waits while anybody stands on the tile: several units made on one tile gave one (F-0005).
    """
    kind = new_object(thing.kind)
    x, y = (int(each) for each in on_grid(kind, thing.x, thing.y))
    trigger = new_trigger(scenario, f"{object_name(thing.kind)} at ({x}, {y}) stands up")
    trigger.enabled = False
    for player in players:
        _ = trigger.new_condition.objects_in_area(
            quantity=1, source_player=player, area_x1=x, area_y1=y, area_x2=x, area_y2=y, inverted=1
        )
    _ = trigger.new_effect.create_object(source_player=person, object_list_unit_id=kind, location_x=x, location_y=y)
    return trigger
