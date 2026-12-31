"""What lies in a feature that holds all four: what the rolled levels give and the very low starts do not."""

from dataclasses import dataclass

from crucible.maps.dials import Dials
from crucible.maps.land import amounts
from crucible.maps.land.levels import NORMAL, VERY_LOW

BUSHES = 6  # in one patch
HERD = 5  # deer
BUSH_FOOD, DEER_FOOD = 125, 140


@dataclass(frozen=True)
class Central:
    """For one player: mines of gold and stone, bushes, deer and trees."""

    gold: int
    stone: int
    berries: int
    deer: int
    trees: int


def _mines(table: dict[str, amounts.Piles], level: str) -> int:
    rolled, left = table[level], table[VERY_LOW]
    return sum(rolled.near) + rolled.far - sum(left.near) - left.far


def _trees(level: str, size: int, players: int) -> int:
    near = sum(amounts.WOODLINES[level]) - sum(amounts.WOODLINES[VERY_LOW])
    wild = (amounts.WILD_WOOD[level] - amounts.WILD_WOOD[VERY_LOW]) * size**2 / players
    return near + round(wild)


def central(dials: Dials, size: int, players: int) -> Central:
    """Return what the middle of a map holds for each player."""
    food = amounts.FOOD[dials.get("food", NORMAL)].total - amounts.FOOD[VERY_LOW].total
    bushes = min(BUSHES, food // BUSH_FOOD)
    return Central(
        _mines(amounts.GOLD, dials.get("gold", NORMAL)),
        _mines(amounts.STONE, dials.get("stone", NORMAL)),
        bushes,
        round((food - bushes * BUSH_FOOD) / DEER_FOOD),
        _trees(dials.get("wood", NORMAL), size, players),
    )


def split(total: int, most: int) -> list[int]:
    """Return `total` in piles of about the same size, none above `most`."""
    if not total:
        return []
    piles = -(-total // most)
    return [total // piles + (n < total % piles) for n in range(piles)]


def stock(held: Central) -> list[tuple[str, int]]:
    """Return the piles of one player, as the name of what each holds and how many."""
    found = [("gold", n) for n in split(held.gold, 7)] + [("stone", n) for n in split(held.stone, 5)]
    found += [("berries", n) for n in split(held.berries, BUSHES)]
    return found + [("deer", n) for n in split(held.deer, HERD)]
