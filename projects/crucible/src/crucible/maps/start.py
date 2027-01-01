"""What stands around a start, and how far from the Town Center, as the dials change it.

The amounts follow a standard start of a random map of AoE2: 3 Villagers and a Scout, 8 Sheep (4 near, the rest in
pairs further out), 2 Boar, 3 to 4 Deer, 6 Forage Bushes, gold in piles of 7, 4 and 4, stone in piles of 5 and 4.
Source: the pages Arabia, Black Forest, Golden Pit and Arena of https://ageofempires.fandom.com, read on 2026-12-29.

Few and rich are our own: about a third and about twice of what a usual start holds, so that a player feels them.

The distances are in tiles. They follow the examples of the "Definitive Random Map Scripting Guide" by Zetnus
(https://docs.google.com/document/d/1jnhZXoeL9mkRUJxcGlKnO98fIwFKStP_OBozpr0CHXo): Villagers 6 to 7, Scout 7 to 9,
Forage Bushes 7 to 10, far Sheep 18 to 23, Deer 14 to 22, Boar 16 to 22, far stone 20 to 27.
Those are examples in a manual, not measured from a map of the game. The near Sheep lie 10 to 12 tiles away and the
lone trees from 5 on, as in the game's own scripts (`includes/land_resources.inc` and `stragglers.inc`).
"""

from dataclasses import dataclass

from crucible.field import Kind
from crucible.maps.dials import Dials

# What one of each holds, from the same pages.
FOOD_OF = {Kind.SHEEP: 100, Kind.BOAR: 340, Kind.DEER: 140, Kind.BERRIES: 125}


@dataclass(frozen=True)
class Needs:
    """What each player needs near the start. A map asks for less where a level is low."""

    gold: int = 8
    stone: int = 5
    food: int = 1800


@dataclass(frozen=True)
class Group:
    """Objects of one kind that lie together. `loose` leaves gaps, as animals do."""

    kind: Kind | None  # none is water, a pond
    count: int
    near: float
    far: float
    loose: bool = False
    outside: bool = False  # beyond the walls, where there are walls


def _mines(mines: str, middle: str) -> list[Group]:
    # With gold in the middle of a map, the start has only small piles: the middle is where the gold is.
    main = 4 if middle == "gold" else 7
    if mines == "few":
        return [Group(Kind.GOLD, main - 2, 11, 15), Group(Kind.STONE, 3, 13, 18)]
    if mines == "rich":
        return [
            Group(Kind.GOLD, main + 2, 11, 15),
            Group(Kind.STONE, 8, 13, 18),
            Group(Kind.GOLD, 6, 14, 20),
            Group(Kind.GOLD, 7, 18, 26, outside=True),
            Group(Kind.STONE, 6, 20, 27, outside=True),
            Group(Kind.GOLD, 7, 20, 28, outside=True),
            Group(Kind.STONE, 4, 20, 28, outside=True),
        ]
    found = [
        Group(Kind.GOLD, main, 11, 15),
        Group(Kind.STONE, 5, 13, 18),
        Group(Kind.GOLD, 4, 20, 27, outside=True),
        Group(Kind.STONE, 4, 20, 27, outside=True),
    ]
    if middle != "gold":
        return [*found, Group(Kind.GOLD, 4, 20, 28, outside=True)]
    return found


# Boar, and the piles of Forage Bushes, by the food and by what most of it is.
_BOAR = {
    "little": {"usual": 1, "boar": 2},
    "usual": {"usual": 2, "boar": 4},
    "hunting": {"usual": 3, "boar": 5},
    "plenty": {"usual": 4, "boar": 6},
}
_BUSHES = {
    "little": {"usual": (3,), "bushes": (6,)},
    "usual": {"usual": (6,), "bushes": (8, 8)},
    "hunting": {"usual": (6,), "bushes": (8, 8)},
    "plenty": {"usual": (8, 8), "bushes": (10, 8, 8)},
}


def _animals(food: str, prey: str, middle: str) -> list[Group]:
    sheep_pairs = {"little": 1, "usual": 2, "hunting": 2, "plenty": 4}[food]
    if prey == "bushes" and food != "little":
        sheep_pairs -= 1  # the bushes stand in for them
    herds = {"little": 0, "usual": 1, "hunting": 4, "plenty": 2}[food]
    boar, bushes = _BOAR[food].get(prey, 0), _BUSHES[food].get(prey, ())
    found = [Group(Kind.SHEEP, 4, 10, 12, loose=True)]
    found += [Group(Kind.SHEEP, 2, 17, 23, loose=True)] * sheep_pairs
    found += [Group(Kind.BERRIES, count, 9 + 4 * number, 12 + 5 * number) for number, count in enumerate(bushes)]
    # With animals in the middle there is one Boar less at home, unless food is short as it is.
    at_home = boar - 1 if middle == "hunt" and boar and food != "little" else boar
    found += [Group(Kind.BOAR, 1, 15, 20)] * at_home
    found += [Group(Kind.DEER, 4 if food != "hunting" else 5, 16, 24, loose=True)] * herds
    return found


def groups(dials: Dials, *, pond: int, woods: bool = True, closed: bool = False) -> list[Group]:
    """Return what each player gets near the start. `pond` is the number of tiles of water, if the dial asks.

    `closed` is a map whose forest stands around each start.
    """
    middle = dials.get("middle", "")
    # Wood to begin with inside the walls, as nobody wants to open them for it.
    inside = (
        [Group(Kind.TREE, count, 11, 15) for count in (28, 24)]
        if woods and not closed and dials["start"] != "open"
        else []
    )
    water = [Group(None, pond, 14, 24, outside=True)] if dials["ponds"] != "none" else []
    trees = [Group(Kind.TREE, 1, 6, 11)] * (5 if woods else 0)  # lone trees, for the first wood
    return [*inside, *water, *_mines(dials["mines"], middle), *_animals(dials["food"], dials["prey"], middle), *trees]


def needs(dials: Dials) -> Needs:
    """Return what each player needs near the start of a map with these dials."""
    usual = Needs()
    low = Needs(gold=2 if dials.get("middle") == "gold" else 4, stone=2, food=1000)
    few, little = dials["mines"] == "few", dials["food"] == "little"
    return Needs(low.gold if few else usual.gold, low.stone if few else usual.stone, low.food if little else usual.food)
