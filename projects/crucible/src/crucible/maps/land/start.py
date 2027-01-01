"""What stands around a start on a map with levels. The distances are those of the game's Arabia."""

from dataclasses import replace

from crucible.field import Kind
from crucible.maps.dials import Dials
from crucible.maps.land import amounts
from crucible.maps.land.levels import levels
from crucible.maps.start import Group

REACH = 34  # tiles from a Town Center that the groups of a start may lie
# Where the piles of one resource lie, the first pile nearest.
GOLD_AT = ((11, 14), (19, 22), (23, 26))
STONE_AT = ((14, 17), (20, 24))
FAR_AT = (26, 32)


def _mines(kind: Kind, piles: amounts.Piles, at: tuple[tuple[int, int], ...], *, far: bool, given: int) -> list[Group]:
    """Return the piles of a start, without the `given` mines that the player has elsewhere, last pile first."""
    found = [Group(kind, count, *at[number], outside=number > 0) for number, count in enumerate(piles.near)]
    if far and piles.far:
        found.append(Group(kind, piles.far, *FAR_AT, outside=True))
    for number in reversed(range(len(found))):
        less = min(given, found[number].count)
        given -= less
        found[number] = replace(found[number], count=found[number].count - less)
    return [group for group in found if group.count]


def _animals(food: amounts.Food) -> list[Group]:
    found = [Group(Kind.SHEEP, 4, 10, 12, loose=True)]
    found += [Group(Kind.SHEEP, 2, 17, 23, loose=True)] * food.pairs
    found += [Group(Kind.BERRIES, count, 10 + 7 * number, 13 + 7 * number) for number, count in enumerate(food.bushes)]
    found += [Group(Kind.BOAR, 1, 16, 20)] * food.boar
    if food.deer:
        found.append(Group(Kind.DEER, food.deer, 20, 28, loose=True, outside=True))
    if food.far_deer:
        found.append(Group(Kind.DEER, food.far_deer, 28, 34, loose=True, outside=True))
    return found


def groups(dials: Dials, *, pond: int, woods: bool, closed: bool, given: tuple[int, int]) -> list[Group]:
    """Return what each player gets near the start.

    What lies far out is strewn over an open map (`outskirts`). A closed one has no land for that, so it is here.
    `given` are the gold and stone that each player already has on the ways.
    """
    level = levels(dials)
    walled = dials["start"] != "open"
    inside = [Group(Kind.TREE, count, 11, 15) for count in (28, 24)] if woods and walled else []
    water = [Group(None, pond, 14, 24, outside=True)] if dials["ponds"] == "ponds" else []
    trees = [Group(Kind.TREE, 1, 6, 11)] * (5 if woods else 0)
    return [
        *inside,
        *water,
        *_mines(Kind.GOLD, amounts.GOLD[level["gold"]], GOLD_AT, far=closed, given=given[0]),
        *_mines(Kind.STONE, amounts.STONE[level["stone"]], STONE_AT, far=closed, given=given[1]),
        *_animals(amounts.FOOD[level["food"]]),
        *trees,
    ]
