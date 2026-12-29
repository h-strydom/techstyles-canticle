"""Covers tiles with few rectangles, for a condition of a trigger, which can ask about a rectangle and nothing else."""

type Tile = tuple[int, int]
type Area = tuple[int, int, int, int]  # x1, x2, y1, y2, all inside.


def _fits(allowed: set[Tile], xs: range, ys: range) -> bool:
    return all((x, y) in allowed for x in xs for y in ys)


def _grown(seed: Tile, allowed: set[Tile]) -> Area:
    x1 = x2 = seed[0]
    y1 = y2 = seed[1]
    grew = True
    while grew:
        grew = False
        if _fits(allowed, range(x2 + 1, x2 + 2), range(y1, y2 + 1)):
            x2, grew = x2 + 1, True
        if _fits(allowed, range(x1 - 1, x1), range(y1, y2 + 1)):
            x1, grew = x1 - 1, True
        if _fits(allowed, range(x1, x2 + 1), range(y2 + 1, y2 + 2)):
            y2, grew = y2 + 1, True
        if _fits(allowed, range(x1, x2 + 1), range(y1 - 1, y1)):
            y1, grew = y1 - 1, True
    return x1, x2, y1, y2


def cover(need: set[Tile], allowed: set[Tile]) -> list[Area]:
    """Give rectangles that hold every tile of `need` and no tile outside `allowed`, which holds `need`.

    Each is cut down to the tiles that were still needed, so none is wider than it has to be.
    """
    left, found = set(need), list[Area]()
    while left:
        x1, x2, y1, y2 = _grown(min(left, key=lambda tile: (tile[1], tile[0])), allowed)
        got = {(x, y) for x, y in left if x1 <= x <= x2 and y1 <= y <= y2}
        left -= got
        found.append((min(x for x, _ in got), max(x for x, _ in got), min(y for _, y in got), max(y for _, y in got)))
    return found
