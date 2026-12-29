"""Gives a script places for its Wonder, beside the one that the game would choose.

The game gets an order without a place, and one that it cannot place waits for ever and is given again (placement.py).
A Wonder is large and a town fills up, so his orders take turns: the game's own choice, then free places from the map.
Whether this was ever what held him is not seen (tries.md).
"""

import math
from itertools import product

from ror_missions.conversion import left_out, new_object
from ror_missions.grid import on_grid
from ror_missions.names import object_name
from ror_missions.originals import Original, Player
from ror_missions.our_scripts import Rules, in_numbers
from ror_missions.reach import CLOSED, Ground, footprint, pieces

SITE, NEXT, POINT = 457, 458, 459  # Goals: whose turn it is, who is next, and the two of a place.
SIDE = 7  # Tiles of the free square: the 5 of a Wonder and one around it.
NEAR, FAR = 10, 24  # Tiles from his Town Center. Nearer, his farms come.
APART = 7
MOST = 4
NO_BUILDING = frozenset({1, 2, 4, 22})  # Water, beach, shallows and deep water. Some carry feet, none a house.


def _free(original: Original) -> list[bool]:
    """Say for each tile whether it is land on which nothing stands, as Return of Rome has the things of the map."""
    ground = Ground("original", original.width, original.terrain, [])
    free = [
        piece != CLOSED and kind not in NO_BUILDING
        for piece, kind in zip(pieces(ground, "foot"), original.terrain, strict=True)
    ]
    for thing in [*original.neutral, *(thing for player in original.players for thing in player.objects)]:
        if left_out(thing.kind) or not (size := footprint(kind := new_object(thing.kind))):
            continue
        x, y = on_grid(kind, thing.x, thing.y)
        for down in range(max(0, math.floor(y - size[1])), min(original.height, math.ceil(y + size[1]))):
            for across in range(max(0, math.floor(x - size[0])), min(original.width, math.ceil(x + size[0]))):
                free[down * original.width + across] = False
    return free


def sites(original: Original, player: Player) -> list[tuple[int, int]]:
    """Give the middles of free, level squares around his Town Center, the nearest first."""
    homes = [each for each in player.objects if object_name(each.kind) == "Town Center"]
    if not homes:
        return []
    x, y = int(homes[0].x), int(homes[0].y)
    free, half, width = _free(original), SIDE // 2, original.width

    def level(middle: tuple[int, int]) -> bool:
        tiles = [
            (middle[1] + down) * width + middle[0] + across
            for across, down in product(range(-half, half + 1), repeat=2)
        ]
        return all(free[tile] for tile in tiles) and len({original.heights[tile] for tile in tiles}) == 1

    around = product(
        range(max(half, x - FAR), min(width - half, x + FAR + 1)),
        range(max(half, y - FAR), min(original.height - half, y + FAR + 1)),
    )
    found = list[tuple[int, int]]()
    for spot in sorted(around, key=lambda each: (max(abs(each[0] - x), abs(each[1] - y)), each)):
        if (
            len(found) < MOST
            and max(abs(spot[0] - x), abs(spot[1] - y)) >= NEAR
            and all(max(abs(spot[0] - a), abs(spot[1] - b)) >= APART for a, b in found)
            and level(spot)
        ):
            found.append(spot)
    return found


def turns(places: list[tuple[int, int]]) -> str:
    """Return the rules that order at the places in turn. They stand behind general/wonder.per."""
    rules = Rules()
    rules.constant("gl-wonder-x", POINT)
    rules.constant("gl-wonder-y", POINT + 1)
    due = [
        "goal gl-wonder-told 1",
        "up-compare-goal gl-time g:>= gl-wonder-at",
        "up-compare-goal gl-wonders < 1",
        "can-build 276",
    ]
    for turn, (x, y) in enumerate(places, start=1):
        rules.rule(
            [*due, f"goal gl-wonder-site {turn}"],
            [
                f"set-goal gl-wonder-x {x}",
                f"set-goal gl-wonder-y {y}",
                "up-set-target-point gl-wonder-x",
                "up-build place-point 0 c: 276",
                f"set-goal gl-wonder-next {turn + 1}",
            ],
        )
    rules.rule([f"up-compare-goal gl-wonder-next c:> {len(places)}"], ["set-goal gl-wonder-next 0"])
    rules.rule(["true"], ["up-modify-goal gl-wonder-site g:= gl-wonder-next"])
    return in_numbers("\n".join(rules.lines))
