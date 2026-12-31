"""The one place that says what the player has for Your Civs.

More swaps, finer pieces, either age and a Lost Art are bought with Crowns, and each further civilization with shards,
in the Store. Your Civs is open from the start with one swap, of the unique unit only. The levels of the upgrades say
what more is open (`complexity/allowed.py`), and each civilization has a room that its changes have to fit.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace

from crucible.complexity import levels as bought
from crucible.complexity.allowed import EXCHANGE, MOST_BONUSES, swaps
from crucible.complexity.levels import Levels
from crucible.mixing.model import Mixing

LEVELS = Levels()
LOST_ARTS = "lost_arts"  # the name of the Crown upgrade, which is no level of `Levels`


@dataclass(frozen=True)
class Have:
    """What the player has."""

    civs: frozenset[str]
    levels: Levels = LEVELS
    lost_arts: bool = False

    @property
    def places(self) -> frozenset[str]:
        """The kinds of slot whose piece can be swapped."""
        opened = {
            "unit": True,
            "bonus": self.levels.civ_bonuses,
            "technology": self.levels.unique_techs,
            "team": self.levels.team_bonus,
        }
        return frozenset(slot for slot, level in opened.items() if level)

    @property
    def swaps(self) -> int:
        return swaps(self.levels)

    @property
    def any_age(self) -> bool:
        """Whether a unique technology can be moved to the other age."""
        return self.levels.unique_techs >= EXCHANGE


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


def have(
    mixing: Mixing,
    every: frozenset[str],
    upgrades: Mapping[str, int] | None = None,
    *,
    all_civs: bool = False,
    more_swaps: int = 0,
) -> Have:
    """Say what the player of this save has. `every` names all civilizations, `upgrades` what he bought. A swap of
    an achievement is one civ bonus more, as nothing else refuses or allows a swap but its kind.

    `all_civs` gives all civilizations, to try the screens with made-up data.
    """
    upgrades = upgrades or {}
    levels = bought.of(upgrades)
    return Have(
        civs=every if all_civs else owned(mixing) & every,
        levels=replace(levels, civ_bonuses=min(levels.civ_bonuses + more_swaps, MOST_BONUSES)),
        lost_arts=upgrades.get(LOST_ARTS, 0) > 0,
    )
