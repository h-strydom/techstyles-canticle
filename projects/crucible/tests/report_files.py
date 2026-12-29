"""Report files as the script of a battle writes them, for tests."""

from collections.abc import Sequence

from crucible import report

# Of one player: team, in the game, defeated, and how much of him player 1 destroyed.
Player = tuple[int, int, int, float]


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
) -> bytes:
    """Give the bytes of a report file."""
    all_of_them = [*players, *([(0, 0, 0, 0.0)] * (report.MOST - len(players)))]
    head = (magic, version, mark, second, len(players), difficulty, winner)
    return report.FORM.pack(*head, *(value for each in all_of_them for value in each), left)
