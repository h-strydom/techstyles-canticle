"""Finds the water of a person's camp: the place to which the warships of an opponent go."""

from ror_missions.camps import camps
from ror_missions.cursor import UnreadableError
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.reach import Ground, pieces

WARSHIPS = frozenset({"Scout Ship", "War Galley", "Trireme", "Fire Galley"})


def camp(original: Original) -> tuple[int, int]:
    """Give the tile in the middle of the largest camp of the person."""
    things = max(camps(original.players[0].objects), key=len)
    middle = min(
        things,
        key=lambda thing: sum(abs(thing.x - other.x) + abs(thing.y - other.y) for other in things),
    )
    return int(middle.x), int(middle.y)


def _far(tile: tuple[int, int], thing: Object) -> float:
    return (tile[0] - thing.x) ** 2 + (tile[1] - thing.y) ** 2


def _sea(original: Original, player: Player) -> list[tuple[int, int]]:
    """Give every tile that the ships of a player reach.

    Raises:
        UnreadableError: he has neither a warship nor a Dock on the map.
    """
    everything = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    ground = Ground(
        "original", original.width, original.terrain, [(thing.kind, thing.x, thing.y) for thing in everything]
    )
    numbers = pieces(ground, "ship")
    water = [
        ((place % original.width, place // original.width), number)
        for place, number in enumerate(numbers)
        if number >= 0
    ]
    his = [thing for thing in player.objects if object_name(thing.kind) in WARSHIPS | {"Dock"}]
    if not his:
        raise UnreadableError(f"{player.name} has no ship and no Dock, so we do not know his water.")
    _, sea = min(water, key=lambda each: _far(each[0], his[0]))
    return [tile for tile, number in water if number == sea]


def shore(original: Original, player: Player) -> tuple[int, int]:
    """Give the tile of water that is nearest to the Dock of the person, or to his camp when he has none."""
    x, y = camp(original)
    docks = [thing for thing in original.players[0].objects if object_name(thing.kind) == "Dock"]
    if docks:
        x, y = int(docks[0].x), int(docks[0].y)
    return min(_sea(original, player), key=lambda tile: (tile[0] - x) ** 2 + (tile[1] - y) ** 2)
