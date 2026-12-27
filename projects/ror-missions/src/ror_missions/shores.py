"""Finds the water of a person's camp: the place to which the warships of an opponent go."""

from ror_missions.camps import camps
from ror_missions.cursor import UnreadableError
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.reach import Ground, pieces

BEACH = 2  # The ground of the original.
WARSHIPS = frozenset({"Scout Ship", "War Galley", "Trireme", "Fire Galley", "Catapult Trireme"})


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


def beach(original: Original, player: Player) -> tuple[int, int]:
    """Give the beach nearest to the camp of the person, on his land, that the ships of a player reach.

    Walls and buildings of the players do not part the land here, because soldiers fight their way through them.

    Raises:
        UnreadableError: there is no such beach.
    """
    x, y = camp(original)
    size = original.width
    ground = Ground("original", size, original.terrain, [(each.kind, each.x, each.y) for each in original.neutral])
    land = pieces(ground, "foot")
    home = min(
        (place for place, piece in enumerate(land) if piece >= 0),
        key=lambda place: (place % size - x) ** 2 + (place // size - y) ** 2,
    )
    sea = set(_sea(original, player))
    found = [
        (tile_x, tile_y)
        for place, piece in enumerate(land)
        if piece == land[home] and original.terrain[place] == BEACH
        for tile_x, tile_y in ((place % size, place // size),)
        if sea & {(tile_x - 1, tile_y), (tile_x + 1, tile_y), (tile_x, tile_y - 1), (tile_x, tile_y + 1)}
    ]
    if not found:
        raise UnreadableError(f"{player.name} finds no beach beside the camp of the person.")
    return min(found, key=lambda tile: (tile[0] - x) ** 2 + (tile[1] - y) ** 2)
