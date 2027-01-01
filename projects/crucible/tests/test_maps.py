"""Every kind of map, with its dials, for few and many players."""

import itertools
import math
import re
from dataclasses import replace

import pytest
from forest_ways import openings, tunnels

from crucible.field import DECORATION, GATES, WALLS, Field, Kind
from crucible.maps import make, seats
from crucible.maps.archetypes import ARCHETYPES
from crucible.maps.canvas import Canvas
from crucible.maps.check import problems
from crucible.maps.check_ways import around
from crucible.maps.dials import WAYS, words
from crucible.maps.start import FOOD_OF
from crucible.maps.walk import around_tile, reachable

ALL_KINDS = tuple(ARCHETYPES)


def _spec(seed: int, kind: str, players: int = 2, **dials: str) -> make.Spec:
    return make.Spec(seed, kind, tuple(range(players)), dials)


@pytest.mark.parametrize(("kind", "players"), list(itertools.product(ALL_KINDS, (2, 3, 8))))
def test_a_map_passes_the_checks(kind: str, players: int) -> None:
    field = make.make(_spec(players, kind, players))
    assert problems(field) == []
    assert len(field.players()) == players
    assert field.size == seats.SIZES[players]


@pytest.mark.parametrize("kind", ALL_KINDS)
def test_a_map_follows_from_its_spec(kind: str) -> None:
    assert make.make(_spec(5, kind)) == make.make(_spec(5, kind))
    assert make.make(_spec(5, kind)) != make.make(_spec(6, kind))


@pytest.mark.parametrize("start", ["palisade", "stone"])
@pytest.mark.parametrize("kind", ["arabia", "golden-pit"])
def test_a_walled_start_has_walls_and_four_gates(kind: str, start: str) -> None:
    field = make.make(_spec(3, kind, start=start))
    for player in field.players():
        walls = [t for t in field.things if t.player == player and t.kind in WALLS]
        assert sum(len(list(t.tiles())) == 4 for t in walls) == 4
        assert len(walls) > 60


@pytest.mark.parametrize("ways", list(WAYS.choices))
@pytest.mark.parametrize("players", [2, 3])
def test_the_walls_of_black_forest_stand_only_across_its_ways(players: int, ways: str) -> None:
    field = make.make(_spec(3, "black-forest", players, start="stone", ways=ways))
    for player in field.players():
        walls = [t for t in field.things if t.player == player and t.kind in WALLS]
        gates = [t for t in walls if t.kind in GATES]
        # Two ways may be one where they leave the clearing. With more than two players there are two neighbours.
        assert 1 <= len(gates) <= int(ways) * (1 if players == 2 else 2)
        assert sum(len(list(t.tiles())) for t in walls) <= 24 * len(gates)
        shut = {tile for t in field.things if t.kind in WALLS or t.kind is Kind.TREE for tile in t.tiles()}
        home = reachable(field.size, shut, around(field.start(player)))
        others = [field.start(other) for other in field.players() if other != player]
        assert all(home.isdisjoint(around(other)) for other in others)


def test_the_villagers_stand_two_and_one_and_the_sheep_further_out() -> None:
    field = make.make(_spec(1, "arabia"))
    for player in field.players():
        start = field.start(player)
        seen = [(t.x - start.x, t.y - start.y) for t in field.things if t.player == player and t.kind is Kind.VILLAGER]
        assert sorted(sum(a * x + b * y > 0 for x, y in seen) for a, b in (seen[0], seen[2])) == [1, 2]
        assert all(5 <= math.hypot(x, y) <= 7 for x, y in seen)
        sheep = [math.dist((t.x, t.y), (start.x, start.y)) for t in field.things if t.kind is Kind.SHEEP]
        assert min(sheep) > 7


def test_lone_trees_and_rocks_stand_about_and_leave_a_way_around_them() -> None:
    field = make.make(_spec(2, "black-forest"))
    trees = {(int(t.x), int(t.y)) for t in field.things if t.kind is Kind.TREE}
    lone = [t for t in trees if sum(near in trees for near in around_tile(t)) <= 2]
    assert len(lone) > 20
    assert any(t.kind is Kind.BOULDER for t in make.make(_spec(2, "arabia")).things)


