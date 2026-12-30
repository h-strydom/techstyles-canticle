"""The one place that says what the player has for Your Civs.

In the old Crucible of the owner all of this is bought: the screen itself and more swaps, finer pieces, either age
and a Lost Art with Crowns, and each further civilization with shards. There is no shop yet. The owner has decided
that Your Civs is open from the start with one swap, of the unique unit only. Upgrades are to open the other places
later; which one opens what is not decided. The shops change this file only.
"""

from dataclasses import dataclass

from crucible.mixing.model import FIRST, Mixing

# The kinds of slot whose piece can be swapped from the start.
OPEN_PLACES = frozenset({"unit"})
MORE_SWAPS = 0
FINER_PIECES = 0  # 1: a borrowed piece can be Improved. 2: Perfect.
OUT_OF_TIME = False
LOST_ARTS = False


@dataclass(frozen=True)
class Have:
    """What the player has. `finest` is the best version that a borrowed piece can have."""

    civs: frozenset[str]
    places: frozenset[str] = OPEN_PLACES
    swaps: int = 1
    finest: str = "normal"
    any_age: bool = False
    lost_arts: bool = False


def main_civ(mixing: Mixing) -> str:
    """Give the civilization that goes into battle.

    It is the one last chosen on Your Civs, until a new game chooses the save's main civilization. Then this gives
    that one, and Your Civs edits any civilization that the player has.
    """
    return mixing.civ


def have(mixing: Mixing, every: frozenset[str], *, all_civs: bool = False) -> Have:
    """Say what the player of this save has. `every` names all civilizations.

    One civilization is the player's from the start, and the save holds those unlocked since. `all_civs` gives all of
    them, to try the screens with made-up data.
    """
    return Have(
        civs=every if all_civs else frozenset({FIRST, main_civ(mixing), *mixing.unlocked}) & every,
        places=OPEN_PLACES,
        swaps=1 + MORE_SWAPS,
        finest=("normal", "improved", "perfect")[FINER_PIECES],
        any_age=OUT_OF_TIME,
        lost_arts=LOST_ARTS,
    )
