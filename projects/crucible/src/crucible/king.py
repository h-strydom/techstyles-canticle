"""Kill the King: what the script needs to say who killed each King, and what that brings the killer.

The game does not say who killed a unit, and counts no kill in the tick in which a King is gone, as a match showed.
It does say what a unit or building goes for, so the killer is the player with the most of them on the King in the
last two game seconds. At a tie, or where none was on him, as for wolves or a building that fell with the King inside,
and for a King that was converted or deleted, nobody is named and nobody gets a bonus.
"""

from dataclasses import dataclass

from crucible.variables import KINGS

KING = 434  # the number of this unit in the game
VARIABLE = KINGS.start  # the trigger variable of player 1's King, which holds who killed it
MOST_POPULATION = 500  # no player's limit goes beyond this, whatever gives him room
NOBODY = 9  # in a King's trigger variable when nobody is named; `report.xs` writes it


@dataclass(frozen=True)
class KingBonus:
    """What the killer of a King gets, a computer player too. As it stands here, nothing; the pool holds the numbers."""

    stock: bool = False  # at once all that the fallen player still had; he keeps nothing
    trickle: int = 0  # of each resource a minute, for the rest of the battle, for each King
    room: int = 0  # added to the population limit, for each King
    line: bool = False  # everybody reads who took whose King
    draws: int = 0  # after the battle, how many more draws a King that you killed pays


def per_player(function: str, counted: str) -> str:
    """Return the XS function that reads what the game counts of player `of` for player `by`: `Kills` or `Razings`."""
    lines = [f"float {function}(int by = 1, int of = 1) {{"]
    for of in range(1, 9):
        lines += [
            f"    if (of == {of}) {{",
            f"        return (xsPlayerAttribute(by, cAttributePlayer{of}{counted}));",
            "    }",
        ]
    return "\n".join((*lines, "    return (0.0);", "}", ""))