def _resources(field: Field, player: int, kind: Kind, within: float = 30) -> int:
    start = field.start(player)
    return sum(t.kind is kind and math.dist((t.x, t.y), (start.x, start.y)) <= within for t in field.things)


def _count(field: Field, kind: Kind) -> int:
    return sum(t.kind is kind for t in field.things)


@pytest.mark.parametrize("archetype", ["arabia", "golden-pit", "black-forest"])
def test_low_is_about_half_and_high_about_double(archetype: str) -> None:
    def counted(**dials: str) -> Field:
        return make.make(make.Spec(3, archetype, (0, 1), dials))

    few, usual, rich = (counted(mines=each) for each in ("few", "usual", "rich"))
    for kind in (Kind.GOLD, Kind.STONE):
        assert _count(few, kind) <= 0.6 * _count(usual, kind)
        assert _count(rich, kind) >= 1.5 * _count(usual, kind)
    food = [sum(_count(counted(food=each), kind) * of for kind, of in FOOD_OF.items()) for each in ("little", "plenty")]
    assert food[1] >= 3 * food[0]


@pytest.mark.parametrize("archetype", ["arabia", "golden-pit", "black-forest"])
def test_every_map_has_relics_away_from_the_starts(archetype: str) -> None:
    field = make.make(_spec(3, archetype))
    relics = [t for t in field.things if t.kind is Kind.RELIC]
    assert len(relics) >= 5
    assert all(
        math.dist((t.x, t.y), (field.start(p).x, field.start(p).y)) >= 14 for t in relics for p in field.players()
    )


@pytest.mark.parametrize(
    ("dial", "less", "more", "kind"),
    [
        ("mines", "few", "rich", Kind.GOLD),
        ("food", "little", "plenty", Kind.SHEEP),
        ("food", "usual", "hunting", Kind.DEER),
        ("prey", "bushes", "boar", Kind.BOAR),
        ("prey", "boar", "bushes", Kind.BERRIES),
        ("ponds", "none", "ponds", None),
        ("ponds", "ponds", "many", Kind.SHORE_FISH),
        ("ponds", "many", "booming", Kind.DEEP_FISH),
    ],
)
def test_a_dial_changes_what_is_on_the_map(dial: str, less: str, more: str, kind: Kind | None) -> None:
    fields = [make.make(make.Spec(2, "arabia", (0, 1), {dial: value})) for value in (less, more)]
    one, other = (_count(f, kind) if kind else len(f.water()) for f in fields)
    assert one < other


@pytest.mark.parametrize(("middle", "kind"), [("gold", Kind.GOLD), ("wood", Kind.TREE), ("hunt", Kind.DEER)])
def test_the_middle_of_golden_pit_holds_what_the_dial_says(middle: str, kind: Kind) -> None:
    def in_the_middle(chosen: str) -> int:
        field = make.make(_spec(4, "golden-pit", middle=chosen))
        centre = (field.size / 2, field.size / 2)
        return sum(t.kind is kind and math.dist((t.x, t.y), centre) < 0.15 * field.size for t in field.things)

    others = [value for value in ("gold", "wood", "hunt") if value != middle]
    assert in_the_middle(middle) >= 6
    assert all(in_the_middle(middle) > in_the_middle(other) for other in others)


def _open_stretches(field: Field) -> int:
    """Count the separate ways that cross the line halfway between two players."""
    one, other = field.start(1), field.start(2)
    middle = ((one.x + other.x) / 2, (one.y + other.y) / 2)
    length = math.dist((one.x, one.y), (other.x, other.y))
    across = (-(other.y - one.y) / length, (other.x - one.x) / length)
    blocked = {tile for t in field.things if t.kind is Kind.TREE for tile in t.tiles()}
    line: list[str] = []
    for step in range(-field.size, field.size):
        x, y = int(middle[0] + across[0] * step / 2), int(middle[1] + across[1] * step / 2)
        if 0 <= x < field.size and 0 <= y < field.size:
            line.append("#" if (x, y) in blocked else ".")
    # A few trees at a ragged edge do not part a way in two.
    return len([part for part in re.split("#{8,}", "".join(line)) if "." in part])


