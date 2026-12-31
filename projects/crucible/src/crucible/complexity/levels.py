"""The levels of the upgrades that change what a player can do with his civilizations.

The Crown Shop is not built, so every level is 0 today, which leaves the swap of the unique unit.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Levels:
    unique_techs: int = 0  # 1: swap the Castle tech. 2: or the Imperial. 3: both. 4: exchange ages. 5: two of one age.
    civ_bonuses: int = 0  # 1 to 3: as many swaps.
    team_bonus: int = 0  # 1: swap it. 2: or keep it and add one. 3: any two.
    second_guard: int = 0  # 1: one more unique unit.
    twice_blessed: int = 0  # 1: an own bonus counts twice. 2: any one bonus.
    finer_pieces: int = 0  # 1: a quarter off what a higher version takes. 2: half. Never nothing.
    grand_design: int = 0  # 0 to 3: each gives 20 more room.
