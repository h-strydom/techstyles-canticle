"""Hill Country, Passes and the rich Pit: what lies where, and how one gets through."""

import math

import pytest
from feature_maps import of

from crucible.field import Field, Kind, Thing
from crucible.maps import make
from crucible.maps.land import amounts
from crucible.maps.land.levels import levels, said
from crucible.maps.shapes import Tile
from crucible.maps.walk import beside, reachable

EVERYTHING = [{"band": "everything"}, {"centre": "everything"}]
RICH = [("divide", {"band": "everything"}), ("pit", {"centre": "everything"})]


def _around(thing: Thing) -> list[Tile]:
    return [tile for t in thing.tiles() for tile in beside(t)]


def _reached(field: Field, blocked: set[Tile], player: int) -> set[int]:
    here = reachable(field.size, blocked, _around(field.start(player)))
    return {p for p in field.players() if any(tile in here for tile in _around(field.start(p)))}


def _count(field: Field, kind: Kind, far: float) -> int:
    middle = field.size / 2
    return sum(t.kind is kind and math.dist((t.x, t.y), (middle, middle)) <= far for t in field.things)


@pytest.mark.parametrize("dials", EVERYTHING)
def test_all_four_are_very_low_at_the_starts_and_the_card_still_says_the_rolled_levels(dials: dict[str, str]) -> None:
    rolled = dials | {"gold": "high", "stone": "low"}
    assert {levels(rolled)[name] for name in ("wood", "food", "gold", "stone")} == {"very low"}
    assert (said(rolled)["gold"], said(rolled)["stone"]) == ("high", "low")


@pytest.mark.parametrize("players", [2, 4, 8])
@pytest.mark.parametrize(("kind", "dials"), RICH)
def test_the_total_is_that_of_the_rolled_levels(kind: str, dials: dict[str, str], players: int) -> None:
    field = of(kind, players, sites="none", **dials)
    for mine, table in ((Kind.GOLD, amounts.GOLD), (Kind.STONE, amounts.STONE)):
        each = sum(table["normal"].near) + table["normal"].far
        assert sum(t.kind is mine for t in field.things) == each * players


@pytest.mark.parametrize("players", [2, 4, 8])
def test_the_rich_pit_holds_most_of_the_gold_in_the_middle(players: int) -> None:
    field = of("pit", players, centre="everything")
    assert _count(field, Kind.GOLD, 0.25 * field.size) * 2 > sum(t.kind is Kind.GOLD for t in field.things)


@pytest.mark.parametrize("teams", [(0, 1), (0, 0, 1, 1), (0, 1, 2, 3), (0, 0, 0, 0, 1, 1, 1, 1), tuple(range(8))])
@pytest.mark.parametrize("seed", [1, 4])
def test_every_way_to_an_enemy_leads_through_the_middle_of_the_rich_pit(teams: tuple[int, ...], seed: int) -> None:
    field = make.make(make.Spec(seed, "pit", teams, {"centre": "everything"}))
    for player, team in zip(field.players(), teams, strict=True):
        enemies = {p for p, other in zip(field.players(), teams, strict=True) if other != team}
        assert enemies <= _reached(field, field.blocked(), player)
        assert not enemies & _reached(field, field.blocked() | _middle(field), player)


def _middle(field: Field) -> set[Tile]:
    """Return the middle with its ring of cliffs: a way that goes through it goes through here."""
    middle = field.size / 2
    ring = min(math.dist((t.x, t.y), (middle, middle)) for t in field.things if t.kind is Kind.CLIFF) + 4
    return {
        (x, y)
        for x in range(field.size)
        for y in range(field.size)
        if math.dist((x + 0.5, y + 0.5), (middle, middle)) < ring
    }


@pytest.mark.parametrize("seed", range(3))
@pytest.mark.parametrize("players", [2, 6])
def test_the_hills_stand_on_raised_land_in_the_middle(players: int, seed: int) -> None:
    field = of("divide", players, seed, band="cliffs")
    here = reachable(field.size, field.blocked(), _around(field.start(1)))
    shut = [
        (x, y)
        for x in range(field.size)
        for y in range(field.size)
        if field.heights[y * field.size + x] >= 2 and (x, y) not in here and (x, y) not in field.blocked()
    ]
    assert len(shut) > 100
    assert sum(t.kind is Kind.CLIFF for t in field.things) > 30