@pytest.mark.parametrize("ways", list(WAYS.choices))
def test_black_forest_has_as_many_ways_as_the_dial_says(ways: str) -> None:
    for seed in range(4):
        assert _open_stretches(make.make(_spec(seed, "black-forest", ways=ways))) == int(ways)


@pytest.mark.parametrize("ways", list(WAYS.choices))
@pytest.mark.parametrize("teams", [(1, 2, 2, 2), (1, 1, 2, 2)])
def test_allies_in_black_forest_share_one_opening_and_tunnels_lead_from_side_to_side(
    teams: tuple[int, ...], ways: str
) -> None:
    """Every two neighbours had tunnels of their own, allies too."""
    for start in ("open", "stone"):
        field = make.make(make.Spec(5, "black-forest", teams, {"ways": ways, "start": start}))
        assert len(openings(field)) == 2
        assert tunnels(field) == int(ways)
        gates = [t.player for t in field.things if t.kind in GATES]
        # A tunnel has a gate at each end, and two that meet near a clearing share one.
        assert (len(gates) <= 2 * int(ways) and len(gates) >= 2) if start == "stone" else not gates


def test_teammates_start_beside_each_other() -> None:
    field = make.make(make.Spec(1, "arabia", (1, 2, 1, 2)))
    one = field.start(1)
    away = {p: math.dist((one.x, one.y), (field.start(p).x, field.start(p).y)) for p in (2, 3, 4)}
    assert away[3] < max(away[2], away[4])


def test_all_players_get_the_same_around_the_start() -> None:
    field = make.make(_spec(7, "arabia", 5))
    for kind in (Kind.GOLD, Kind.STONE, Kind.BERRIES, Kind.SHEEP, Kind.DEER, Kind.BOAR):
        counts = [_resources(field, player, kind, within=20) for player in field.players()]
        assert max(counts) - min(counts) <= 4, kind


def test_two_players_get_the_same_resources_turned_by_half_a_circle() -> None:
    field = make.make(_spec(1, "arabia"))
    one, other = field.start(1), field.start(2)
    near = {
        player: sorted(
            round(math.dist((t.x, t.y), (start.x, start.y)), 3)
            for t in field.things
            if t.kind in (Kind.GOLD, Kind.STONE, Kind.BERRIES) and math.dist((t.x, t.y), (start.x, start.y)) < 19
        )
        for player, start in ((1, one), (2, other))
    }
    assert near[1] == near[2]


def test_the_land_is_uneven_and_has_things_lying_about() -> None:
    field = make.make(_spec(1, "arabia"))
    assert len(set(field.ground)) >= 4
    assert max(field.heights) > 0
    assert any(t.kind in DECORATION for t in field.things)


def test_the_words_of_the_dials_leave_out_what_is_usual() -> None:
    dials = ARCHETYPES["golden-pit"].dials
    assert words(dials, {"middle": "wood", "start": "open"}) == ("Wood in the middle", "Open start")
    assert words(ARCHETYPES["black-forest"].dials, {"ways": "3"})[0] == "Three ways in"


def test_what_does_not_exist_is_refused() -> None:
    with pytest.raises(ValueError, match="no dial"):
        _ = make.make(_spec(1, "arabia", ways="2"))
    with pytest.raises(ValueError, match="no map"):
        _ = make.make(_spec(1, "islands"))
    with pytest.raises(ValueError, match="no map"):
        _ = make.make(_spec(1, "arabia", 9))


def test_a_seed_without_a_good_map_says_so(monkeypatch: pytest.MonkeyPatch) -> None:
    def refused(_field: Field, *, woods: bool, closed: bool = False, needs: object = None) -> list[str]:
        assert woods
        assert needs
        assert not closed
        return ["never good"]

    monkeypatch.setattr(make, "problems", refused)
    with pytest.raises(make.NoMapError, match="never good"):
        _ = make.make(make.Spec(1))
    monkeypatch.undo()

    def nowhere(_canvas: Canvas, _tile: tuple[int, int]) -> bool:
        return False

    monkeypatch.setattr(Canvas, "free", nowhere)
    with pytest.raises(make.NoMapError, match="no room"):
        _ = make.make(replace(make.Spec(1), seed=2))
