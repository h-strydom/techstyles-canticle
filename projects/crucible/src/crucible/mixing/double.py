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


def again(effects: Sequence[Effect]) -> tuple[Effect, ...]:
    """Give what comes on top of `effects` that hold, so that with it they give double.

    A bonus that grows with the ages has one factor for each step on one number. The steps count twice as a whole,
    at each of them: +10% and then +20% in all becomes +20% and then +40%.
    """
    held: dict[Effect, float] = {}  # what one number is times by now, by all that is said of it but the factor
    found: list[Effect] = []
    for effect in effects:
        if effect.do in _SUMS or not effect.value:
            found.append(effect)
            continue
        number = replace(effect, value=None, from_age="")
        before = held.get(number, 1.0)
        held[number] = now = before * effect.value
        found.append(replace(effect, value=_twice(now) / now / (_twice(before) / before)))
    return tuple(found)


def _twice(factor: float) -> float:
    return max(2 * factor - 1, _LEAST)
