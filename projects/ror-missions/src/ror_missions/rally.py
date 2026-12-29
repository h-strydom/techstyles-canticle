"""Finds places with room, where soldiers who stand at home gather in a few groups (#4284).

The owner, 2026-12-28: idle soldiers crowd around the building that trained them, and his villagers do not get through.
A place is open ground on every side, away from the Dock, the mines and the buildings that take what villagers bring,
from gates and from the doors of the buildings that train, and nearer to the person than its building where it can.
guards_home.py calls the soldiers to these places in place of those buildings.

A place is on land that they reach on foot from the building, and so near to it that they hear when it is attacked.
Whoever lands keeps them where the transport can take them, and whoever sends only those from near home keeps them
near home. A building that has no such place stays a post itself.

Read from the map of the mission. What is built later is not known here, and no place was seen in the game yet.
"""

import math
from collections.abc import Sequence
from typing import NamedTuple

from ror_missions.camps import BUILDINGS, WALLS
from ror_missions.conversion import left_out, switched
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.our_scripts import Rules
from ror_missions.reach import CLOSED, Ground, pieces
from ror_missions.settings import Settings
from ror_missions.shores import MAKERS, boarding, camp

GATHERED = 5  # Tiles. Who is so near to a place stands there. It is less than from a place to any door.
DOOR_X = 274  # Two goals: the point that new soldiers walk to.
DOOR_REACH = 3  # Tiles from the middle of a building that trains to its door, at the most.
AT_DOOR = 4  # So near to the middle of it a man stands at its door,
LEAST_DOOR, MARGIN = 2, 2  # less where its place is near: at least so much lies between the circle and the place.
AT_ONCE = 16  # Actions of one rule.
FAR = 22  # Tiles from a building that trains to its place, at the most,
HEARS = 25  # and never farther than soldiers go to help each other:
WITHIN = 12  # so far where only those from near home leave (waves.py).
MOST = 8  # Places of one opponent.
APART = 8  # Tiles between two places.
# So many tiles from these: villagers walk there, or a Farm may be built beside them.
AWAY = {"Dock": 9, "Town Center": 9, "Granary": 9, "Storage Pit": 8, "Farm": 6, "Gold Mine": 7, "Stone Mine": 7}


class _Size(NamedTuple):
    room: int  # Tiles to every side that are open,
    filled: float  # so much of that square at least,
    door: int  # and so far from every other building and wall, so that doors and gates stay free.
    near: int  # So far from the building at least.
    away: float  # And this part of the tiles of `AWAY` from work at least.


# A large place first. Where a town is crowded, a small one still takes its men away from the door.
SIZES = (_Size(3, 0.75, 8, 8, 1), _Size(2, 0.75, 7, 7, 1), _Size(1, 1.0, 4, 5, 0.5))
# A walled city that is built full has none of these. There a gap between two buildings does (#4308).
IN_A_CITY = (*SIZES, _Size(1, 0.7, 2, 5, 0.5))
FROM_MAKERS = 10  # Of which each size keeps its part, as of the tiles of `AWAY`.

type Place = tuple[int, int]


def _kept_off(thing: Object) -> int:
    return AWAY.get(object_name(thing.kind), 0)


