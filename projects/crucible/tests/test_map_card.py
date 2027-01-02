"""What the card says about a map is on the map, for every value of every dial."""

import functools
import itertools
import math
import re

import pytest
from forest_ways import openings, tunnels

from crucible.field import GATES, WALLS, Field, Kind
from crucible.maps import make
from crucible.maps.archetypes import ARCHETYPES
from crucible.maps.walk import reachable

PLAYERS = (2, 4, 6)
STARTS = {"palisade": Kind.PALISADE, "stone": Kind.WALL}
CASES = [
    (kind, dial.name, value, players)
    for kind, archetype in ARCHETYPES.items()
    for dial in archetype.dials
    for value in dial.choices
    for players in PLAYERS
]


@functools.cache
def _map(kind: str, players: int, name: str = "", value: str = "") -> Field:
    teams = tuple(n * 2 // players for n in range(players))  # two teams, so that allies are neighbours
    return make.make(make.Spec(11, kind, teams, {name: value} if name else {}))


def _count(field: Field, *kinds: Kind) -> int:
    return sum(t.kind in kinds for t in field.things)


def _in_the_middle(field: Field, kind: Kind) -> int:
    centre = (field.size / 2, field.size / 2)
    return sum(t.kind is kind and math.dist((t.x, t.y), centre) < 0.15 * field.size for t in field.things)


def _ways(field: Field, one: int, other: int) -> int:
    """Count the separate ways that cross the line halfway between two neighbours."""
    a, b = field.start(one), field.start(other)
    middle = ((a.x + b.x) / 2, (a.y + b.y) / 2)
    length = math.dist((a.x, a.y), (b.x, b.y))
    across = (-(b.y - a.y) / length, (b.x - a.x) / length)
    far = field.size if len(field.players()) == 2 else 36  # beyond that lie the ways of other neighbours
    trees = {tile for t in field.things if t.kind is Kind.TREE for tile in t.tiles()}
    line = ""
    for step in range(-2 * far, 2 * far + 1):
        x, y = int(middle[0] + across[0] * step / 2), int(middle[1] + across[1] * step / 2)
        line += "." if 0 <= x < field.size and 0 <= y < field.size and (x, y) not in trees else "#"
    # A few trees at a ragged edge do not part a way in two.
    return len([part for part in re.split("#{8,}", line) if "." in part])


def _start(field: Field, value: str, kind: str, _players: int) -> None:
    walls = [t for t in field.things if t.kind in WALLS]
    if value == "open":
        assert not walls
        return
    # In Black Forest the walls close the ways between the woods, elsewhere they run around the town.
    chokes = kind == "black-forest"
    team = dict(zip(field.players(), field.teams, strict=True))
    for player in field.players():
        side = [other for other in team if team[other] == team[player]] if chokes else [player]
        gates = sum(t.player in side and t.kind in GATES for t in walls)
        assert gates >= 1 if chokes else gates == 4
        assert sum(t.player in side and t.kind is STARTS[value] for t in walls) > (0 if chokes else 60)


def _mines(_field: Field, _value: str, kind: str, players: int) -> None:
    gold = [_count(_map(kind, players, "mines", each), Kind.GOLD) for each in ("few", "usual", "rich")]
    assert gold[0] < gold[1] < gold[2]


def _food(field: Field, value: str, kind: str, players: int) -> None:
    usual = _map(kind, players)
    if value == "little":
        assert _count(field, Kind.SHEEP) < _count(usual, Kind.SHEEP)
    elif value == "plenty":
        assert _count(field, Kind.SHEEP) > _count(usual, Kind.SHEEP)
    elif value == "hunting":
        assert _count(field, Kind.DEER) > _count(usual, Kind.DEER)


def _prey(field: Field, value: str, kind: str, players: int) -> None:
    usual = _map(kind, players)
    if value != "usual":
        wanted = Kind.BOAR if value == "boar" else Kind.BERRIES
        assert _count(field, wanted) > _count(usual, wanted)


def _ponds(field: Field, value: str, _kind: str, _players: int) -> None:
    water = field.water()
    if value == "none":
        assert not water
        return
    for player in field.players():
        start = field.start(player)
        assert any(math.dist(tile, (start.x, start.y)) <= 36 for tile in water), player
    shore = [thing for thing in field.things if thing.kind is Kind.SHORE_FISH]
    deep = [thing for thing in field.things if thing.kind is Kind.DEEP_FISH]
    assert len(shore) >= {"ponds": 3, "many": 5, "booming": 8}[value] * len(field.players())
    assert bool(deep) is (value != "ponds")


def _relics(_field: Field, _value: str, kind: str, players: int) -> None:
    found = [_count(_map(kind, players, "relics", each), Kind.RELIC) for each in ("low", "normal", "high")]
    assert 2 <= found[0] < found[1]
    assert found[2] == 2 * found[1]


def _ways_in(field: Field, value: str, _kind: str, players: int) -> None:
    """The allies of a team share an opening, and the ways are all that lead into it."""
    assert len(openings(field)) == 2
    assert (_ways(field, 1, 2) if players == 2 else tunnels(field)) == int(value)


def _middle(field: Field, value: str, kind: str, players: int) -> None:
    wanted = {"gold": Kind.GOLD, "wood": Kind.TREE, "hunt": Kind.DEER}[value]
    others = [_map(kind, players, "middle", other) for other in ("gold", "wood", "hunt") if other != value]
    assert all(_in_the_middle(field, wanted) > _in_the_middle(other, wanted) for other in others)


SAYS = {
    "start": _start,
    "mines": _mines,
    "food": _food,
    "prey": _prey,
    "ponds": _ponds,
    "relics": _relics,
    "ways": _ways_in,
    "middle": _middle,
}


@pytest.mark.parametrize(("kind", "dial", "value", "players"), CASES)
def test_what_the_card_says_is_on_the_map(kind: str, dial: str, value: str, players: int) -> None:
    SAYS[dial](_map(kind, players, dial, value), value, kind, players)


def _outside(field: Field, player: int, open_ground: set[tuple[int, int]]) -> list[bool]:
    """Say for each gate of a player whether its far side belongs to the open ground."""
    start = field.start(player)
    found: list[bool] = []
    for gate in (t for t in field.things if t.player == player and t.kind in GATES):
        step = (0, 1 if gate.y > start.y else -1)
        if len({x for x, _ in gate.tiles()}) == 1:
            step = (1 if gate.x > start.x else -1, 0)
        found.append(any((x + step[0], y + step[1]) in open_ground for x, y in gate.tiles()))
    return found


@pytest.mark.parametrize(("seed", "players"), list(itertools.product(range(6), (2, 4))))
def test_every_gate_of_golden_pit_leads_out(seed: int, players: int) -> None:
    field = make.make(make.Spec(seed, "golden-pit", tuple(range(players)), {"start": "stone"}))
    centre = (field.size // 2, field.size // 2)
    shut = field.blocked()
    around = [(centre[0] + dx, centre[1] + dy) for dx in range(-12, 13) for dy in range(-12, 13)]
    open_ground = reachable(field.size, shut, around)
    assert all(all(_outside(field, player, open_ground)) for player in field.players())


@pytest.mark.parametrize("seed", [*range(8), 43])
def test_no_start_of_golden_pit_has_much_more_wood(seed: int) -> None:
    field = make.make(make.Spec(seed, "golden-pit"))
    wood = [
        sum(t.kind is Kind.TREE and math.dist((t.x, t.y), (s.x, s.y)) <= 30 for t in field.things)
        for s in map(field.start, field.players())
    ]
    assert max(wood) <= 1.6 * min(wood)
