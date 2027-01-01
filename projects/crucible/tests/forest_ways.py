"""The tunnels between the sides of a closed forest, counted on the map itself."""

from crucible.field import Field, Kind, Thing
from crucible.maps.shapes import Tile
from crucible.maps.walk import around_tile, reachable

GROWN = 6  # tiles to each side: more than half a tunnel, and less than half an opening


def _around(tiles: set[Tile], far: int) -> set[Tile]:
    """Return these tiles and all that are this near to one, square by square."""
    wide = {(x + a, y) for x, y in tiles for a in range(-far, far + 1)}
    return {(x, y + b) for x, y in wide for b in range(-far, far + 1)}


def _trees(field: Field) -> set[Tile]:
    trees = {tile for t in field.things if t.kind is Kind.TREE for tile in t.tiles()}
    return {tile for tile in trees if sum(near in trees for near in around_tile(tile)) > 2}


def openings(field: Field) -> list[set[Tile]]:
    """Return what stays open around the starts once the forest has grown by so much that it shuts every tunnel."""
    shut = _around(_trees(field), GROWN)
    found: list[set[Tile]] = []
    for player in field.players():
        start: Thing = field.start(player)
        if not any((int(start.x), int(start.y)) in each for each in found):
            found.append(reachable(field.size, shut, [(int(start.x), int(start.y))]))
    return found


def tunnels(field: Field) -> int:
    """Count the pieces of open land that lead from one opening to another."""
    sides = [_around(each, GROWN + 2) for each in openings(field)]
    size = range(field.size)
    left = {(x, y) for x in size for y in size} - _trees(field) - set[Tile]().union(*sides)
    near = [_around(side, 1) for side in sides]
    count = 0
    while left:
        piece = {left.pop()}
        ends = list(piece)
        while ends:
            fresh = set(around_tile(ends.pop())) & left
            left -= fresh
            piece |= fresh
            ends.extend(fresh)
        count += sum(bool(piece & side) for side in near) > 1
    return count