class _Map:
    size: int
    pieces: list[int]
    off: list[tuple[float, float, int]]
    built: list[tuple[float, float]]
    bounds: list[tuple[list[tuple[float, float]], float]]  # A place is this near to one of the points of each.
    sizes: tuple[_Size, ...]

    def __init__(self, original: Original, player: Player, settings: Settings) -> None:
        everything = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
        self.size = original.width
        stands = [(thing.kind, thing.x, thing.y) for thing in everything if not left_out(thing.kind)]
        self.pieces = pieces(Ground("original", original.width, original.terrain, stands), "foot")
        self.off = [(thing.x, thing.y, away) for thing in everything if (away := _kept_off(thing))]
        self.built = [(t.x, t.y) for t in everything if object_name(t.kind) in BUILDINGS | WALLS]
        self.bounds = _bounds(player, settings)
        self.sizes = IN_A_CITY if "raids" in settings else SIZES
        if "raids" in settings:  # There a place may be near buildings, but never at the door of one that trains.
            self.off += [(t.x, t.y, FROM_MAKERS) for t in everything if object_name(t.kind) in MAKERS]

    def beside(self, spot: tuple[float, float]) -> set[int]:
        """Give the pieces of land around a building."""
        x, y = int(spot[0]), int(spot[1])
        around = [(x + i, y + j) for i in range(-2, 3) for j in range(-2, 3)]
        return {self.pieces[j * self.size + i] for i, j in around if 0 <= i < self.size and 0 <= j < self.size} - {
            CLOSED
        }

    def room(self, x: int, y: int, size: _Size) -> bool:
        wide = range(-size.room, size.room + 1)
        around = [(x + i, y + j) for i in wide for j in wide]
        inside = [(i, j) for i, j in around if 0 <= i < self.size and 0 <= j < self.size]
        middle = self.pieces[y * self.size + x]
        return (
            middle != CLOSED
            and sum(self.pieces[j * self.size + i] == middle for i, j in inside) >= size.filled * len(around)
            and all(math.dist((x, y), (i, j)) >= away * size.away for i, j, away in self.off)
            and all(math.dist((x, y), each) >= size.door for each in self.built)
            and all(any(math.dist((x, y), point) <= far for point in points) for points, far in self.bounds)
        )


def _bounds(player: Player, settings: Settings) -> list[tuple[list[tuple[float, float]], float]]:
    found = list[tuple[list[tuple[float, float]], float]]()
    if (landing := settings.get("landing")) is not None:
        harbour = landing.get("harbour")
        ship = boarding(player, (harbour[0], harbour[1]) if harbour else None)
        # Without a ship at the start nobody knows where it will lie, so no place is taken.
        found.append(([ship] if ship else [], landing.get("near", 30) - GATHERED))
    if raids := settings.get("raids"):  # Inside the walls of his city.
        x, y, wide = raids["home"]
        found.append(([(x, y)], wide))
    attack = settings.get("attack", {})
    if "within" in attack:
        centers = [(t.x, t.y) for t in player.objects if object_name(t.kind) == "Town Center"]
        around = attack.get("around")
        found.append(([(around[0], around[1])] if around else centers, attack.get("within", 0) - GATHERED))
    return found


def hears(settings: Settings) -> float:
    """Give how far from a building its place may be, in tiles."""
    return min(FAR, settings.get("helps") or (WITHIN if "within" in settings.get("attack", {}) else HEARS))


def places(original: Original, player: Player, settings: Settings) -> list[Place]:
    """Give the places where his trained soldiers gather, none for who has no building that trains and no room."""
    makers = [(thing.x, thing.y) for thing in player.objects if object_name(thing.kind) in MAKERS]
    if not makers:
        return []
    ground, person = _Map(original, player, settings), camp(original)
    reach = hears(settings)
    found = list[Place]()
    for maker in makers:
        if len(found) < MOST and not any(_serves(ground, each, maker, reach) for each in found):
            found += _beside(ground, maker, person, reach, found)
    return found


def _serves(ground: _Map, place: Place, maker: tuple[float, float], reach: float) -> bool:
    """Say whether the soldiers of a building can walk to a place and hear from there of an attack on it."""
    return math.dist(place, maker) <= reach and ground.pieces[place[1] * ground.size + place[0]] in ground.beside(maker)


