"""Reads the water and the land around a person's camp: where ships go and land, and what feet do not reach."""

import math
from collections import Counter
from collections.abc import Iterator

from ror_missions.camps import BUILDINGS, camps
from ror_missions.cursor import UnreadableError
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.reach import CLOSED, SMALLEST, Ground, pieces

BEACH = 2  # The ground of the original.
ASHORE = 40  # So near to its beach stands whoever a transport has brought, in tiles.
MAKERS = frozenset({"Barracks", "Archery Range", "Stable", "Siege Workshop", "Academy"})
WARSHIPS = frozenset({"Scout Ship", "War Galley", "Trireme", "Fire Galley", "Catapult Trireme"})


def camp(original: Original) -> tuple[int, int]:
    """Give the tile in the middle of the largest camp of the person."""
    things = max(camps(original.players[0].objects), key=len)
    middle = min(
        things,
        key=lambda thing: sum(abs(thing.x - other.x) + abs(thing.y - other.y) for other in things),
    )
    return int(middle.x), int(middle.y)


def _sea(original: Original, player: Player, beside: tuple[int, int] | None = None) -> list[tuple[int, int]]:
    """Give every tile that the ships of a player reach, or those of the water beside a place.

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
    if beside is None:
        his = [thing for thing in player.objects if object_name(thing.kind) in WARSHIPS | {"Dock"}]
        if not his:
            raise UnreadableError(f"{player.name} has no ship and no Dock, so we do not know his water.")
        beside = (int(his[0].x), int(his[0].y))
    x, y = beside
    _, sea = min(water, key=lambda each: (each[0][0] - x) ** 2 + (each[0][1] - y) ** 2)
    return [tile for tile, number in water if number == sea]


def shore(original: Original, player: Player) -> tuple[int, int]:
    """Give the tile of water that is nearest to the Dock of the person, or to his camp when he has none."""
    x, y = camp(original)
    docks = [thing for thing in original.players[0].objects if object_name(thing.kind) == "Dock"]
    if docks:
        x, y = int(docks[0].x), int(docks[0].y)
    return min(_sea(original, player), key=lambda tile: (tile[0] - x) ** 2 + (tile[1] - y) ** 2)


APART = 10  # Tiles between the two beaches, so that one building does not take both.
ROOM = 8  # So many free tiles around a beach take the men of one ship.
CIRCLES = 12  # So many circles at most say what lies across the water.
CENTRES = 3  # Every so many tiles a circle is tried.


def _land(original: Original) -> list[int]:
    """Give the pieces of land of the map. The buildings of the players do not part it: soldiers fight through them."""
    ground = Ground(
        "original", original.width, original.terrain, [(each.kind, each.x, each.y) for each in original.neutral]
    )
    return pieces(ground, "foot")


def _around(tile: tuple[int, int], size: int, reach: int) -> Iterator[int]:
    x, y = tile
    for down in range(max(0, y - reach), min(size, y + reach + 1)):
        for across in range(max(0, x - reach), min(size, x + reach + 1)):
            yield down * size + across


def beaches(
    original: Original, player: Player, around: list[int] | None = None, beside: tuple[int, int] | None = None
) -> list[tuple[int, int]]:
    """Give the beach nearest to a place that is free, and a second one some way off. Without one, the camp.

    A beach lies on the land of the camp, the ships of the player reach it, nothing stands on it at the start, and there
    is room beside it.

    Raises:
        UnreadableError: there is no such beach.
    """
    x, y = around or camp(original)
    size = original.width
    land = _land(original)
    everything = [*original.neutral, *(each for one in original.players for each in one.objects)]
    standing = pieces(
        Ground("original", size, original.terrain, [(each.kind, each.x, each.y) for each in everything]), "foot"
    )
    home = min(
        (place for place, piece in enumerate(land) if piece >= 0),
        key=lambda place: (place % size - x) ** 2 + (place // size - y) ** 2,
    )
    sea = set(_sea(original, player, beside))
    # Waves leave out whoever stands near a beach, so none lies beside what trains his soldiers on that land.
    trains = [
        (int(each.x), int(each.y))
        for each in player.objects
        if object_name(each.kind) in MAKERS and land[int(each.y) * size + int(each.x)] == land[home]
    ]
    free = [
        (tile_x, tile_y)
        for place, piece in enumerate(land)
        if piece == land[home] and original.terrain[place] == BEACH and standing[place] >= 0
        for tile_x, tile_y in ((place % size, place // size),)
        if sea & {(tile_x - 1, tile_y), (tile_x + 1, tile_y), (tile_x, tile_y - 1), (tile_x, tile_y + 1)}
        and sum(standing[each] >= 0 for each in _around((tile_x, tile_y), size, 2)) > ROOM
        and all((tile_x - x) ** 2 + (tile_y - y) ** 2 >= ASHORE**2 for x, y in trains)
    ]
    if not free:
        raise UnreadableError(f"{player.name} finds no free beach beside the camp of the person.")
    free.sort(key=lambda tile: (tile[0] - x) ** 2 + (tile[1] - y) ** 2)
    first = free[0]
    others = [tile for tile in free if max(abs(tile[0] - first[0]), abs(tile[1] - first[1])) >= APART]
    return [first, *others[:1]]


def cut_off(original: Original, player: Player) -> list[tuple[int, int, int]]:
    """Give circles over the land of the person that the soldiers of a player cannot reach on foot.

    Each is a place and a distance: whatever is nearer to the place than that lies across the water.
    """
    size = original.width
    land = _land(original)

    def at(thing: Object) -> int:
        return int(thing.y) * size + int(thing.x)

    home = Counter(land[at(each)] for each in player.objects if land[at(each)] >= 0).most_common(1)[0][0]
    buildings = [at(each) for each in original.players[0].objects if object_name(each.kind) in BUILDINGS]
    islands = {land[each] for each in buildings} - {home, CLOSED}
    islands = {piece for piece in islands if land.count(piece) >= SMALLEST}
    if not islands:
        return []
    shore_of_home = [
        (place % size, place // size)
        for place, piece in enumerate(land)
        if piece == home and any(land[each] != home for each in _around((place % size, place // size), size, 1))
    ]
    theirs = [(place % size, place // size) for place, piece in enumerate(land) if piece in islands]
    built = {(each % size, each // size) for each in buildings if land[each] in islands}
    return _circles(theirs, built, shore_of_home, size)


def _bits(tiles: set[tuple[int, int]] | list[tuple[int, int]], size: int) -> int:
    return sum(1 << (y * size + x) for x, y in tiles)


def _disc(x: int, y: int, far: int, size: int) -> int:
    """Give the tiles that are nearer to a place than `far`, as one bit for each tile of the map."""
    tiles = 0
    for row in range(max(0, y - far + 1), min(size, y + far)):
        half = math.isqrt(far**2 - 1 - (row - y) ** 2)
        left, right = max(0, x - half), min(size - 1, x + half)
        tiles |= ((1 << (right - left + 1)) - 1) << (row * size + left)
    return tiles


def _circles(
    theirs: list[tuple[int, int]], built: set[tuple[int, int]], home: list[tuple[int, int]], size: int
) -> list[tuple[int, int, int]]:
    """Cover the tiles of `theirs` with few circles that hold no tile of `home`. A building counts for all the land."""
    # Not every tile is tried as a centre, because that takes long and finds hardly larger circles.
    centres = {(x, y): 0 for x, y in theirs if (x % CENTRES == 0 and y % CENTRES == 0) or (x, y) in built}
    for x, y in centres:
        centres[x, y] = math.isqrt(min((x - other_x) ** 2 + (y - other_y) ** 2 for other_x, other_y in home))
    # Tiles are bits of a number: a set of them for each centre took gigabytes on the largest maps.
    left, marked, more = _bits(theirs, size), _bits(built, size), len(theirs) - 1
    covers = {(x, y): _disc(x, y, far, size) & left for (x, y), far in centres.items()}
    found = list[tuple[int, int, int]]()
    while left and len(found) < CIRCLES:
        best = max(
            covers,
            key=lambda centre: (
                (covers[centre] & left).bit_count() + more * (covers[centre] & left & marked).bit_count()
            ),
        )
        if not covers[best] & left:
            break
        found.append((*best, centres[best]))
        left &= ~covers[best]
    return found
