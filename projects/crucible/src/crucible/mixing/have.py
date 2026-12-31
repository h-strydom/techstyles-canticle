"""The one place that says what the player has for Your Civs.

In the old Crucible of the owner all of this is bought: the screen itself and more swaps, finer pieces, either age
and a Lost Art with Crowns, and each further civilization with shards, which the Store sells. The owner has decided
that Your Civs is open from the start with one swap, of the unique unit only. Upgrades are to open the other places
later; which one opens what is not decided. The shops change this file only.
"""

from dataclasses import dataclass, replace

from crucible.mixing.model import Mixing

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
    """Give the main civilization of the save, which goes into battle.

    A new game chooses it, and the table changes it (`play_as`). Your Civs does not: there any civilization that the
    player has is edited.
    """
    return mixing.main or mixing.civ


def owned(mixing: Mixing) -> frozenset[str]:
    """Give the main civilization of the save, and those that were unlocked since."""
    return frozenset({main_civ(mixing), *mixing.unlocked})


def play_as(mixing: Mixing, civ: str) -> Mixing:
    """Let one of the player's civilizations go into battle. The one before stays his, and Your Civs opens on `civ`."""
    others = dict.fromkeys((*mixing.unlocked, main_civ(mixing)))
    return replace(mixing, civ=civ, main=civ, unlocked=tuple(each for each in others if each != civ))


def have(mixing: Mixing, every: frozenset[str], *, all_civs: bool = False) -> Have:
    """Say what the player of this save has. `every` names all civilizations.

    `all_civs` gives all civilizations, to try the screens with made-up data.
    """
    return Have(
        civs=every if all_civs else owned(mixing) & every,
        places=OPEN_PLACES,
        swaps=1 + MORE_SWAPS,
        finest=("normal", "improved", "perfect")[FINER_PIECES],
        any_age=OUT_OF_TIME,
        lost_arts=LOST_ARTS,
    )
