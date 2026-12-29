"""Looks at the places where each opponent's trained soldiers gather, on his map at the start (rally.py)."""

import math
from functools import cache

from script_model.opponents import original_of

from ror_missions.army_defaults import with_army
from ror_missions.camps import BUILDINGS, WALLS
from ror_missions.conversion import left_out
from ror_missions.economy import settle
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.rally import places
from ror_missions.reach import CLOSED, Ground, pieces
from ror_missions.settings import all_settings
from ror_missions.shores import MAKERS

# Tiles that a place keeps from each of these.
CLEAR_OF = {"a farm": (frozenset({"Farm"}), 3), "a wall or gate": (WALLS, 2), "a building": (BUILDINGS - {"Farm"}, 2)}
DOOR = 4
OUT_OF = 3  # Tiles around a building on which whom it has trained may step out.


@cache
def _land(mission: str) -> list[int]:
    original = original_of(mission)
    things = [*original.neutral, *(thing for player in original.players for thing in player.objects)]
    closed = [(thing.kind, thing.x, thing.y) for thing in things if not left_out(thing.kind)]
    return pieces(Ground("original", original.width, original.terrain, closed), "foot")


def bad_places() -> list[str]:
    """Name each gather place that lies on closed ground, too near to something, or across water."""
    found = list[str]()
    for mission, players in all_settings().items():
        original = original_of(mission)
        for number, settings in players.items():
            player = original.players[int(number) - 1]
            his = with_army(settle(player, settings), player)
            attack = his.get("attack", {})
            stays = ("follows" not in attack or "raids" in his) and attack.get("how") != "skirmish"
            if stays and "trains" in his:
                for place in places(original, player, his):
                    wrong = _wrong(original, player, mission, place)
                    found += [f"{mission}.{number} at {place}: {', '.join(wrong)}"] if wrong else []
    return found


def _wrong(original: Original, player: Player, mission: str, place: tuple[int, int]) -> list[str]:
    land, width = _land(mission), original.width
    things = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    here = land[place[1] * width + place[0]]
    wrong = ["on closed ground"] if here == CLOSED else []
    for what, (names, far) in CLEAR_OF.items():
        if any(object_name(t.kind) in names and math.dist(place, (t.x, t.y)) < far for t in things):
            wrong.append(f"beside {what}")
    if any(object_name(t.kind) in MAKERS and math.dist(place, (t.x, t.y)) < DOOR for t in things):
        wrong.append("in a doorway")
    beside = {
        land[y * width + x]
        for t in player.objects
        if object_name(t.kind) in MAKERS
        for x in range(max(0, int(t.x) - OUT_OF), min(width, int(t.x) + OUT_OF + 1))
        for y in range(max(0, int(t.y) - OUT_OF), min(width, int(t.y) + OUT_OF + 1))
    }
    if here != CLOSED and beside - {CLOSED} and here not in beside:
        wrong.append("across water from every building that trains")
    return wrong
