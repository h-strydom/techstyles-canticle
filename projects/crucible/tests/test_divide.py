"""Divide: what the band holds, and how one gets through."""

import bisect
import math
from collections.abc import Callable

import pytest
from feature_maps import of

from crucible.field import Field, Kind
from crucible.maps import make
from crucible.maps.walk import beside, reachable

BANDS = {"forest": Kind.TREE, "gold": Kind.GOLD, "stone": Kind.STONE, "cliffs": Kind.CLIFF}


def _walkable(field: Field) -> bool:
    """Say whether every player reaches every other without cutting or mining anything."""
    around = [tile for t in field.start(1).tiles() for tile in beside(t)]
    here = reachable(field.size, field.blocked(), around)
    return all(any(tile in here for t in field.start(p).tiles() for tile in beside(t)) for p in field.players())


@pytest.mark.parametrize("band", list(BANDS))
@pytest.mark.parametrize("players", [2, 3, 4, 7, 8])
def test_a_band_holds_what_its_dial_says_and_can_be_walked_through(band: str, players: int) -> None:
    field = of("divide", players, band=band)
    assert sum(t.kind is BANDS[band] for t in field.things) > 30
    assert _walkable(field)


def _way(field: Field, blocked: set[tuple[int, int]]) -> list[tuple[int, int]]:
    """Return a shortest way from the first player to the second without cutting or mining, or nothing."""
    goals = {tile for t in field.start(2).tiles() for tile in beside(t)}
    todo = [tile for t in field.start(1).tiles() for tile in beside(t) if tile not in blocked]
    came: dict[tuple[int, int], tuple[int, int]] = {tile: tile for tile in todo}
    for here in todo:
        if here in goals:
            way = [here]
            while came[way[-1]] != way[-1]:
                way.append(came[way[-1]])
            return way[::-1]
        for there in beside(here):
            if there not in came and there not in blocked and all(0 <= v < field.size for v in there):
                came[there] = here
                todo.append(there)
    return []


def _course(field: Field, band: str) -> Callable[[tuple[int, int]], tuple[float, float]]:
    """Return where a tile lies along the band of a duel, and how far beyond it towards the second start.

    Where the band lies is read from its own pieces, and joined up across its gaps.
    """
    a, b = field.start(1), field.start(2)
    length = math.dist((a.x, a.y), (b.x, b.y))
    towards = ((b.x - a.x) / length, (b.y - a.y) / length)

    def placed(x: float, y: float) -> tuple[float, float]:
        dx, dy = x - (a.x + b.x) / 2, y - (a.y + b.y) / 2
        return dy * towards[0] - dx * towards[1], dx * towards[0] + dy * towards[1]

    kinds = {BANDS[band], Kind.CLIFF} if band != "forest" else {Kind.TREE}
    seen: dict[int, list[float]] = {}
    for across, along in (placed(t.x, t.y) for t in field.things if t.kind in kinds):
        if abs(along) < 11:
            seen.setdefault(round(across / 4), []).append(along)
    known = sorted((key * 4, sum(found) / len(found)) for key, found in seen.items())

    def beyond(tile: tuple[int, int]) -> tuple[float, float]:
        across, along = placed(tile[0] + 0.5, tile[1] + 0.5)
        after = bisect.bisect(known, (across, math.inf))
        (x0, y0), (x1, y1) = known[max(0, after - 1)], known[min(len(known) - 1, after)]
        part = 0.0 if x1 == x0 else (across - x0) / (x1 - x0)
        return across, along - (y0 + (y1 - y0) * min(1.0, max(0.0, part)))

    return beyond


def _passages(field: Field, band: str) -> int:
    """Count the ways across the band of a duel: shut each where it crosses, until there is none left."""
    placed = _course(field, band)
    lines = {(x, y): placed((x, y)) for x in range(field.size) for y in range(field.size)}
    blocked = field.blocked()
    count = 0
    while (way := _way(field, blocked)) and count < 8:
        crossed = next(lines[tile][0] for tile in way if lines[tile][1] >= 0)
        # Shut along the course of the band, as far as a passage can reach.
        blocked |= {tile for tile, (across, over) in lines.items() if abs(over) <= 2 and abs(across - crossed) <= 20}
        count += 1
    return count


@pytest.mark.parametrize("passages", ["1", "2", "3"])
@pytest.mark.parametrize("band", list(BANDS))
def test_a_band_has_as_many_passages_as_the_dial_says(band: str, passages: str) -> None:
    for seed in range(4):
        assert _passages(of("divide", seed=seed, band=band, passages=passages), band) == int(passages), seed


@pytest.mark.parametrize("players", [2, 4, 8])
@pytest.mark.parametrize(("band", "home", "held"), [("gold", 6, 21), ("stone", 5, 13)])
def test_a_band_of_mines_holds_what_the_starts_gave_up_and_about_half_on_top(
    band: str, home: int, held: int, players: int
) -> None:
    there = sum(t.kind is BANDS[band] for t in of("divide", players, band=band).things) - home * players
    assert 0.85 * held * players <= there <= 1.25 * held * players


@pytest.mark.parametrize("passages", ["1", "3"])
@pytest.mark.parametrize("teams", [(0, 0, 0, 1), (0, 0, 0, 0, 1), (0, 0, 0, 0, 0, 0, 1)])
def test_a_band_that_bends_between_uneven_teams_has_a_way_through(teams: tuple[int, ...], passages: str) -> None:
    for seed in range(3):
        assert make.make(make.Spec(seed, "divide", teams, {"band": "forest", "passages": passages}))
