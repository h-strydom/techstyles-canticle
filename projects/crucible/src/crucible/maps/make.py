"""Makes the map of a spec. A try that finds no room or fails the check is followed by another one."""

import random
from collections.abc import Mapping
from dataclasses import dataclass, field

from crucible.field import Field, Kind
from crucible.maps import chokes, finish, groups, ponds, start, terrain, town, walls
from crucible.maps.archetype import Archetype
from crucible.maps.archetypes import ALL, ARCHETYPES, LAND
from crucible.maps.canvas import Canvas, NoPlaceError
from crucible.maps.check import problems
from crucible.maps.dials import filled
from crucible.maps.fitted import fitted
from crucible.maps.land import draw, outskirts
from crucible.maps.land.levels import feature_of
from crucible.maps.rim import Rim
from crucible.maps.seats import SIZES, seats
from crucible.maps.sides import sides

TRIES = 20
NO_ROOM = "there was no room for all objects"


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
    return not ALL[archetype].closed and dials.get("middle") != "wood" and feature_of(dials) != "wood"


def _dials(spec: Spec) -> dict[str, str]:
    archetype = ALL[spec.archetype]
    dials = filled(archetype.dials, spec.dials)
    if fitted(spec.archetype, dials, spec.teams) != dials:
        raise ValueError(
            f"With {len(set(spec.teams))} sides this map has no fair place for that monument, those ruins or walls."
        )
    if not spec.woods and not can_be_bare(spec.archetype, dials):
        raise ValueError(f"The map {archetype.name} cannot be without trees like this.")
    return dials


def _towns(canvas: Canvas, archetype: Archetype, dials: Mapping[str, str]) -> None:
    """Put every town down, with a ring of walls where the dial names one and the map has no passages to close."""
    ring, wall = walls.Shape.of(canvas.random), dials["start"]
    for seat in canvas.seats:
        town.put(canvas, seat)
        if wall != "open" and not archetype.closed:
            walls.build(canvas, seat, wall, ring)
    if archetype.closed:
        _ = terrain.pockets(canvas, dials["mines"], int(dials["ways"]))


def _woods(canvas: Canvas, archetype: Archetype, wall: str, *, woods: bool) -> None:
    """Grow the forests, and close the passages between them where the map is closed and `wall` names a wall."""
    terrain.forests(canvas, archetype, woods=woods)
    if wall != "open" and archetype.closed:
        for side in sides(canvas.seats):
            chokes.build(canvas, side, wall)


def attempt(spec: Spec, number: int) -> Field:
    """Draw one try of a map of the old dials, unchecked.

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
    if archetype.closed:
        terrain.close(canvas, walled=False, ways=int(dials["ways"]), joined=True)
    _towns(canvas, archetype, dials)
    wanted = start.groups(dials, pond=ponds.size(rng, dials["ponds"]), woods=spec.woods, closed=archetype.closed)
    reach = terrain.CLEARING - 4 if archetype.closed else 28.0
    ringed = dials["start"] != "open" and not archetype.closed
    designs = groups.design(canvas, wanted, walled=ringed, reach=reach)
    terrain.dig_pit(canvas, archetype)
    for seat in canvas.seats:
        groups.stamp(canvas, seat, designs)
    terrain.middle(canvas, archetype, dials)
    ponds.further_out(canvas, archetype, dials["ponds"])
    _woods(canvas, archetype, dials["start"], woods=spec.woods)
    heights = finish.heights(canvas, archetype)
    soil = finish.ground(canvas)  # lone trees are not in the forest yet, and stand on open ground
    for x, y in sorted(canvas.forest):
        canvas.add(Kind.TREE, x + 0.5, y + 0.5, margin=0)
    if spec.woods:
        finish.lone_trees(canvas)
    outskirts.relics(canvas, dials["relics"])
    ponds.stock(canvas, dials["ponds"])
    finish.decorate(canvas, soil)
    return Field(canvas.size, tuple(canvas.things), soil, heights, spec.teams)


def _tried(spec: Spec, number: int) -> tuple[Field, list[str]]:
    """Draw one try and say what is wrong with it."""
    if spec.archetype not in LAND or len(spec.teams) not in SIZES:
        made = attempt(spec, number)
        needs = start.needs(_dials(spec))
        return made, problems(made, woods=spec.woods, closed=ALL[spec.archetype].closed, needs=needs)
    rng = random.Random(f"{spec.seed}:{number}")
    drawn = draw.draw(rng, LAND[spec.archetype], _dials(spec), spec.teams, has_woods=spec.woods)
    return drawn.field, draw.wrong(drawn, has_woods=spec.woods)


def make(spec: Spec) -> Field:
    """Return the map of a spec, which passed every check. The same spec gives the same map.

    Raises:
        NoMapError: no try passed. Another seed will.
    """
    last = NO_ROOM
    for number in range(TRIES):
        try:
            made, found = _tried(spec, number)
        except NoPlaceError:
            continue
        if not found:
            return made
        last = found[0]
    raise NoMapError(f"Seed {spec.seed} gave no good map in {TRIES} tries: {last}")
