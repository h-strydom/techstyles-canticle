"""Reads the water and the land around a person's camp: where ships go and land, and what feet do not reach."""

import heapq
import math
from collections import Counter
from collections.abc import Iterator

from ror_missions.camps import BUILDINGS, CAPTURED, SCENERY, WALLS, camps
from ror_missions.conversion import left_out
from ror_missions.cursor import UnreadableError
from ror_missions.names import object_name
from ror_missions.originals import Object, Original, Player
from ror_missions.reach import CLOSED, SMALLEST, Ground, pieces

NEAR = 8  # Tiles around the middle of a camp.
BERTH = 2  # So many tiles from the middle of a Dock a ship is clear of it.
ABOUT = 30  # Tiles. So near to where the passengers board stands who can board (landing.py).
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


def beside(original: Original, player: Player, place: tuple[int, int]) -> tuple[int, int]:
    """Give the tile nearest to a place where a soldier can stand, and where those of this player get on foot if any is.

    The middle of a camp is often a building, and nobody can walk there.
    """
    everything = [*original.neutral, *(thing for each in original.players for thing in each.objects)]
    things = [(thing.kind, thing.x, thing.y) for thing in everything]
    numbers = pieces(Ground("original", original.width, original.terrain, things), "foot")
    size = original.width
    his = {numbers[int(thing.y) * size + int(thing.x)] for thing in player.objects} - {CLOSED}
    near = [each for each in _around(place, size, NEAR) if numbers[each] >= 0]
    if not near:
        return place
    x, y = place
    best = min(near, key=lambda each: (numbers[each] not in his, (each % size - x) ** 2 + (each // size - y) ** 2))
    return best % size, best // size


def _sea(original: Original, player: Player, beside: tuple[int, int] | None = None) -> list[tuple[int, int]]:
    """Give every tile that the ships of a player reach, or those of the water beside a place.

    Raises:
        UnreadableError: he has neither a warship, a Dock nor a Town Center on the map.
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
        # Who has neither yet builds his Dock on the water nearest to his town (Vengeance).
        his = his or [thing for thing in player.objects if object_name(thing.kind) == "Town Center"]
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
# So far from a beach a ship of his waits. A hull is about 3 tiles long, so half of it reaches 2 tiles; 2 more are
# where the men stand, and 2 more the first of their way inland. A War Galley shoots 6 tiles, so it reaches the beach.
CLEAR = 6
OPEN = 2  # So many tiles of water around the place of a waiting ship, when there is such water near.
BESIDE_THE_SHIP = 7  # So far at least from where they board an escort waits, in tiles.
BESIDE = 1.5  # So near to a beach is the water from which a ship unloads there.
FAR = 9  # Tiles from its beach at most where a ship waits.
COAST = 24  # So far from a beach the water lies from which the escort goes for what it knows.
BETWEEN = 4  # Tiles at least between two such places,
PLACES = 24  # and so many at most. A hull there is still clear of where the men stand.
# Where the landed look when they see nothing of the person: around the goal, one place after the other.
ROUND = ((0, 0), (12, 0), (0, -12), (-12, 0), (0, 12), (18, -18), (-18, -18), (-18, 18), (18, 18))
TRANSPORT_SPEED = 1.4  # Tiles in a second of the game: the Light Transport (545) in the data of Return of Rome.
SPARE = 60  # Seconds of a voyage beside the way itself: to set off, to unload, and because orders come every 20.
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


def _from_the_way(point: tuple[int, int], one: tuple[int, int], other: tuple[int, int]) -> float:
    """Give how far a place is from the straight way between two others."""
    (x, y), (ax, ay), (bx, by) = point, one, other
    across, down = bx - ax, by - ay
    length = across**2 + down**2
    share = max(0, min(1, ((x - ax) * across + (y - ay) * down) / length)) if length else 0
    return math.hypot(ax + share * across - x, ay + share * down - y)


def boarding(player: Player, harbour: tuple[int, int] | None) -> tuple[int, int] | None:
    """Give where the passengers go aboard: the harbour, or else where his transport or his Dock stands.

    Of several the one with most of his soldiers and Barracks about, or a ship is filled from where nobody is.
    """
    if harbour:
        return harbour
    men = [each for each in player.objects if object_name(each.kind) in MAKERS or _on_foot(each)]
    for name in ("Light Transport", "Heavy Transport", "Dock"):
        places = [(int(each.x), int(each.y)) for each in player.objects if object_name(each.kind) == name]
        if places:
            return max(places, key=lambda at: sum(math.dist(at, (each.x, each.y)) <= ABOUT for each in men))
    return None


def moored(original: Original, player: Player) -> tuple[int, int] | None:
    """Give the water where his ship waits, when no harbour is named: at his transport, or beside his Dock."""
    at = boarding(player, None)
    docks = [(int(each.x), int(each.y)) for each in player.objects if object_name(each.kind) == "Dock"]
    if at not in docks:
        return at
    land, size = _land(original), original.width
    around = [
        (at[0] + x, at[1] + y)
        for x in range(-4, 5)
        for y in range(-4, 5)
        if max(abs(x), abs(y)) >= BERTH and 0 <= at[0] + x < size and 0 <= at[1] + y < size
    ]
    water = [(x, y) for x, y in around if land[y * size + x] < 0 and (x, y) not in docks]
    return min(water, key=lambda tile: math.dist(tile, at), default=at)


def aside(original: Original, player: Player, at: tuple[int, int]) -> tuple[int, int]:
    """Give water some tiles off where passengers board, with room for warships that leave the place to the transport.

    Raises:
        UnreadableError: there is no such water.
    """
    sea = set(_sea(original, player, at))
    size = original.width
    found = [each for each in sea if BESIDE_THE_SHIP <= math.dist(each, at) <= 2 * BESIDE_THE_SHIP]
    if not found:
        raise UnreadableError(f"{player.name} has no water beside {at} where warships could wait.")

    def room(tile: tuple[int, int]) -> int:
        return sum((each % size, each // size) in sea for each in _around(tile, size, OPEN))

    return max(found, key=lambda tile: (room(tile), -math.dist(tile, at), tile))


def _on_foot(thing: Object) -> bool:
    name = object_name(thing.kind)
    others = BUILDINGS | WALLS | SCENERY | CAPTURED | WARSHIPS | {"Villager"}
    return name not in others and "Transport" not in str(name) and not left_out(thing.kind)


def circle(original: Original, player: Player, shores: list[tuple[int, int]], start: tuple[int, int]) -> int:
    """Say how near to a beach counts as ashore, so that no way to the ship lies in that circle.

    Whoever stands in it is sent to fight again and again, also when he is on his way aboard.
    """
    size, land = original.width, _land(original)

    def piece(x: int, y: int) -> int:
        return land[y * size + x]

    theirs = [
        (int(each.x), int(each.y))
        for each in player.objects
        if object_name(each.kind) not in BUILDINGS - MAKERS and piece(int(each.x), int(each.y)) >= 0
    ]
    clear = [_from_the_way(shore, each, start) for shore in shores for each in theirs if piece(*each) != piece(*shore)]
    return min(ASHORE, int(min(clear, default=ASHORE + 1)) - 1)


def voyage(original: Original, player: Player, start: tuple[int, int], end: tuple[int, int]) -> int:
    """Give the seconds that a transport may take from one place to another, by the shortest way over water."""
    sea = set(_sea(original, player, start))

    def wet(place: tuple[int, int]) -> tuple[int, int]:
        return min(sea, key=lambda tile: (tile[0] - place[0]) ** 2 + (tile[1] - place[1]) ** 2)

    first, last = wet(start), wet(end)
    far = {first: 0.0}
    waiting = [(0.0, first)]
    while waiting:
        length, (x, y) = heapq.heappop(waiting)
        if (x, y) == last:
            return math.ceil(length / TRANSPORT_SPEED) + SPARE
        for across, down in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            step = (x + across, y + down)
            found = length + math.hypot(across, down)
            if step in sea and found < far.get(step, math.inf):
                far[step] = found
                heapq.heappush(waiting, (found, step))
    raise UnreadableError(f"{player.name} finds no way over water from {start} to {end}.")


def _home(land: list[int], size: int, player: Player) -> int:
    """Give the piece of land on which most things of a player stand."""
    places = (int(each.y) * size + int(each.x) for each in player.objects)
    return Counter(land[place] for place in places if land[place] >= 0).most_common(1)[0][0]


def _waters(
    original: Original, player: Player, beaches: list[tuple[int, int]], open_by: int, clear: int = CLEAR
) -> list[tuple[int, int]]:
    """Give the water beside the first beach that is off every beach, with so many tiles of water all around."""
    size = original.width
    sea = set(_sea(original, player, beaches[0]))
    return [
        (x, y)
        for x, y in sea
        if all(math.dist((x, y), beach) >= clear for beach in beaches)
        and all((each % size, each // size) in sea for each in _around((x, y), size, open_by))
    ]


def _shuts(
    original: Original,
    player: Player,
    place: tuple[int, int],
    beaches: list[tuple[int, int]],
    harbour: tuple[int, int] | None,
) -> bool:
    """Say whether a ship that rests at a place closes the water between the harbour and a beach."""
    if harbour is None:
        return False
    water = set(_sea(original, player, harbour))
    hull = {(place[0] + across, place[1] + down) for across in (-1, 0, 1) for down in (-1, 0, 1)}
    start = min(water, key=lambda tile: math.dist(tile, harbour))
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for step in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if step in water and step not in seen and step not in hull:
                seen.add(step)
                todo.append(step)
    return any(all(math.dist(tile, beach) > BESIDE for tile in seen) for beach in beaches)


def offshore(
    original: Original,
    player: Player,
    beaches: list[tuple[int, int]],
    near: tuple[int, int],
    harbour: tuple[int, int] | None = None,
) -> tuple[int, int]:
    """Give where ships wait off a beach: in open water, or with one tile around them when none is near.

    Raises:
        UnreadableError: there is no water so near.
    """
    for open_by in (OPEN, OPEN - 1):
        found = [each for each in _waters(original, player, beaches, open_by) if math.dist(each, near) <= FAR]
        for tile in sorted(found, key=lambda tile: (math.dist(tile, near), tile)):
            # Only its own beach counts: the other one is not in use while it waits there.
            if not _shuts(original, player, tile, [near], harbour):
                return tile
    raise UnreadableError(f"{player.name} finds no water off the beach at {near}.")


def firing(
    original: Original, player: Player, beaches: list[tuple[int, int]], harbour: tuple[int, int] | None = None
) -> tuple[tuple[int, int], ...]:
    """Give places of water near the beaches from which ships go for what they know of the person, the nearest first."""

    def away(tile: tuple[int, int]) -> float:
        return min(math.dist(tile, beach) for beach in beaches)

    # Any water will do, also right along the shore: that is nearest to what stands on land.
    waters = _waters(original, player, beaches, 0, CLEAR - 1)
    land, size = _land(original), original.width
    shore_line = {each for each in waters if any(land[near] >= 0 for near in _around(each, size, 1))}
    found = list[tuple[int, int]]()
    for tile in sorted(shore_line, key=lambda each: (away(each), each)):
        if (
            away(tile) <= COAST
            and all(math.dist(tile, other) >= BETWEEN for other in found)
            and not _shuts(original, player, tile, beaches, harbour)
        ):
            found.append(tile)
    return tuple(found[:PLACES])


def looks(original: Original, goal: tuple[int, int]) -> tuple[tuple[int, int], ...]:
    """Give the places of the land of a goal where the landed look around, the goal itself first."""
    size, land = original.width, _land(original)
    ground = [(place % size, place // size) for place, piece in enumerate(land) if piece >= 0]
    home = land[min((math.dist(tile, goal), tile[1] * size + tile[0]) for tile in ground)[1]]
    mine = [tile for tile in ground if land[tile[1] * size + tile[0]] == home]
    found = [goal]  # He was sent there before, so a way to it or up to it is known.
    for across, down in ROUND[1:]:
        wanted = goal[0] + across, goal[1] + down
        best = min(mine, key=lambda tile: (math.dist(tile, wanted), tile))
        if math.dist(best, wanted) <= CLEAR and best not in found:
            found.append(best)
    return tuple(found)


def over_water(original: Original, player: Player, beach: tuple[int, int]) -> bool:
    """Say whether no way on foot leads from a beach to the home of a player."""
    land, size = _land(original), original.width
    return land[beach[1] * size + beach[0]] != _home(land, size, player)


def cut_off(original: Original, player: Player, from_tile: tuple[int, int] | None = None) -> list[tuple[int, int, int]]:
    """Give circles over the land of the person that the soldiers of a player cannot reach on foot.

    They start at home, or at `from_tile`. Each circle is a place and a distance: whatever is nearer to the place than
    that lies across the water.
    """
    size = original.width
    land = _land(original)

    def at(thing: Object) -> int:
        return int(thing.y) * size + int(thing.x)

    home = land[from_tile[1] * size + from_tile[0]] if from_tile else _home(land, size, player)
    theirs_now = original.players[0].objects
    # Who begins with no building settles where his villagers stand, which may be an island (Vengeance, #4339).
    built_on = [each for each in theirs_now if object_name(each.kind) in BUILDINGS] or [
        each for each in theirs_now if object_name(each.kind) == "Villager"
    ]
    buildings = [at(each) for each in built_on]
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
