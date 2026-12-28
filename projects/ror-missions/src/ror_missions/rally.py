"""Finds places with room, where soldiers who stand at home gather in a few groups (#4284).

The owner, 2026-12-28: idle soldiers crowd around the building that trained them, and his villagers do not get through.
A place is open ground on every side, away from where villagers work and walk (Dock, mines, wood, Farms and the
buildings that take what they bring), from gates and from the doors of the buildings that train, and on the side from
which the person comes. guards_home.py calls the soldiers to these places in place of those buildings.

Read from the map of the mission. What is built later is not known here, and no place was seen in the game yet.
"""

import math
from collections.abc import Sequence

from ror_missions.camps import BUILDINGS, WALLS
from ror_missions.conversion import left_out
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.reach import CLOSED, Ground, pieces
from ror_missions.shores import MAKERS, camp

ROOM = 3  # Tiles to every side that are open, so that a group fits.
GATHERED = 7  # Tiles. Who is so near to a place stands there.
NEAR, FAR = 5, 22  # Tiles from a building that trains to its place.
MOST = 4  # Places of one opponent.
APART = 12  # Tiles between two places.
# So many tiles from these: villagers walk there, or a Farm may be built beside them.
AWAY = {"Dock": 9, "Town Center": 9, "Granary": 9, "Storage Pit": 8, "Farm": 6, "Gold Mine": 7, "Stone Mine": 7}
FROM_BUILDINGS = 5  # And from every other building and wall, so that its door and its gate stay free.
FILLED = 0.75  # So much of the square around a place is open.

type Place = tuple[int, int]


def _kept_off(thing: Object) -> int:
    name = object_name(thing.kind)
    return AWAY.get(name, FROM_BUILDINGS if name in BUILDINGS | WALLS else 0)


class _Map:
    size: int
    pieces: list[int]
    his: set[int]
    off: list[tuple[float, float, int]]

    def __init__(self, original: Original, player: Player) -> None:
        everything = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
        self.size = original.width
        stands = [(thing.kind, thing.x, thing.y) for thing in everything if not left_out(thing.kind)]
        self.pieces = pieces(Ground("original", original.width, original.terrain, stands), "foot")
        self.his = {self.pieces[int(t.y) * self.size + int(t.x)] for t in player.objects} - {CLOSED}
        self.off = [(thing.x, thing.y, away) for thing in everything if (away := _kept_off(thing))]

    def room(self, x: int, y: int) -> bool:
        around = [(x + i, y + j) for i in range(-ROOM, ROOM + 1) for j in range(-ROOM, ROOM + 1)]
        inside = [(i, j) for i, j in around if 0 <= i < self.size and 0 <= j < self.size]
        opened = [self.pieces[j * self.size + i] for i, j in inside]
        middle = self.pieces[y * self.size + x]
        return (
            middle != CLOSED
            and (not self.his or middle in self.his)
            and sum(each == middle for each in opened) >= FILLED * len(around)
            and all(math.dist((x, y), (i, j)) >= away for i, j, away in self.off)
        )


def places(original: Original, player: Player) -> list[Place]:
    """Give the places where his trained soldiers gather, none for who has no building that trains and no room."""
    makers = [thing for thing in player.objects if object_name(thing.kind) in MAKERS]
    if not makers:
        return []
    ground, person = _Map(original, player), camp(original)
    found = list[Place]()
    for maker in makers:
        here = (maker.x, maker.y)
        if len(found) < MOST and all(math.dist(here, each) > FAR for each in found):
            found += _beside(ground, here, person, found)
    return found


def _beside(ground: _Map, maker: tuple[float, float], person: Place, taken: Sequence[Place]) -> list[Place]:
    """Give the best place near a building, on the side of the person, or none."""
    x, y = int(maker[0]), int(maker[1])
    candidates = [
        (i, j)
        for i in range(max(0, x - FAR), min(ground.size, x + FAR + 1))
        for j in range(max(0, y - FAR), min(ground.size, y + FAR + 1))
        if NEAR <= math.dist((i, j), maker) <= FAR
    ]
    # Nearer to the person than the building is comes first, and then the shortest way from the building.
    there = math.dist(maker, person)
    candidates.sort(key=lambda each: (math.dist(each, person) >= there, math.dist(each, maker), each))
    for each in candidates:
        if all(math.dist(each, other) >= APART for other in taken) and ground.room(*each):
            return [each]
    return []
