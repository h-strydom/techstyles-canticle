"""The rules of one battle: who plays, with what, and on which map."""

import math
import secrets
from dataclasses import dataclass, replace

from crucible.field import ENEMY, YOU, Field, Kind, Thing
from crucible.maps.make import Spec, make

CIVILIZATIONS = {YOU: "BRITONS", ENEMY: "FRANKS"}  # The names of the library.
RESOURCES = {"food": 200, "wood": 200, "gold": 100, "stone": 200}
POPULATION = 200
SOLDIERS_OF_A_SHORT_BATTLE = 10
ENEMY_AWAY = 8  # tiles from your Town Center to the enemy in a short battle
SOLDIERS_AWAY = 3  # tiles from your Town Center to your soldiers in a short battle


def new_mark() -> int:
    """Draw the number that tells the report of one load into the game from that of any other."""
    return secrets.randbelow(10**9 - 1) + 1


@dataclass(frozen=True)
class Battle:
    """One battle. `mark` tells its report from that of any other.

    A short battle is for trying the way there and back: the enemy does nothing, and owns a Barracks and a Villager
    close to you. A player with only Houses is defeated at once (F-0016), so the Barracks has to be there.
    """

    seed: int
    mark: int
    short: bool = False
    pieces: tuple[tuple[str, str], ...] = ()  # Yours, each as its key and version.

    def field(self) -> Field:
        """Return the map as it is played."""
        field = make(Spec(self.seed))  # Arabia with its usual dials, for you and one enemy
        return _shortened(field) if self.short else field


def _closest_free(taken: set[tuple[int, int]], size: int, start: Thing, kind: Kind, away: float) -> Thing:
    """Return a new object on free tiles, as close to the start as it goes, and at least `away` from it."""
    middle = 0.0 if kind is Kind.HOUSE else 0.5  # what is 2 by 2 tiles has its middle on a corner of tiles
    places = (Thing(kind, x + middle, y + middle) for x in range(1, size - 1) for y in range(1, size - 1))
    free = (
        thing
        for thing in places
        if math.dist((thing.x, thing.y), (start.x, start.y)) >= away and taken.isdisjoint(thing.tiles())
    )
    return min(free, key=lambda thing: math.dist((thing.x, thing.y), (start.x, start.y)))


def _shortened(field: Field) -> Field:
    start = field.start(YOU)
    things = [thing for thing in field.things if thing.player != ENEMY]
    taken = {tile for thing in things for tile in thing.tiles()}
    for kind, player, away, count in (
        (Kind.BARRACKS, ENEMY, ENEMY_AWAY, 1),
        (Kind.VILLAGER, ENEMY, ENEMY_AWAY, 1),
        (Kind.MILITIA, YOU, SOLDIERS_AWAY, SOLDIERS_OF_A_SHORT_BATTLE),
    ):
        for _ in range(count):
            found = _closest_free(taken, field.size, start, kind, away)
            things.append(replace(found, player=player))
            taken |= set(found.tiles())
    return replace(field, things=tuple(things))
