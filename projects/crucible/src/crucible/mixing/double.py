"""A bonus that counts twice (Twice Blessed): what is given once more, so that in all it gives double."""

from collections.abc import Sequence
from dataclasses import replace

from crucible.civs.model import Effect

# What is a factor: 1.25 is a quarter more, 0.75 a quarter less.
_FACTORS = ("times", "faster", "player_times", "techs_cost", "techs_time")
_SUMS = ("add", "give", "start_units", "techs_add", "techs_add_time")
_LEAST = 0.2  # What a factor may come to in all: a discount ends at 80%, and a factor of 0 would make all free.


def can_double(effects: Sequence[Effect]) -> bool:
    """Say whether a piece has something that a second time gives more of. What is there or not has nothing."""
    return any(each.do in _SUMS or (each.do in _FACTORS and each.value) for each in effects) and all(
        each.do in (*_SUMS, *_FACTORS) for each in effects
    )


def second(effect: Effect) -> Effect:
    """Give what comes on top of one `effect` that holds, so that the two together give double."""
    if effect.do in _SUMS or not effect.value:
        return effect
    in_all = max(2 * effect.value - 1, _LEAST)
    return replace(effect, value=in_all / effect.value)
