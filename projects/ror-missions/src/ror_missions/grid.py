"""Puts what blocks the way on the grid, as the game's own editor does.

AoE1 has trees and mines anywhere in their square. In Return of Rome such a tree blocks every tile that it touches, up
to four, and units get stuck between it and a building (the owner, 2026-12-27). Its square stays the same.
"""

import math

from ror_missions.reach import footprint


def on_grid(kind: int, x: float, y: float) -> tuple[float, float]:
    """Return where a thing of Return of Rome stands. What blocks nothing keeps its place: soldiers, grass, rocks."""
    size = footprint(kind)
    return (x, y) if size is None else (_snapped(x, size[0]), _snapped(y, size[1]))


def _snapped(at: float, half: float) -> float:
    """Return the middle of a tile for what is an odd number of tiles wide, and else the nearest line between two."""
    return math.floor(at) + 0.5 if round(half * 2) % 2 else float(math.floor(at + 0.5))
