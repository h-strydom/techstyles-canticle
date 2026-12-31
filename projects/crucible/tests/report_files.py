"""Report files as the script of a battle writes them, for tests."""

import struct
from collections.abc import Mapping, Sequence

from crucible import report
from crucible.report_numbers import MINUTES, NAMES

# Of one player: team, in the game, defeated, and the second at which he fell, or -1.
Player = tuple[int, int, int, int]


def written(  # noqa: PLR0913 each value of the file, named
    mark: int,
    second: int,
    winner: int,
    players: Sequence[Player],
    *,
    difficulty: int = 2,
    magic: int = report.MAGIC,
    version: int = report.VERSION,
    left: float = 0.0,  # what player 1 still had
    numbers: Sequence[Mapping[str, float]] = (),  # of each player, by name
    course: Sequence[Sequence[tuple[float, float, float]]] = (),  # of each player, a point for each minute
) -> bytes:
    """Give the bytes of a report file."""
    all_of_them = [*players, *([(0, 0, 0, -1)] * (report.MOST - len(players)))]
    head = (magic, version, mark, second, len(players), difficulty, winner)
    start = report.FORM.pack(*head, *(value for each in all_of_them for value in each), left)
    if version < 7:
        return start
    tally: list[float] = []
    curve: list[float] = []
    for place in range(report.MOST):
        named: Mapping[str, float] = numbers[place] if place < len(numbers) else {}
        tally += [named.get(name, -1.0) for name in NAMES]
        points = course[place] if place < len(course) else ()
        for minute in range(MINUTES):
            curve += points[minute] if minute < len(points) else (-1.0, -1.0, -1.0)
    minutes = max((len(each) for each in course), default=0)
    return start + struct.pack(f"<i{len(tally)}fi{len(curve)}f", len(NAMES), *tally, minutes, *curve)