def _beside(
    ground: _Map, maker: tuple[float, float], person: Place, reach: float, taken: Sequence[Place]
) -> list[Place]:
    """Give the best place for the soldiers of a building, or none."""
    x, y, wide = int(maker[0]), int(maker[1]), int(reach)
    candidates = [
        (i, j)
        for i in range(max(0, x - wide), min(ground.size, x + wide + 1))
        for j in range(max(0, y - wide), min(ground.size, y + wide + 1))
        if _serves(ground, (i, j), maker, reach) and all(math.dist((i, j), other) >= APART for other in taken)
    ]
    # Nearer to the person than the building is comes first, and then the shortest way from the building.
    there = math.dist(maker, person)
    candidates.sort(key=lambda each: (math.dist(each, person) >= there, math.dist(each, maker), each))
    for size in ground.sizes:
        for each in candidates:
            if math.dist(each, maker) >= size.near and ground.room(*each, size):
                return [each]
    return []


def ring(place: Place, player: Player) -> int:
    """Give the tiles within which a man stands at a place. No door of a building that trains lies so near."""
    makers = [(thing.x, thing.y) for thing in player.objects if object_name(thing.kind) in MAKERS]
    return max(1, min(GATHERED, int(min(math.dist(place, each) for each in makers)) - DOOR_REACH))


class Door(NamedTuple):
    """A building that trains, as it stands at the start, with the nearest of its places."""

    spot: Place
    place: Place
    name: str
    wide: int  # Tiles from its middle within which a man stands at its door.


def doors(original: Original, player: Player, settings: Settings, found: Sequence[Place]) -> list[Door]:
    """Give each building that trains and has a place. The circle of its door stays clear of the place."""
    ground, reach = _Map(original, player, settings), hears(settings)
    pairs = list[Door]()
    for thing in player.objects:
        name = object_name(thing.kind)
        if name in MAKERS:
            maker = (thing.x, thing.y)
            if near := [each for each in found if _serves(ground, each, maker, reach)]:
                place = min(near, key=lambda each: math.dist(each, maker))
                wide = max(LEAST_DOOR, min(AT_DOOR, int(math.dist(place, maker)) - MARGIN))
                pairs.append(Door((int(thing.x), int(thing.y)), place, name, wide))
    return pairs


def _gather_at(found: list[str], place: Place) -> list[str]:
    """Give the actions that set the gather point of what a search found."""
    point = [f"set-goal gl-door-x {place[0]}", f"set-goal gl-door-y {place[1]}"]
    return [*found, *point, "up-target-point gl-door-x action-gather -1 -1"]


def _forms(names: Sequence[str]) -> list[str]:
    """Give the searches for every form of these buildings. A search for units takes only the very id (F-0048)."""
    return [f"up-find-local c: {form} c: 40" for name in names for form in switched((name,), "buildings")]


def walking(found: Sequence[Place], reach: float, buildings: Sequence[Door]) -> str:
    """Return the rules that set the gather point of every building that trains to a place near it (#4284).

    So whoever is trained walks there at once. First all within reach of each place, also those that he builds later.
    Then each building of the start gets the nearest of its places. Seen on the Acropolis: men who waited for a wave
    stood in a row at the door, so near to the place that nobody called them.
    """
    if not found:
        return ""
    rules = Rules()
    rules.constant("gl-door-x", DOOR_X)
    rules.constant("gl-door-y", DOOR_X + 1)
    searches = [
        (place, [f"up-filter-distance c: -1 c: {round(reach)}", *_forms(sorted(MAKERS))], place) for place in found
    ]
    searches += [(door.spot, ["up-filter-distance c: -1 c: 1", *_forms([door.name])], door.place) for door in buildings]
    for (x, y), finds, place in searches:
        at = [f"set-goal gl-door-x {x}", f"set-goal gl-door-y {y}", "up-set-target-point gl-door-x"]
        actions = _gather_at(["up-full-reset-search", *at, *finds], place)
        for start in range(0, len(actions), AT_ONCE):  # What a search found stays for the next rule.
            rules.rule(["true"], actions[start : start + AT_ONCE])
    return "\n".join(rules.lines).strip("\n")
