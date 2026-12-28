"""Makes the map of a spec. A try that finds no room or fails the check is followed by another one."""

import math
import random
from collections.abc import Mapping
from dataclasses import dataclass, field

from crucible.field import Field, Kind
from crucible.maps import finish, groups, start, terrain, walls
from crucible.maps.archetypes import ARCHETYPES
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.check import problems
from crucible.maps.dials import filled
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
        ValueError: there is no such map, number of players, or dial.
    """
    if spec.archetype not in ARCHETYPES or len(spec.teams) not in SIZES:
        raise ValueError(f"There is no map {spec.archetype} for {len(spec.teams)} players.")
    archetype = ARCHETYPES[spec.archetype]
    dials = filled(archetype.dials, spec.dials)
    rng = random.Random(f"{spec.seed}:{number}")
    # A rim of forest along the border would shut in what stands there.
    edge = archetype.rim + 4 if archetype.rim else 1
    canvas = Canvas(rng, SIZES[len(spec.teams)], seats(rng, spec.teams), edge)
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
    wanted = start.groups(dials)
    if walled:  # wood to begin with inside the walls, as nobody wants to open them for it
        wanted = [start.Group(Kind.TREE, 28, 11, 15), start.Group(Kind.TREE, 24, 11, 15), *wanted]
    reach = (terrain.WALLED_CLEARING if walled else terrain.CLEARING) - 4 if archetype.closed else 28.0
    designs = groups.design(canvas, wanted, walled=walled, reach=reach)
    for seat in canvas.seats:
        groups.stamp(canvas, seat, designs)
    if dials["ponds"] == "ponds":
        terrain.ponds(canvas, archetype)
    terrain.middle(canvas, archetype, dials)
    terrain.forests(canvas, archetype)
    heights = finish.heights(canvas, archetype)
    soil = finish.ground(canvas, archetype)  # lone trees are not in the forest yet, and stand on open ground
    for x, y in sorted(canvas.forest):
        canvas.add(Kind.TREE, x + 0.5, y + 0.5, margin=0)
    finish.decorate(canvas)
    return Field(canvas.size, tuple(canvas.things), soil, heights)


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
        found = problems(made)
        if not found:
            return made
        last = found[0]
    raise NoMapError(f"Seed {spec.seed} gave no good map in {TRIES} tries: {last}")
