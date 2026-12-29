"""Makes the map of a spec. A try that finds no room or fails the check is followed by another one."""

import math
import random
from collections.abc import Mapping
from dataclasses import dataclass, field

from crucible.field import Field, Kind
from crucible.maps import finish, groups, ponds, start, terrain, walls
from crucible.maps.archetypes import ARCHETYPES
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.check import problems
from crucible.maps.dials import filled
from crucible.maps.rim import Rim
from crucible.maps.seats import SIZES, Seat, seats

TRIES = 20
NO_ROOM = "there was no room for all objects"
# Three Villagers beside the Town Center and the Scout, seen by a player who looks along the x axis.
AT_HOME = ((Kind.VILLAGER, 2.5, -1.5), (Kind.VILLAGER, 2.5, -0.5), (Kind.VILLAGER, 2.5, 0.5), (Kind.SCOUT, 0.5, 3.5))


class NoMapError(Exception):
    """No map passed the checks."""


@dataclass(frozen=True)
class Spec:
    """Which map is wanted. `teams` holds the team of each player, in the order of the player numbers."""

    seed: int
    archetype: str = "arabia"
    teams: tuple[int, ...] = (1, 2)
    dials: Mapping[str, str] = field(default_factory=dict[str, str])
    woods: bool = True


def can_be_bare(archetype: str, dials: Mapping[str, str]) -> bool:
    """Say whether this map still is one without its trees: not a closed one, nor one that has wood to fight for."""
    return not ARCHETYPES[archetype].closed and dials.get("middle") != "wood"


def _dials(spec: Spec) -> dict[str, str]:
    archetype = ARCHETYPES[spec.archetype]
    dials = filled(archetype.dials, spec.dials)
    if not spec.woods and not can_be_bare(spec.archetype, dials):
        raise ValueError(f"The map {archetype.name} cannot be without trees like this.")
    return dials


def _town(canvas: Canvas, seat: Seat) -> None:
    canvas.add(Kind.TOWN_CENTER, seat.x, seat.y, seat.player)
    # Three Villagers below the Town Center and the Scout beside it, turned by quarters towards the middle.
    quarters = round(seat.facing / (math.pi / 2)) % 4
    for kind, x, y in AT_HOME:
        dx, dy = x, y
        for _ in range(quarters):
            dx, dy = -dy, dx
        canvas.add(kind, seat.x + dx, seat.y + dy, seat.player)


def attempt(spec: Spec, number: int) -> Field:
    """Draw one try, unchecked.

    Raises:
        NoPlaceError: something found no room.
        ValueError: there is no such map, number of players, or dial, or this map cannot be without woods.
    """
    if spec.archetype not in ARCHETYPES or len(spec.teams) not in SIZES:
        raise ValueError(f"There is no map {spec.archetype} for {len(spec.teams)} players.")
    archetype = ARCHETYPES[spec.archetype]
    dials = _dials(spec)
    rng = random.Random(f"{spec.seed}:{number}")
    size = SIZES[len(spec.teams)]
    canvas = Canvas(rng, size, seats(rng, spec.teams))
    if archetype.rim:
        canvas.rim = Rim.of(rng, size, canvas.seats)
    walled = dials["start"] != "open"
    if archetype.closed:
        terrain.close(canvas, walled=walled, ways=int(dials["ways"]))
    ring = walls.Shape.of(rng)
    for seat in canvas.seats:
        _town(canvas, seat)
        if walled:
            walls.build(canvas, seat, dials["start"], ring)
    if archetype.closed:
        terrain.pockets(canvas)
    wanted = start.groups(dials, pond=rng.randint(16, 28), woods=spec.woods)
    reach = (terrain.WALLED_CLEARING if walled else terrain.CLEARING) - 4 if archetype.closed else 28.0
    designs = groups.design(canvas, wanted, walled=walled, reach=reach)
    terrain.dig_pit(canvas, archetype)
    for seat in canvas.seats:
        groups.stamp(canvas, seat, designs)
    terrain.middle(canvas, archetype, dials)
    if dials["ponds"] == "ponds":
        ponds.further_out(canvas, archetype)
    terrain.forests(canvas, archetype, woods=spec.woods)
    heights = finish.heights(canvas, archetype)
    soil = finish.ground(canvas)  # lone trees are not in the forest yet, and stand on open ground
    for x, y in sorted(canvas.forest):
        canvas.add(Kind.TREE, x + 0.5, y + 0.5, margin=0)
    finish.decorate(canvas)
    return Field(canvas.size, tuple(canvas.things), soil, heights, spec.teams)


def make(spec: Spec) -> Field:
    """Return the map of a spec, which passed every check. The same spec gives the same map.

    Raises:
        NoMapError: no try passed. Another seed will.
    """
    last = NO_ROOM
    for number in range(TRIES):
        try:
            made = attempt(spec, number)
        except NoPlaceError:
            continue
        found = problems(made, woods=spec.woods)
        if not found:
            return made
        last = found[0]
    raise NoMapError(f"Seed {spec.seed} gave no good map in {TRIES} tries: {last}")
